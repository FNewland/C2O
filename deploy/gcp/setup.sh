#!/usr/bin/env bash
# C2O on Google Cloud: create (or repair) everything in one project.
#
#   cd ~/C2O && cp deploy/gcp/c2o.env.example deploy/gcp/c2o.env   # edit PROJECT
#   bash deploy/gcp/setup.sh
#
# Idempotent: every resource is looked up first and created only if missing;
# settings that may drift (firewall ranges, backend timeouts, IAP, Cloud Armor
# rates, URL map) are re-applied on every run. Safe to rerun after a failure.
# Prerequisites: README steps 1-4 (Cloud Identity, 2SV, groups, project+billing).
set -euo pipefail
# shellcheck source=common.sh
. "$(dirname "$0")/common.sh"

retry() {  # retry CMD...: new service accounts take a few seconds to exist everywhere
    local n=0
    until "$@"; do
        n=$((n + 1)); [ "$n" -ge 6 ] && return 1
        info "(not ready yet, retrying in 10 s)"; sleep 10
    done
}

# tools_each FUNC: call FUNC key label port where who title, for each tool
# that will exist (the sim-side tools only when the sim VM is created).
tools_each() {
    local key label port where who title
    while read -r key label port where who title; do
        [ -n "$key" ] || continue
        [ "$where" = sim ] && [ "$CREATE_SIM_VM" != yes ] && continue
        "$1" "$key" "$label" "$port" "$where" "$who" "$title"
    done <<<"$TOOLS"
}

require_gcloud_login
log "Project $PROJECT, region $REGION, zone $ZONE, domain $DOMAIN"

# The Cloud Billing API may not be enabled in the project itself, so this
# one check bills its quota the legacy way (gcloud's shared client project)
# if the project-billed call fails. Show gcloud's own error otherwise.
billing_err=""
billing="$(gcloud billing projects describe "$PROJECT" --format='value(billingEnabled)' 2>/dev/null)" \
    || billing="$(CLOUDSDK_BILLING_QUOTA_PROJECT=LEGACY gcloud billing projects describe "$PROJECT" \
                  --format='value(billingEnabled)' 2>"${TMPDIR:-/tmp}/c2o-billing.err")" \
    || billing_err="$(cat "${TMPDIR:-/tmp}/c2o-billing.err" 2>/dev/null)"
rm -f "${TMPDIR:-/tmp}/c2o-billing.err"
if [ "$billing" != "True" ]; then
    [ -n "$billing_err" ] && die "Could not read the billing status of $PROJECT. gcloud said:
$billing_err"
    die "Billing is not enabled on $PROJECT. Link it first (README step 4)."
fi

parent="$(gcloud projects describe "$PROJECT" --format='value(parent.type)')"
[ "$parent" = "organization" ] || warn "$PROJECT is not directly under an organisation (parent type '$parent'). The Google-managed IAP client admits only users of the project's organisation: move the project into the $DOMAIN organisation (README step 4)."

[ -f "$REPO_ROOT/sim/docker/compose.yaml" ] || die "Run this from a C2O checkout (sim/docker/compose.yaml not found under $REPO_ROOT)."

# ── 1. APIs ─────────────────────────────────────────────────────────────
log "Enabling APIs (first time: about a minute)"
gcloud services enable compute.googleapis.com iap.googleapis.com secretmanager.googleapis.com \
    oslogin.googleapis.com iam.googleapis.com cloudresourcemanager.googleapis.com \
    logging.googleapis.com admin.googleapis.com cloudbilling.googleapis.com serviceusage.googleapis.com \
    storage.googleapis.com
# cloudbilling/serviceusage: so calls billed to this project (quota project) work.
# admin.googleapis.com: the Admin SDK, for `c2o users` (accounts and groups).
# storage.googleapis.com: the public site's bucket (PUBLIC_SITE=yes).

# ── 1b. Data stays in Canada ────────────────────────────────────────────
# The VMs, disks, snapshots and secrets are already created in $REGION. Two
# defaults are not: Cloud Logging keeps a project's logs in a "global" bucket
# (load-balancer and IAP request logs include signed-in email addresses), and
# nothing stops a later resource being created outside Canada. So: route the
# project's logs to a bucket in $REGION, and set the resource-locations policy
# on this project to Canadian locations only. Global resources (the load
# balancer, its address and certificates) are not affected by that policy.
log "Data residency: logs in $REGION, new resources in Canadian locations only"
gcloud services enable orgpolicy.googleapis.com >/dev/null
LOG_BUCKET="$PREFIX-logs"
if ! gcloud logging buckets describe "$LOG_BUCKET" --location="$REGION" >/dev/null 2>&1; then
    gcloud logging buckets create "$LOG_BUCKET" --location="$REGION" --retention-days=30 \
        --description="C2O logs, kept in $REGION" >/dev/null
fi
log_dest="logging.googleapis.com/projects/$PROJECT/locations/$REGION/buckets/$LOG_BUCKET"
if [ "$(gcloud logging sinks describe _Default --format='value(destination)' 2>/dev/null)" != "$log_dest" ]; then
    gcloud logging sinks update _Default "$log_dest" >/dev/null
    info "new logs go to $LOG_BUCKET ($REGION); older logs in the global _Default bucket expire on their own (30 days)"
fi
loc_policy="$(mktemp)"
cat >"$loc_policy" <<EOF_POLICY
name: projects/$PROJECT/policies/gcp.resourceLocations
spec:
  rules:
  - values:
      allowedValues:
      - in:canada-locations
EOF_POLICY
if gcloud org-policies set-policy "$loc_policy" >/dev/null 2>&1; then
    info "resource locations limited to Canada (in:canada-locations) on project $PROJECT"
else
    warn "could not set the resource-locations policy: your account needs the Organization Policy Administrator role."
    warn "  As admin@$DOMAIN: gcloud organizations add-iam-policy-binding \$(gcloud organizations list --format='value(name)' | head -1 | cut -d/ -f2) --member=user:admin@$DOMAIN --role=roles/orgpolicy.policyAdmin"
    warn "  then rerun setup.sh. Everything else carries on."
fi
rm -f "$loc_policy"

# ── 2. Network, NAT, firewall ───────────────────────────────────────────
log "Network"
if ! exists compute networks describe "$NET"; then
    gcloud compute networks create "$NET" --subnet-mode=custom
fi
if ! exists compute networks subnets describe "$SUBNET" --region="$REGION"; then
    gcloud compute networks subnets create "$SUBNET" --network="$NET" --region="$REGION" \
        --range="$SUBNET_RANGE" --enable-private-ip-google-access
fi
if ! exists compute routers describe "$ROUTER" --region="$REGION"; then
    gcloud compute routers create "$ROUTER" --network="$NET" --region="$REGION"
fi
if ! exists compute routers nats describe "$NAT" --router="$ROUTER" --region="$REGION"; then
    # Outbound only: the VMs have no external IP but must reach GitHub,
    # Docker Hub, PyPI and the Debian mirrors.
    gcloud compute routers nats create "$NAT" --router="$ROUTER" --region="$REGION" \
        --auto-allocate-nat-external-ips --nat-all-subnet-ip-ranges
fi

# fw NAME --direction... : create, or re-apply ranges/ports if it exists.
fw() {
    local name="$1" allow="$2" targets="$3"; shift 3
    if exists compute firewall-rules describe "$name"; then
        gcloud compute firewall-rules update "$name" --allow="$allow" --target-tags="$targets" "$@"
    else
        gcloud compute firewall-rules create "$name" --network="$NET" --direction=INGRESS \
            --allow="$allow" --target-tags="$targets" "$@"
    fi
}
log "Firewall (nothing else reaches the VMs: the VPC denies all other ingress)"
# Google front ends and health checkers -> the published ground ports
# (MCS, planner, instructor proxy, link, welcome page 8090, tool viewers
# 8092-8095, SpaceCDF 8000, engineering tools 8100).
fw "$FW_LB" tcp:8080,tcp:8090,tcp:9090,tcp:9091,tcp:9100,tcp:8092-8095,tcp:8098,tcp:8099,tcp:8000,tcp:8100 "$TAG_GROUND" \
    --source-ranges=130.211.0.0/22,35.191.0.0/16
# ... and -> the instructor tools next to the cloud simulator.
if [ "$CREATE_SIM_VM" = yes ]; then
    fw "$FW_LB_SIM" tcp:8096-8097 "$TAG_SIM" --source-ranges=130.211.0.0/22,35.191.0.0/16
    # The welcome page on the ground VM checks whether those two tools are up.
    fw "$FW_PORTAL_SIM" tcp:8096-8097 "$TAG_SIM" --source-tags="$TAG_GROUND"
fi
# IAP TCP forwarding -> SSH, every VM (admin only; needs IAM on top).
fw "$FW_IAP" tcp:22 "$TAG_GROUND,$TAG_SIM,$TAG_VOICE" --source-ranges=35.235.240.0/20
# Cloud simulator VM -> ground link port, private network only.
fw "$FW_SIM" tcp:9100 "$TAG_GROUND" --source-tags="$TAG_SIM"

# ── 3. Service accounts and the link secret ─────────────────────────────
log "Service accounts"
for sa in "$SA_GROUND:C2O ground VM" "$SA_SIM:C2O simulator VM"; do
    id="${sa%%:*}"
    if ! exists iam service-accounts describe "$id@$PROJECT.iam.gserviceaccount.com"; then
        gcloud iam service-accounts create "$id" --display-name="${sa#*:}"
    fi
    retry gcloud projects add-iam-policy-binding "$PROJECT" \
        --member="serviceAccount:$id@$PROJECT.iam.gserviceaccount.com" \
        --role=roles/logging.logWriter --condition=None --quiet >/dev/null
done

log "Secret $SECRET (the link session id + secret; the ground VM writes the first version)"
if ! exists secrets describe "$SECRET"; then
    gcloud secrets create "$SECRET" --replication-policy=user-managed --locations="$REGION" \
        --labels=app=c2o
fi
retry gcloud secrets add-iam-policy-binding "$SECRET" --member="serviceAccount:$SA_GROUND_EMAIL" \
    --role=roles/secretmanager.secretAccessor --condition=None >/dev/null
retry gcloud secrets add-iam-policy-binding "$SECRET" --member="serviceAccount:$SA_GROUND_EMAIL" \
    --role=roles/secretmanager.secretVersionAdder --condition=None >/dev/null
retry gcloud secrets add-iam-policy-binding "$SECRET" --member="serviceAccount:$SA_SIM_EMAIL" \
    --role=roles/secretmanager.secretAccessor --condition=None >/dev/null

log "Secret $SECRET_AI (Anthropic API key for SpaceCDF's AI advisor; you add the key, README step 5b)"
if ! exists secrets describe "$SECRET_AI"; then
    gcloud secrets create "$SECRET_AI" --replication-policy=user-managed --locations="$REGION" \
        --labels=app=c2o
fi
retry gcloud secrets add-iam-policy-binding "$SECRET_AI" --member="serviceAccount:$SA_GROUND_EMAIL" \
    --role=roles/secretmanager.secretAccessor --condition=None >/dev/null

# Voice loops, part 1 (before the VMs boot): the LiveKit API key pair. The
# voice VM runs LiveKit with it; the ground VM's MCS signs tokens with it.
# Generated here once, on this computer, and piped straight into Secret
# Manager (never on a command line, never in a file). Rotate: add a new
# version the same way, then refresh both VMs (README "Voice loops").
if [ "$CREATE_VOICE_VM" = yes ]; then
    log "Secret $SECRET_VOICE (LiveKit API key pair for the voice loops)"
    if ! exists secrets describe "$SECRET_VOICE"; then
        gcloud secrets create "$SECRET_VOICE" --replication-policy=user-managed --locations="$REGION" \
            --labels=app=c2o
    fi
    if [ -z "$(gcloud secrets versions list "$SECRET_VOICE" --filter='state=ENABLED' --limit=1 \
            --format='value(name)' 2>/dev/null || true)" ]; then
        info "generating the key pair (first run)"
        python3 -c 'import secrets
print("LIVEKIT_API_KEY=API" + secrets.token_hex(6))
print("LIVEKIT_API_SECRET=" + secrets.token_urlsafe(32))' \
            | gcloud secrets versions add "$SECRET_VOICE" --data-file=- >/dev/null
    fi
    if ! exists iam service-accounts describe "$SA_VOICE_EMAIL"; then
        gcloud iam service-accounts create "$SA_VOICE" --display-name="C2O voice VM"
    fi
    retry gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA_VOICE_EMAIL" \
        --role=roles/logging.logWriter --condition=None --quiet >/dev/null
    for m in "$SA_VOICE_EMAIL" "$SA_GROUND_EMAIL"; do
        retry gcloud secrets add-iam-policy-binding "$SECRET_VOICE" --member="serviceAccount:$m" \
            --role=roles/secretmanager.secretAccessor --condition=None >/dev/null
    done
fi

log "Automatic start/stop (c2o schedule): Compute Engine service agent may start and stop VMs"
# Instance schedules act as the Compute Engine Service Agent; Google's
# documented role for it is Compute Instance Admin (v1) (it needs
# compute.instances.start and .stop). The agent exists once the Compute API is on.
project_number="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')"
retry gcloud projects add-iam-policy-binding "$PROJECT" \
    --member="serviceAccount:service-$project_number@compute-system.iam.gserviceaccount.com" \
    --role=roles/compute.instanceAdmin.v1 --condition=None --quiet >/dev/null

# ── 4. VMs ──────────────────────────────────────────────────────────────
log "Fixed internal addresses ($GROUND_IP ground, $SIM_IP simulator)"
if ! exists compute addresses describe "$ADDR_GROUND_INT" --region="$REGION"; then
    gcloud compute addresses create "$ADDR_GROUND_INT" --region="$REGION" --subnet="$SUBNET" \
        --addresses="$GROUND_IP"
fi
if [ "$CREATE_SIM_VM" = "yes" ] && ! exists compute addresses describe "$ADDR_SIM_INT" --region="$REGION"; then
    gcloud compute addresses create "$ADDR_SIM_INT" --region="$REGION" --subnet="$SUBNET" \
        --addresses="$SIM_IP"
fi

# vm NAME ROLE MACHINE IP TAG SA
vm() {
    local name="$1" role="$2" mtype="$3" ip="$4" tag="$5" sa="$6"
    local md="c2o-role=$role,c2o-repo=$REPO_URL,c2o-ref=$REPO_REF,c2o-domain=$DOMAIN,c2o-ground-ip=$GROUND_IP,c2o-secret=$SECRET,c2o-ai-secret=$SECRET_AI,c2o-rf-mode=$RF_MODE,enable-oslogin=TRUE"
    # Instructor accounts (VOICE_INSTRUCTORS): the welcome page shows the
    # instructor tools only to these (vm-bootstrap.sh writes SMO_INSTRUCTORS).
    md="$md,c2o-instructors=$voice_instr"
    # Course-video narration reviewers who are not instructors (VIDEO_REVIEWERS):
    # vm-bootstrap.sh writes SMO_VIDEO_REVIEWERS for the welcome page.
    md="$md,c2o-video-reviewers=$video_rev"
    # Draft-book reviewers who are not instructors (DRAFT_REVIEWERS): /drafts.
    md="$md,c2o-draft-reviewers=$draft_rev"
    # Voice loops: the ground VM's MCS signs LiveKit tokens (vm-bootstrap.sh
    # writes sim/docker/voice.env from these).
    if [ "$CREATE_VOICE_VM" = yes ]; then
        md="$md,c2o-voice-secret=$SECRET_VOICE,c2o-voice-host=$HOST_VOICE,c2o-voice-instructors=$voice_instr"
    fi
    if [ "$(vm_status "$name")" = "NONE" ]; then
        info "creating $name ($mtype, no external IP); first boot installs Docker and builds the image (10-15 min)"
        gcloud compute instances create "$name" --zone="$ZONE" --machine-type="$mtype" \
            --subnet="$SUBNET" --private-network-ip="$ip" --no-address --tags="$tag" \
            --service-account="$sa" --scopes=cloud-platform \
            --image-family=debian-12 --image-project=debian-cloud \
            --boot-disk-size="${BOOT_DISK_GB}GB" --boot-disk-type=pd-balanced \
            --shielded-secure-boot --shielded-vtpm --shielded-integrity-monitoring \
            --metadata="$md" --metadata-from-file=startup-script="$GCP_DIR/vm-bootstrap.sh" \
            --labels=app=c2o,role="$role"
    else
        info "$name exists: refreshing its startup script and settings (applied at next boot)"
        gcloud compute instances add-metadata "$name" --zone="$ZONE" \
            --metadata="$md" --metadata-from-file=startup-script="$GCP_DIR/vm-bootstrap.sh"
    fi
}
# VOICE_INSTRUCTORS -> one space-separated list of full addresses (gcloud
# --metadata splits on commas; a bare name means name@DOMAIN).
voice_instr=""
for v in $(printf '%s' "$VOICE_INSTRUCTORS" | tr ',;' '  '); do
    case "$v" in *@*) ;; *) v="$v@$DOMAIN" ;; esac
    case "$v" in *[!A-Za-z0-9._%+@-]*) die "VOICE_INSTRUCTORS: '$v' is not an email address" ;; esac
    voice_instr="${voice_instr:+$voice_instr }$(printf '%s' "$v" | tr '[:upper:]' '[:lower:]')"
done
# VIDEO_REVIEWERS -> the same normalised, space-separated form.
video_rev=""
for v in $(printf '%s' "$VIDEO_REVIEWERS" | tr ',;' '  '); do
    case "$v" in *@*) ;; *) v="$v@$DOMAIN" ;; esac
    case "$v" in *[!A-Za-z0-9._%+@-]*) die "VIDEO_REVIEWERS: '$v' is not an email address" ;; esac
    video_rev="${video_rev:+$video_rev }$(printf '%s' "$v" | tr '[:upper:]' '[:lower:]')"
done
# DRAFT_REVIEWERS -> the same normalised, space-separated form.
draft_rev=""
for v in $(printf '%s' "$DRAFT_REVIEWERS" | tr ',;' '  '); do
    case "$v" in *@*) ;; *) v="$v@$DOMAIN" ;; esac
    case "$v" in *[!A-Za-z0-9._%+@-]*) die "DRAFT_REVIEWERS: '$v' is not an email address" ;; esac
    draft_rev="${draft_rev:+$draft_rev }$(printf '%s' "$v" | tr '[:upper:]' '[:lower:]')"
done
log "VMs"
vm "$VM_GROUND" ground "$GROUND_MACHINE_TYPE" "$GROUND_IP" "$TAG_GROUND" "$SA_GROUND_EMAIL"
if [ "$CREATE_SIM_VM" = "yes" ]; then
    vm "$VM_SIM" sim "$SIM_MACHINE_TYPE" "$SIM_IP" "$TAG_SIM" "$SA_SIM_EMAIL"
fi

# ── 4b. Voice loops, part 2: the LiveKit VM ─────────────────────────────
# Its own small VM with a STATIC PUBLIC IP: WebRTC audio cannot pass through
# the HTTPS load balancer or IAP. Only LiveKit's ports are open; joining a
# loop needs a token that only the MCS (behind IAP) mints. No repo checkout:
# voice-bootstrap.sh writes the config and runs two pinned images.
voice_ip=""
if [ "$CREATE_VOICE_VM" = yes ]; then
    log "Voice loops server $VM_VOICE ($VOICE_MACHINE_TYPE, static IP, LiveKit)"
    if ! exists compute addresses describe "$ADDR_VOICE" --region="$REGION"; then
        gcloud compute addresses create "$ADDR_VOICE" --region="$REGION" --network-tier=PREMIUM
    fi
    voice_ip="$(gcloud compute addresses describe "$ADDR_VOICE" --region="$REGION" --format='value(address)')"
    # LiveKit's documented ports, from anywhere (students' home networks).
    fw "$FW_VOICE" "$VOICE_PORTS" "$TAG_VOICE" --source-ranges=0.0.0.0/0
    vmd="c2o-role=voice,c2o-voice-host=$HOST_VOICE,c2o-voice-turn-host=$HOST_VOICE_TURN,c2o-voice-secret=$SECRET_VOICE,c2o-acme-email=$VOICE_ACME_EMAIL,enable-oslogin=TRUE"
    if [ "$(vm_status "$VM_VOICE")" = "NONE" ]; then
        info "creating $VM_VOICE at $voice_ip; first boot installs Docker and starts LiveKit (3-5 min)"
        gcloud compute instances create "$VM_VOICE" --zone="$ZONE" --machine-type="$VOICE_MACHINE_TYPE" \
            --subnet="$SUBNET" --address="$voice_ip" --network-tier=PREMIUM --tags="$TAG_VOICE" \
            --service-account="$SA_VOICE_EMAIL" --scopes=cloud-platform \
            --image-family=debian-12 --image-project=debian-cloud \
            --boot-disk-size="${VOICE_DISK_GB}GB" --boot-disk-type=pd-balanced \
            --shielded-secure-boot --shielded-vtpm --shielded-integrity-monitoring \
            --metadata="$vmd" --metadata-from-file=startup-script="$GCP_DIR/voice-bootstrap.sh" \
            --labels=app=c2o,role=voice
    else
        info "$VM_VOICE exists: refreshing its startup script and settings (applied at next boot)"
        gcloud compute instances add-metadata "$VM_VOICE" --zone="$ZONE" \
            --metadata="$vmd" --metadata-from-file=startup-script="$GCP_DIR/voice-bootstrap.sh"
    fi
    [ -n "$voice_instr" ] || warn "VOICE_INSTRUCTORS is empty in c2o.env: nobody can join the Instructor / SIM loop."
fi

# ── 5. Load balancer back end ───────────────────────────────────────────
log "Instance group and named ports"
if ! exists compute instance-groups unmanaged describe "$IG" --zone="$ZONE"; then
    gcloud compute instance-groups unmanaged create "$IG" --zone="$ZONE"
fi
if ! gcloud compute instance-groups unmanaged list-instances "$IG" --zone="$ZONE" \
        --format='value(instance)' | grep -q "$VM_GROUND"; then
    gcloud compute instance-groups unmanaged add-instances "$IG" --zone="$ZONE" --instances="$VM_GROUND"
fi
# Named ports: the four core services, the welcome page, plus one per tool on that VM.
tool_port() { [ "$4" = "$want" ] && printf ',%s:%s' "$1" "$3"; return 0; }
want=ground; ground_tool_ports="$(tools_each tool_port)"
gcloud compute instance-groups unmanaged set-named-ports "$IG" --zone="$ZONE" \
    --named-ports="mcs:9090,planner:9091,instructor:8080,link:9100,portal:8090,vr:8098$ground_tool_ports"
if [ "$CREATE_SIM_VM" = yes ]; then
    # The sim VM gets its own group: a backend service sends traffic to every
    # VM in a group, and only the sim VM runs the instructor tools.
    if ! exists compute instance-groups unmanaged describe "$IG_SIM" --zone="$ZONE"; then
        gcloud compute instance-groups unmanaged create "$IG_SIM" --zone="$ZONE"
    fi
    if ! gcloud compute instance-groups unmanaged list-instances "$IG_SIM" --zone="$ZONE" \
            --format='value(instance)' | grep -q "$VM_SIM"; then
        gcloud compute instance-groups unmanaged add-instances "$IG_SIM" --zone="$ZONE" --instances="$VM_SIM"
    fi
    want=sim; sim_tool_ports="$(tools_each tool_port)"
    gcloud compute instance-groups unmanaged set-named-ports "$IG_SIM" --zone="$ZONE" \
        --named-ports="${sim_tool_ports#,}"
fi

log "Health checks (they bypass IAP; small JSON endpoints, every 10 s)"
hc() {  # hc NAME PORT PATH
    if exists compute health-checks describe "$1" --global; then
        gcloud compute health-checks update http "$1" --global --port="$2" --request-path="$3" \
            --check-interval=10s --timeout=5s --healthy-threshold=2 --unhealthy-threshold=3 >/dev/null
    else
        gcloud compute health-checks create http "$1" --global --port="$2" --request-path="$3" \
            --check-interval=10s --timeout=5s --healthy-threshold=2 --unhealthy-threshold=3
    fi
}
hc "$HC_OPS"  9090 /api/client-config
hc "$HC_PLAN" 9091 /api/time-source
hc "$HC_SIM"  8080 /healthz
hc "$HC_LINK" 9100 /healthz
hc "$HC_PORTAL" 8090 /healthz
hc "$HC_VR" 8098 /vr/healthz
# The engineering tools' front-end answers / only to a signed-in person (its
# workspace pages); its health check is /healthz.
tool_hc() { local path=/; [ "$1" = tools ] && path=/healthz; hc "$PREFIX-hc-$1" "$3" "$path"; }
tools_each tool_hc

log "Cloud Armor policy $ARMOR"
if ! exists compute security-policies describe "$ARMOR"; then
    gcloud compute security-policies create "$ARMOR" --description="C2O per-client rate limits"
fi
armor_rule() {  # armor_rule PRIORITY create-flags...
    local prio="$1"; shift
    if gcloud compute security-policies rules describe "$prio" --security-policy="$ARMOR" >/dev/null 2>&1; then
        gcloud compute security-policies rules update "$prio" --security-policy="$ARMOR" "$@" >/dev/null
    else
        gcloud compute security-policies rules create "$prio" --security-policy="$ARMOR" "$@"
    fi
}
# /link upgrades: a few reconnects a minute is normal; a flood earns a 10-min ban.
armor_rule 1000 --expression="request.path == '/link'" --action=rate-based-ban \
    --rate-limit-threshold-count="$LINK_RATE_PER_MIN" --rate-limit-threshold-interval-sec=60 \
    --ban-duration-sec=600 --conform-action=allow --exceed-action=deny-429 --enforce-on-key=ip \
    --description="link: per-IP upgrade rate"
# Everything else: generous per-IP throttle (a class may share one campus NAT IP).
armor_rule 2000 --src-ip-ranges='*' --action=throttle \
    --rate-limit-threshold-count="$UI_RATE_PER_MIN" --rate-limit-threshold-interval-sec=60 \
    --conform-action=allow --exceed-action=deny-429 --enforce-on-key=ip \
    --description="UIs: per-IP throttle"

log "Backend services"
# be NAME PORTNAME HEALTHCHECK
# timeout 3600 s: for a global external ALB the backend timeout is also the
# longest a WebSocket may stay open. The consoles and the agent reconnect.
be() {  # be NAME PORTNAME HEALTHCHECK [INSTANCE-GROUP]
    local group="${4:-$IG}"
    if ! exists compute backend-services describe "$1" --global; then
        gcloud compute backend-services create "$1" --global --load-balancing-scheme=EXTERNAL_MANAGED \
            --protocol=HTTP --port-name="$2" --health-checks="$3" --timeout=3600s
    fi
    gcloud compute backend-services update "$1" --global --port-name="$2" --health-checks="$3" \
        --timeout=3600s --security-policy="$ARMOR" >/dev/null
    if ! gcloud compute backend-services describe "$1" --global --format='value(backends[].group)' \
            | grep -q "/instanceGroups/$group\$"; then
        gcloud compute backend-services add-backend "$1" --global --instance-group="$group" \
            --instance-group-zone="$ZONE" --balancing-mode=UTILIZATION --max-utilization=0.8
    fi
}
be "$BE_OPS"  mcs        "$HC_OPS"
be "$BE_PLAN" planner    "$HC_PLAN"
be "$BE_SIM"  instructor "$HC_SIM"
be "$BE_LINK" link       "$HC_LINK"
be "$BE_PORTAL" portal   "$HC_PORTAL"
be "$BE_VR"   vr         "$HC_VR"
tool_be() {
    local group="$IG"; [ "$4" = sim ] && group="$IG_SIM"
    be "$PREFIX-be-$1" "$1" "$PREFIX-hc-$1" "$group"
}
tools_each tool_be

log "IAP on the welcome page, ops, plan, sim and the tool pages (Google-managed OAuth client: @$DOMAIN accounts only)"
tool_be_name() { [ "$5" = public ] || printf '%s-be-%s\n' "$PREFIX" "$1"; }
tool_public_be() { [ "$5" = public ] && printf '%s-be-%s\n' "$PREFIX" "$1"; return 0; }
for b in "$BE_PORTAL" "$BE_OPS" "$BE_PLAN" "$BE_SIM" $(tools_each tool_be_name); do
    # No oauth2-client-id: IAP uses the Google-managed client.
    gcloud compute backend-services update "$b" --global --iap=enabled >/dev/null
done
# /link must NOT be behind IAP: the agent is not a browser; its HMAC proves it.
# Nor /vr*: headset apps cannot sign in. That back end serves only the read-only VR
# streams and the request socket (proposals the Flight Director must accept).
# Nor the public tool pages (wall.$DOMAIN): read-only, their server is an allowlist.
for b in "$BE_LINK" "$BE_VR" $(tools_each tool_public_be); do
    if [ "$(gcloud compute backend-services describe "$b" --global --format='value(iap.enabled)')" = "True" ]; then
        gcloud compute backend-services update "$b" --global --iap=disabled >/dev/null
    fi
done
iap_grant() {  # iap_grant BACKEND GROUP
    gcloud iap web add-iam-policy-binding --resource-type=backend-services --service="$1" \
        --member="group:$2" --role=roles/iap.httpsResourceAccessor --condition=None >/dev/null
    info "$2 -> $1"
}
iap_grant "$BE_PORTAL" "$STUDENTS_GROUP"
iap_grant "$BE_PORTAL" "$INSTRUCTORS_GROUP"
iap_grant "$BE_OPS"  "$STUDENTS_GROUP"
iap_grant "$BE_OPS"  "$INSTRUCTORS_GROUP"
iap_grant "$BE_PLAN" "$STUDENTS_GROUP"
iap_grant "$BE_PLAN" "$INSTRUCTORS_GROUP"
iap_grant "$BE_SIM"  "$INSTRUCTORS_GROUP"
tool_iap() {
    [ "$5" = public ] && return 0
    [ "$5" = all ] && iap_grant "$PREFIX-be-$1" "$STUDENTS_GROUP"
    iap_grant "$PREFIX-be-$1" "$INSTRUCTORS_GROUP"
}
tools_each tool_iap

# Every screen shares one address and one certificate, so a browser reuses one
# connection for c2o.live, ops.c2o.live, ... (HTTP/2 connection pooling). IAP
# refuses a pooled request for a host it was not told about with "error code
# 51" (HTTP 429): list the course's own hosts as allowed domains.
iap_domains="$(mktemp)"
cat >"$iap_domains" <<EOF
accessSettings:
  allowedDomainsSettings:
    enable: true
    domains: ["$DOMAIN", "*.$DOMAIN"]
EOF
# A signed-in account that lacks the role for a screen (a student on sim.$DOMAIN) gets the
# public site's accounts page, with the contact line, instead of IAP's own page. [verify]
if [ "$PUBLIC_SITE" = yes ] && [ "$INCLUDE_APEX" = yes ]; then
    cat >>"$iap_domains" <<EOF
applicationSettings:
  accessDeniedPageSettings:
    accessDeniedPageUri: https://$DOMAIN/access/
    generateTroubleshootingUri: false
EOF
fi
gcloud iap settings set "$iap_domains" --project="$PROJECT" --resource-type=iap_web >/dev/null
rm -f "$iap_domains"
info "IAP allowed domains: $DOMAIN, *.$DOMAIN"

# Console seats (WP10): the MCS verifies IAP's signed header
# (X-Goog-IAP-JWT-Assertion); its audience names the backend service the
# request came through: ops (the MCS itself), sim (the instructor console's
# /api/seats*, answered on the ground by the GSG) and plan (the planner's
# uploads to the MCS carry the person). vm-bootstrap.sh writes them into the
# ground env as SMO_IAP_AUDIENCES; the VM's own account cannot read them.
log "IAP audiences for the MCS (signed-header verification)"
iap_aud=""
for b in "$BE_OPS" "$BE_SIM" "$BE_PLAN"; do
    bid="$(gcloud compute backend-services describe "$b" --global --format='value(id)')"
    [[ "$bid" =~ ^[0-9]+$ ]] || die "backend service $b has no numeric id ('$bid')"
    iap_aud="${iap_aud:+$iap_aud }/projects/$project_number/global/backendServices/$bid"
done
gcloud compute instances add-metadata "$VM_GROUND" --zone="$ZONE" \
    --metadata="c2o-iap-audiences=$iap_aud" >/dev/null
info "ground VM metadata c2o-iap-audiences set (applied by vm-bootstrap.sh refresh or the next boot)"
# The engineering tools (tools.$DOMAIN, tools/c2o_web) verify the same signed
# header against their own backend service only: a token minted for another
# screen is refused there, and the MCS does not accept the tools' audience.
bid="$(gcloud compute backend-services describe "$PREFIX-be-tools" --global --format='value(id)')"
[[ "$bid" =~ ^[0-9]+$ ]] || die "backend service $PREFIX-be-tools has no numeric id ('$bid')"
gcloud compute instances add-metadata "$VM_GROUND" --zone="$ZONE" \
    --metadata="c2o-iap-audience-tools=/projects/$project_number/global/backendServices/$bid" >/dev/null
info "ground VM metadata c2o-iap-audience-tools set"

# ── 5c. Public site: a bucket behind the load balancer, no sign-in ─────
# https://$DOMAIN/ (and www with SITE_WWW=yes) is a static site generated by
# deploy/public_site/build.py and copied here by `c2o site push`. No VM and no
# code run per visitor: Cloud Storage serves the files. The bucket is in $REGION
# (gcp.resourceLocations allows only Canadian locations), readable by allUsers,
# with uniform bucket-level access, no versioning, no soft delete, no usage logs.
# The load balancer adds the security headers of deploy/public_site/headers.txt.
# Org policies that can refuse this (README "Public site" has the fixes):
#   iam.allowedPolicyMemberDomains  refuses allUsers    -> project-level exception, or the VM fallback
#   storage.publicAccessPrevention  refuses public read -> project-level exception, or the VM fallback
site_public=no
if [ "$PUBLIC_SITE" = yes ]; then
    log "Public site: bucket gs://$SITE_BUCKET in $REGION, backend bucket $BE_SITE (no sign-in)"
    if ! gcloud storage buckets describe "gs://$SITE_BUCKET" --format='value(name)' >/dev/null 2>&1; then
        gcloud storage buckets create "gs://$SITE_BUCKET" --location="$REGION" --default-storage-class=STANDARD \
            --uniform-bucket-level-access --soft-delete-duration=0 \
            || die "could not create gs://$SITE_BUCKET. If the name is taken, set SITE_BUCKET in c2o.env. A location error: the bucket must be in $REGION (gcp.resourceLocations)."
    fi
    if ! gcloud storage buckets update "gs://$SITE_BUCKET" --uniform-bucket-level-access --no-versioning \
            --web-main-page-suffix=index.html --web-error-page=404.html --clear-log-bucket \
            --no-public-access-prevention >/dev/null; then
        warn "gs://$SITE_BUCKET: public access prevention could not be turned off (org policy storage.publicAccessPrevention?). README \"Public site\", Org policies."
    fi
    site_err="$(mktemp)"
    if gcloud storage buckets add-iam-policy-binding "gs://$SITE_BUCKET" --member=allUsers \
            --role=roles/storage.objectViewer --condition=None >/dev/null 2>"$site_err"; then
        site_public=yes
        info "gs://$SITE_BUCKET is readable by anyone (allUsers: Storage Object Viewer)"
    else
        warn "gs://$SITE_BUCKET could not be made public: $(head -c 400 "$site_err")"
        warn "  Usually the org policy iam.allowedPolicyMemberDomains (domain-restricted sharing) or"
        warn "  storage.publicAccessPrevention. README \"Public site\", Org policies: the exact fix, or the VM fallback."
    fi
    rm -f "$site_err"
    # security headers, one flag each (no value may contain a comma)
    hdr_args=()
    while IFS= read -r ln; do
        case "$ln" in ''|'#'*) continue ;; esac
        hdr_args+=("--custom-response-header=$ln")
    done < "$SITE_DIR/headers.txt"
    cdn_flag=--no-enable-cdn; [ "$SITE_CDN" = yes ] && cdn_flag=--enable-cdn
    if ! exists compute backend-buckets describe "$BE_SITE"; then
        # No --load-balancing-scheme: a global backend bucket with the field unset
        # serves global external Application Load Balancers; the API refuses
        # EXTERNAL_MANAGED at global scope.
        gcloud compute backend-buckets create "$BE_SITE" --gcs-bucket-name="$SITE_BUCKET" \
            "$cdn_flag" "${hdr_args[@]}" \
            --description="C2O public site (no sign-in)"
    fi
    gcloud compute backend-buckets update "$BE_SITE" --gcs-bucket-name="$SITE_BUCKET" "$cdn_flag" \
        "${hdr_args[@]}" >/dev/null
fi

# ── 5d. Class registry (on the welcome page) ───────────────────────────
# The registry lives on the ground VM (sim/tools/c2o_registry). It gets: the key that signs
# the account batches the admin page hands to `c2o users import` (the VM itself holds no
# Google admin credential), and the welcome page's IAP audience, so it checks IAP's signed
# header before it accepts a change.
log "Class registry: batch-signing key $SECRET_BATCH, the welcome page's IAP audience"
if ! exists secrets describe "$SECRET_BATCH"; then
    gcloud secrets create "$SECRET_BATCH" --replication-policy=user-managed --locations="$REGION" \
        --labels=app=c2o
fi
if [ -z "$(gcloud secrets versions list "$SECRET_BATCH" --filter='state=ENABLED' --limit=1 \
        --format='value(name)' 2>/dev/null || true)" ]; then
    info "generating the batch-signing key (first run; it never appears on a command line)"
    python3 -c 'import secrets; print(secrets.token_urlsafe(48))' \
        | gcloud secrets versions add "$SECRET_BATCH" --data-file=- >/dev/null
fi
retry gcloud secrets add-iam-policy-binding "$SECRET_BATCH" --member="serviceAccount:$SA_GROUND_EMAIL" \
    --role=roles/secretmanager.secretAccessor --condition=None >/dev/null
bid="$(gcloud compute backend-services describe "$BE_PORTAL" --global --format='value(id)')"
[[ "$bid" =~ ^[0-9]+$ ]] || die "backend service $BE_PORTAL has no numeric id ('$bid')"
gcloud compute instances add-metadata "$VM_GROUND" --zone="$ZONE" \
    --metadata="c2o-iap-audience-portal=/projects/$project_number/global/backendServices/$bid,c2o-user-cap=${USER_CAP:-50}" >/dev/null
info "ground VM metadata c2o-iap-audience-portal set (vm-bootstrap.sh refresh applies it)"
# SpaceCDF (design.$DOMAIN) reads the registry with the caller's forwarded IAP headers, whose
# signed token names the design screen's backend: the registry accepts that audience for reads too.
bid="$(gcloud compute backend-services describe "$PREFIX-be-design" --global --format='value(id)' 2>/dev/null || true)"
if [[ "$bid" =~ ^[0-9]+$ ]]; then
    gcloud compute instances add-metadata "$VM_GROUND" --zone="$ZONE" \
        --metadata="c2o-iap-audience-design=/projects/$project_number/global/backendServices/$bid" >/dev/null
    info "ground VM metadata c2o-iap-audience-design set (SpaceCDF's reads of the class registry)"
else
    warn "no backend service $PREFIX-be-design: SpaceCDF cannot copy roles from the class registry"
fi

# ── 5e. Timetable controller ────────────────────────────────────────────
# Cloud Scheduler (every 5 min) calls a Cloud Run function in $REGION that starts and stops
# the VMs from the timetable (README "Timetable controller"). It runs while every VM is off.
# Its service account may get, list, start and stop VMs (a custom role) and read and write
# its own bucket and the asleep/ folder of the public site's bucket; nothing else.
if [ "$CONTROLLER" = yes ]; then
    log "Timetable controller: bucket gs://$CONTROL_BUCKET, function $CTL_FN, job $CTL_JOB ($REGION)"
    gcloud services enable cloudscheduler.googleapis.com cloudfunctions.googleapis.com run.googleapis.com \
        cloudbuild.googleapis.com artifactregistry.googleapis.com >/dev/null
    if ! gcloud storage buckets describe "gs://$CONTROL_BUCKET" --format='value(name)' >/dev/null 2>&1; then
        gcloud storage buckets create "gs://$CONTROL_BUCKET" --location="$REGION" --default-storage-class=STANDARD \
            --uniform-bucket-level-access --public-access-prevention --soft-delete-duration=0 \
            || die "could not create gs://$CONTROL_BUCKET (name taken? set CONTROL_BUCKET in c2o.env)"
    fi
    if ! exists iam service-accounts describe "$SA_CTL_EMAIL"; then
        gcloud iam service-accounts create "$SA_CTL" --display-name="C2O timetable controller"
    fi
    ctl_perms="compute.instances.get,compute.instances.list,compute.instances.start,compute.instances.stop,compute.instances.resume,compute.zoneOperations.get"
    if gcloud iam roles describe "$CTL_ROLE" --project="$PROJECT" --format='value(name)' >/dev/null 2>&1; then
        gcloud iam roles update "$CTL_ROLE" --project="$PROJECT" --permissions="$ctl_perms" --quiet >/dev/null
    else
        gcloud iam roles create "$CTL_ROLE" --project="$PROJECT" --title="C2O timetable controller" \
            --description="Start and stop the C2O VMs" --permissions="$ctl_perms" --stage=GA >/dev/null
    fi
    retry gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA_CTL_EMAIL" \
        --role="projects/$PROJECT/roles/$CTL_ROLE" --condition=None --quiet >/dev/null
    retry gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$SA_CTL_EMAIL" \
        --role=roles/logging.logWriter --condition=None --quiet >/dev/null
    for m in "$SA_CTL_EMAIL" "$SA_GROUND_EMAIL"; do
        retry gcloud storage buckets add-iam-policy-binding "gs://$CONTROL_BUCKET" --member="serviceAccount:$m" \
            --role=roles/storage.objectAdmin >/dev/null
    done
    if [ "$PUBLIC_SITE" = yes ]; then
        retry gcloud storage buckets add-iam-policy-binding "gs://$SITE_BUCKET" --member="serviceAccount:$SA_CTL_EMAIL" \
            --role=roles/storage.objectAdmin \
            --condition="title=asleep-page,expression=resource.name.startsWith(\"projects/_/buckets/$SITE_BUCKET/objects/asleep/\")" >/dev/null
    fi
    gcloud compute instances add-metadata "$VM_GROUND" --zone="$ZONE" \
        --metadata="c2o-control-bucket=$CONTROL_BUCKET" >/dev/null
    # The function is built by Cloud Build as the project's default compute service account.
    # In a new organisation that account starts with no roles, and the build fails with
    # "missing permission on the build service account". Give it the builder role only.
    ctl_build_sa="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')-compute@developer.gserviceaccount.com"
    retry gcloud projects add-iam-policy-binding "$PROJECT" --member="serviceAccount:$ctl_build_sa" \
        --role=roles/cloudbuild.builds.builder --condition=None --quiet >/dev/null
    # The wake page's backend service is created before the function is deployed, because the
    # function is told that backend's sign-in audience (deploy_controller reads its id).
    if [ -n "$WAKE_USERS" ]; then
        if ! exists compute backend-services describe "$BE_WAKE" --global; then
            gcloud compute backend-services create "$BE_WAKE" --global --load-balancing-scheme=EXTERNAL_MANAGED >/dev/null
        fi
    fi
    deploy_controller
    retry gcloud functions add-invoker-policy-binding "$CTL_FN" --region="$REGION" \
        --member="serviceAccount:$SA_CTL_EMAIL" >/dev/null
    # Wake page (README "Wake page"): https://$HOST_APP/wake reaches the same function through
    # the load balancer, with sign-in (IAP) on and only WAKE_USERS admitted. The function still
    # refuses unauthenticated calls: IAP's own service agent is the only new invoker, and the
    # function checks IAP's signed header and the account's name itself.
    if [ -n "$WAKE_USERS" ]; then
        log "Wake page: https://$HOST_APP/wake for $WAKE_USERS"
        if ! gcloud compute network-endpoint-groups describe "$NEG_WAKE" --region="$REGION" --format='value(name)' >/dev/null 2>&1; then
            gcloud compute network-endpoint-groups create "$NEG_WAKE" --region="$REGION" \
                --network-endpoint-type=serverless --cloud-run-service="$CTL_FN" >/dev/null
        fi
        if ! gcloud compute backend-services describe "$BE_WAKE" --global --format='value(backends[].group)' \
                | grep -q "$NEG_WAKE"; then
            gcloud compute backend-services add-backend "$BE_WAKE" --global \
                --network-endpoint-group="$NEG_WAKE" --network-endpoint-group-region="$REGION" >/dev/null
        fi
        gcloud compute backend-services update "$BE_WAKE" --global --iap=enabled >/dev/null
        gcloud beta services identity create --service=iap.googleapis.com --project="$PROJECT" >/dev/null 2>&1 \
            || warn "could not confirm IAP's service agent (gcloud beta missing?). If https://$HOST_APP/wake answers 'access denied' after sign-in, run: gcloud components install beta, then this script again."
        iap_agent="service-$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')@gcp-sa-iap.iam.gserviceaccount.com"
        retry gcloud run services add-iam-policy-binding "$CTL_FN" --region="$REGION" \
            --member="serviceAccount:$iap_agent" --role=roles/run.invoker >/dev/null
        for u in $(printf '%s' "$WAKE_USERS" | tr ',;' '  '); do
            case "$u" in *@"$DOMAIN") ;; *) warn "wake page: $u is not an @$DOMAIN account; the sign-in will refuse it." ;; esac
            gcloud iap web add-iam-policy-binding --resource-type=backend-services --service="$BE_WAKE" \
                --member="user:$u" --role=roles/iap.httpsResourceAccessor --condition=None >/dev/null
        done
        info "wake page ready once the URL map below is imported"
    elif exists compute backend-services describe "$BE_WAKE" --global; then
        warn "WAKE_USERS is empty but $BE_WAKE exists: the function now answers 404 on /wake. Set WAKE_USERS again, or leave it."
    fi
    ctl_uri="$(gcloud functions describe "$CTL_FN" --region="$REGION" --format='value(serviceConfig.uri)')"
    [ -n "$ctl_uri" ] || die "the function $CTL_FN has no URL (deploy failed?)"
    sched_args=(--location="$REGION" --schedule="*/5 * * * *" --time-zone=Etc/UTC --uri="$ctl_uri"
                --http-method=post --oidc-service-account-email="$SA_CTL_EMAIL" --oidc-token-audience="$ctl_uri"
                --attempt-deadline=120s --description="C2O: start and stop the VMs from the timetable")
    if gcloud scheduler jobs describe "$CTL_JOB" --location="$REGION" --format='value(name)' >/dev/null 2>&1; then
        gcloud scheduler jobs update http "$CTL_JOB" "${sched_args[@]}" >/dev/null
    else
        gcloud scheduler jobs create http "$CTL_JOB" "${sched_args[@]}" >/dev/null
    fi
    info "every 5 minutes: $CTL_JOB -> $ctl_uri"
    if exists compute resource-policies describe "$PREFIX-schedule" --region="$REGION"; then
        warn "The old instance schedule $PREFIX-schedule also starts and stops the VMs. Remove it: c2o schedule clear"
    fi
fi

# ── 6. Load balancer front end ──────────────────────────────────────────
log "URL map (host rules; only link.$DOMAIN/link, the VR paths, wall and the public site skip IAP)"
bs() { printf 'https://www.googleapis.com/compute/v1/projects/%s/global/backendServices/%s' "$PROJECT" "$1"; }
bb() { printf 'https://www.googleapis.com/compute/v1/projects/%s/global/backendBuckets/%s' "$PROJECT" "$1"; }
# app.$DOMAIN always shows the welcome page (behind IAP). The apex ($DOMAIN, with
# INCLUDE_APEX=yes) shows the public site (PUBLIC_SITE=yes) or, as before
# 2026-12-06, the welcome page. Every screen keeps its own host.
apex_rule=""; apex_matcher=""
if [ "$INCLUDE_APEX" = "yes" ] && [ "$PUBLIC_SITE" = yes ]; then
    apex_rule="  - hosts:
    - $DOMAIN
    pathMatcher: site"
    # Old signed-in addresses on the apex (the draft library, the welcome page's API) go
    # to the welcome page's new host; everything else is the bucket.
    apex_matcher="  - name: site
    defaultService: $(bb "$BE_SITE")
    pathRules:
      - paths:
        - /drafts
        - /drafts/*
        - /api/*
        urlRedirect:
          hostRedirect: $HOST_APP
          httpsRedirect: true
          redirectResponseCode: FOUND
          stripQuery: false"
    if [ "$SITE_WWW" = yes ]; then
        apex_rule="$apex_rule
  - hosts:
    - $HOST_WWW
    pathMatcher: www"
        apex_matcher="$apex_matcher
  - name: www
    defaultUrlRedirect:
      hostRedirect: $DOMAIN
      httpsRedirect: true
      redirectResponseCode: MOVED_PERMANENTLY_DEFAULT
      stripQuery: false"
    fi
elif [ "$INCLUDE_APEX" = "yes" ]; then
    apex_rule="  - hosts:
    - $DOMAIN
    pathMatcher: portal"
fi
tool_hostrule() { printf '  - hosts:\n    - %s.%s\n    pathMatcher: %s\n' "$2" "$DOMAIN" "$1"; }
tool_matcher()  { printf '  - name: %s\n    defaultService: %s\n' "$1" "$(bs "$PREFIX-be-$1")"; }
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
# A host this map does not name (a stray DNS record, the bare IP) is redirected to the welcome
# page, never served: before 2026-11-19 it fell through to mission control, so a public name
# added to DNS before its rule existed showed the MCS (behind IAP, but a signed-in browser
# would not notice). `c2o check` verifies this from outside.
default_host="$DOMAIN"; [ "$INCLUDE_APEX" = "yes" ] || default_host="$HOST_APP"
# While the timetable controller has a screen's VM stopped, the load balancer has no healthy
# back end and answers 503 (502 or 504 while containers restart or do not answer); it then shows
# the "asleep" page the controller keeps in the public
# site's bucket (asleep/index.html: next session, where the open material is, the contact line)
# instead of its own error text. Not every 5xx: an application's own 500 must show as an error,
# not as "asleep" (2026-12-16). [verify] that this covers the LB's own "no healthy upstream".
err_policy=""
if [ "$CONTROLLER" = yes ] && [ "$PUBLIC_SITE" = yes ]; then
    err_policy="defaultCustomErrorResponsePolicy:
  errorService: $(bb "$BE_SITE")
  errorResponseRules:
  - matchResponseCodes:
    - 502
    - 503
    - 504
    path: /asleep/index.html
    overrideResponseCode: 503"
fi
# The wake page lives on the welcome page's host, so the owner's sign-in there covers it.
wake_rule=""
if [ "$CONTROLLER" = yes ] && [ -n "$WAKE_USERS" ]; then
    wake_rule="    pathRules:
      - paths:
        - /wake
        - /wake/*
        service: $(bs "$BE_WAKE")"
fi
cat > "$tmp/urlmap.yaml" <<EOF
name: $URLMAP
defaultUrlRedirect:
  hostRedirect: $default_host
  pathRedirect: /
  httpsRedirect: true
  redirectResponseCode: FOUND
  stripQuery: true
$err_policy
hostRules:
$apex_rule
  - hosts:
    - $HOST_APP
    pathMatcher: portal
  - hosts:
    - $HOST_OPS
    pathMatcher: ops
  - hosts:
    - $HOST_PLAN
    pathMatcher: plan
  - hosts:
    - $HOST_SIM
    pathMatcher: sim
  - hosts:
    - $HOST_LINK
    pathMatcher: link
$(tools_each tool_hostrule)
pathMatchers:
$apex_matcher
  - name: portal
    defaultService: $(bs "$BE_PORTAL")
$wake_rule
  - name: ops
    defaultService: $(bs "$BE_OPS")
    pathRules:
      # VR headsets (docs VR_INTERFACE_ICD): no sign-in on these paths only
      # (smo-vr/1 at /vr..., the same in spacecraft axes, smo-vr/2, at /vr2...).
      - paths:
        - /vr
        - /vr/power
        - /vr2
        - /vr2/power
        - /vr/requests
        service: $(bs "$BE_VR")
  - name: plan
    defaultService: $(bs "$BE_PLAN")
  - name: sim
    defaultService: $(bs "$BE_SIM")
  - name: link
    # Any other path on link.$DOMAIN goes to the IAP-protected MCS.
    defaultService: $(bs "$BE_OPS")
    pathRules:
      - paths:
        - /link
        service: $(bs "$BE_LINK")
$(tools_each tool_matcher)
EOF
gcloud compute url-maps import "$URLMAP" --global --source="$tmp/urlmap.yaml" --quiet >/dev/null
info "URL map: unknown hosts redirect to https://$default_host/; run 'c2o check' once the certificate is active"

cat > "$tmp/redirect.yaml" <<EOF
name: $REDIRECT_MAP
defaultUrlRedirect:
  httpsRedirect: true
  redirectResponseCode: MOVED_PERMANENTLY_DEFAULT
  stripQuery: false
EOF
gcloud compute url-maps import "$REDIRECT_MAP" --global --source="$tmp/redirect.yaml" --quiet >/dev/null

log "TLS: Google-managed certificate for $CERT_DOMAINS"
if ! exists compute ssl-policies describe "$SSL_POLICY" --global; then
    gcloud compute ssl-policies create "$SSL_POLICY" --global --profile=MODERN --min-tls-version=1.2
fi
if exists compute ssl-certificates describe "$CERT" --global; then
    have="$(gcloud compute ssl-certificates describe "$CERT" --global --format='value(managed.domains)' | tr ';' ',')"
    if [ "$(tr ',' '\n' <<<"$have" | sort | paste -sd, -)" != "$(tr ',' '\n' <<<"$CERT_DOMAINS" | sort | paste -sd, -)" ]; then
        warn "Certificate $CERT covers [$have] but c2o.env now wants [$CERT_DOMAINS]. A managed certificate's domains cannot change: see README Troubleshooting, 'Changing the certificate's names'."
    fi
else
    gcloud compute ssl-certificates create "$CERT" --global --domains="$CERT_DOMAINS"
fi
# The tool pages are on a second certificate: managed certificates cannot
# gain names, and a separate one leaves the main certificate untouched. Its
# name follows its name list (common.sh), so a new list gets a new one.
tool_host() { printf '%s.%s\n' "$2" "$DOMAIN"; }
want_tools="$(tools_each tool_host | paste -sd, -)"
sha6() { if command -v sha1sum >/dev/null; then sha1sum; else shasum; fi | cut -c1-6; }  # macOS: shasum
CERT_TOOLS="$CERT_TOOLS_PREFIX-$(printf '%s' "$want_tools" | sha6)"
if ! exists compute ssl-certificates describe "$CERT_TOOLS" --global; then
    log "TLS: managed certificate $CERT_TOOLS for the tool pages ($want_tools)"
    gcloud compute ssl-certificates create "$CERT_TOOLS" --global --domains="$want_tools"
fi

# The welcome page's host (and www with SITE_WWW=yes): one certificate each, so a www
# record that is not ready yet never holds up app.$DOMAIN.
proxy_certs="$CERT,$CERT_TOOLS,$CERT_APP"
if ! exists compute ssl-certificates describe "$CERT_APP" --global; then
    log "TLS: managed certificate $CERT_APP for $HOST_APP"
    gcloud compute ssl-certificates create "$CERT_APP" --global --domains="$HOST_APP"
fi
if [ "$PUBLIC_SITE" = yes ] && [ "$SITE_WWW" = yes ]; then
    proxy_certs="$proxy_certs,$CERT_WWW"
    if ! exists compute ssl-certificates describe "$CERT_WWW" --global; then
        log "TLS: managed certificate $CERT_WWW for $HOST_WWW"
        gcloud compute ssl-certificates create "$CERT_WWW" --global --domains="$HOST_WWW"
    fi
fi
if exists compute target-https-proxies describe "$T_HTTPS" --global; then
    gcloud compute target-https-proxies update "$T_HTTPS" --global --url-map="$URLMAP" \
        --ssl-certificates="$proxy_certs" --ssl-policy="$SSL_POLICY" >/dev/null
else
    gcloud compute target-https-proxies create "$T_HTTPS" --global --url-map="$URLMAP" \
        --ssl-certificates="$proxy_certs" --ssl-policy="$SSL_POLICY"
fi
if ! exists compute target-http-proxies describe "$T_HTTP" --global; then
    gcloud compute target-http-proxies create "$T_HTTP" --global --url-map="$REDIRECT_MAP"
fi

if ! exists compute addresses describe "$LB_IP" --global; then
    gcloud compute addresses create "$LB_IP" --global --ip-version=IPV4 --network-tier=PREMIUM
fi
ensure_forwarding_rules

# Tool certificates from an older name list are detached now: delete them.
for old in $(gcloud compute ssl-certificates list --global \
        --filter="name ~ ^$CERT_TOOLS_PREFIX" --format='value(name)' 2>/dev/null); do
    [ "$old" = "$CERT_TOOLS" ] && continue
    info "deleting the superseded tool certificate $old"
    gcloud compute ssl-certificates delete "$old" --global --quiet || warn "could not delete $old; delete it by hand"
done

# ── Done ────────────────────────────────────────────────────────────────
ip="$(gcloud compute addresses describe "$LB_IP" --global --format='value(address)')"
log "Setup finished."
cat <<EOF

    Load balancer IP: $ip

    Add these A records at Squarespace (README step 6), TTL 1 hour or less:

        Name (host)   Type   Data
EOF
[ "$INCLUDE_APEX" = "yes" ] && printf '        %-13s A      %s\n' "@" "$ip"
for h in app ops plan sim link; do printf '        %-13s A      %s\n' "$h" "$ip"; done
if [ "$PUBLIC_SITE" = yes ] && [ "$SITE_WWW" = yes ]; then
    printf '        %-13s A      %s   (delete any www CNAME first)\n' "www" "$ip"
fi
tool_dns() { printf '        %-13s A      %s\n' "$2" "$ip"; }
tools_each tool_dns
if [ -n "$voice_ip" ]; then
    printf '\n    Voice loops: two more A records, to the VOICE VM address (not the load\n'
    printf '    balancer). Its Caddy obtains their certificates once they resolve:\n\n'
    printf '        %-13s A      %s\n' "voice" "$voice_ip" "voice-turn" "$voice_ip"
fi
cat <<EOF

    Then watch the certificates (README step 7):
        gcloud compute ssl-certificates describe $CERT --global --format='yaml(managed)'
        gcloud compute ssl-certificates describe $CERT_TOOLS --global --format='yaml(managed)'
        gcloud compute ssl-certificates describe $CERT_APP --global --format='yaml(managed)'

    SpaceCDF's AI advisor needs an Anthropic API key (optional; README step 5b):
        printf %s 'sk-ant-...' | gcloud secrets versions add $SECRET_AI --data-file=-

    Public site (https://$DOMAIN/, no sign-in; the welcome page is now https://$HOST_APP/):
        c2o site build && c2o site push        then: c2o check
EOF
if [ "$PUBLIC_SITE" = yes ] && [ "$site_public" != yes ]; then
    printf '        NOT PUBLIC YET: gs://%s refused allUsers (see the warning above).\n' "$SITE_BUCKET"
fi
cat <<EOF

    The VMs are booting and building the image now (10-15 min). Progress:
        gcloud compute instances get-serial-port-output $VM_GROUND --zone=$ZONE | grep c2o-bootstrap
EOF
