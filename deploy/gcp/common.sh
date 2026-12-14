# shellcheck shell=bash disable=SC2034  # names below are used by the scripts that source this
# Shared settings and helpers for the C2O Google Cloud scripts.
# Sourced by setup.sh, start.sh, stop.sh, rotate-link-secret.sh, teardown.sh.

GCP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$GCP_DIR/../.." && pwd)"

log()  { printf '\n==> %s\n' "$*"; }
info() { printf '    %s\n' "$*"; }
warn() { printf '\n!!  %s\n' "$*" >&2; }
die()  { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

# ── Settings ────────────────────────────────────────────────────────────
C2O_ENV="${C2O_ENV:-$GCP_DIR/c2o.env}"
[ -f "$C2O_ENV" ] || die "$C2O_ENV not found. Run:  cp $GCP_DIR/c2o.env.example $GCP_DIR/c2o.env  and edit PROJECT."
# shellcheck source=c2o.env.example
. "$C2O_ENV"

: "${PROJECT:?set PROJECT in c2o.env}"
: "${REGION:?set REGION in c2o.env}"
: "${ZONE:?set ZONE in c2o.env}"
: "${DOMAIN:?set DOMAIN in c2o.env}"
: "${INSTRUCTORS_GROUP:?set INSTRUCTORS_GROUP in c2o.env}"
: "${STUDENTS_GROUP:?set STUDENTS_GROUP in c2o.env}"
INCLUDE_APEX="${INCLUDE_APEX:-yes}"
SIM_MODE="${SIM_MODE:-cloud}"
RF_MODE="${RF_MODE:-FRAME}"
case "$RF_MODE" in FRAME|RF) ;; *) die "RF_MODE in c2o.env must be FRAME or RF (got $RF_MODE)" ;; esac
REPO_URL="${REPO_URL:-https://github.com/FNewland/C2O.git}"
REPO_REF="${REPO_REF:-main}"
GROUND_MACHINE_TYPE="${GROUND_MACHINE_TYPE:-e2-standard-2}"
SIM_MACHINE_TYPE="${SIM_MACHINE_TYPE:-e2-standard-2}"
BOOT_DISK_GB="${BOOT_DISK_GB:-30}"
SUBNET_RANGE="${SUBNET_RANGE:-10.20.0.0/24}"
GROUND_IP="${GROUND_IP:-10.20.0.10}"
SIM_IP="${SIM_IP:-10.20.0.11}"
CREATE_SIM_VM="${CREATE_SIM_VM:-yes}"
UI_RATE_PER_MIN="${UI_RATE_PER_MIN:-6000}"
LINK_RATE_PER_MIN="${LINK_RATE_PER_MIN:-30}"
PREFIX="${PREFIX:-c2o}"
# Voice loops (README "Voice loops"): LiveKit on its own small VM with a
# static public IP (audio cannot pass through IAP).
CREATE_VOICE_VM="${CREATE_VOICE_VM:-yes}"
VOICE_MACHINE_TYPE="${VOICE_MACHINE_TYPE:-e2-small}"
VOICE_DISK_GB="${VOICE_DISK_GB:-10}"
VOICE_INSTRUCTORS="${VOICE_INSTRUCTORS:-}"   # emails with the instructor role on the loops
VIDEO_REVIEWERS="${VIDEO_REVIEWERS:-}"       # emails who may review course-video narration
DRAFT_REVIEWERS="${DRAFT_REVIEWERS:-}"       # emails who may read and annotate the draft books (/drafts)
VOICE_ACME_EMAIL="${VOICE_ACME_EMAIL:-}"     # Let's Encrypt contact (optional)
# Public site (README "Public site"): https://$DOMAIN/ is a static site in a Cloud Storage
# bucket, open without sign-in; the signed-in welcome page is at https://app.$DOMAIN/.
PUBLIC_SITE="${PUBLIC_SITE:-yes}"            # no: the apex shows the welcome page, as before
SITE_BUCKET="${SITE_BUCKET:-$PROJECT-site}"  # bucket names are global: the project id makes it unique
SITE_WWW="${SITE_WWW:-no}"                   # yes: www.$DOMAIN redirects to $DOMAIN (needs its A record first)
SITE_CDN="${SITE_CDN:-no}"                   # yes: Cloud CDN on the bucket (cache at Google's edge)
# Class registry and timetable controller (README "Class registry and accounts", "Timetable
# controller"): the VMs follow the timetable kept on the admin page.
CONTROLLER="${CONTROLLER:-yes}"              # no: start and stop by hand (c2o up / c2o down)
CONTROL_BUCKET="${CONTROL_BUCKET:-$PROJECT-control}"
STUDENTS_OU="${STUDENTS_OU:-}"               # e.g. /Students: where c2o users import puts student accounts
CONTACT_EMAIL="${CONTACT_EMAIL:-franz.newland@gmail.com}"   # on the "asleep" page

# Every gcloud call goes to this project, whatever the Cloud Shell default is.
export CLOUDSDK_CORE_PROJECT="$PROJECT"

# Every gcloud call in these scripts goes through this wrapper. A dropped
# connection (timeout, reset, TLS EOF: "gcloud crashed (...Error)") is
# retried up to 4 times with a growing pause, so a flaky network does not
# stop setup.sh halfway. Real errors (permissions, bad arguments) are not
# retried: they fail at once as before.
#
# The real binary is called by its path, not as `command gcloud`: under
# macOS bash 3.2 a failing `command X || ...` still ends a `set -e` script,
# so every "does it exist?" check that answered no would stop the script.
gcloud() {
    local n=0 rc errf bin
    bin="$(type -P gcloud)" || { echo "gcloud not found on PATH" >&2; return 127; }
    errf="$(mktemp)"
    while :; do
        rc=0
        "$bin" "$@" 2>"$errf" || rc=$?
        if [ "$rc" -ne 0 ] && [ "$n" -lt 4 ] && grep -qE \
            'gcloud crashed \((ConnectTimeout|ConnectionError|SSLError|ReadTimeout|RemoteDisconnected|ProtocolError)|Connection (aborted|reset)|timed out' "$errf"; then
            n=$((n + 1))
            printf '    (network dropped; retrying in %s s, attempt %s of 4)\n' "$((n * 10))" "$n" >&2
            sleep "$((n * 10))"
            continue
        fi
        # Google API rate limit (HTTP 429 / RESOURCE_EXHAUSTED): wait it out.
        if [ "$rc" -ne 0 ] && [ "$n" -lt 4 ] && grep -qE \
            "'status': 429|RESOURCE_EXHAUSTED|RATE_LIMIT_EXCEEDED|Quota exceeded for quota metric" "$errf"; then
            n=$((n + 1))
            printf '    (Google API rate limit; retrying in %s s, attempt %s of 4)\n' "$((n * 20))" "$n" >&2
            sleep "$((n * 20))"
            continue
        fi
        cat "$errf" >&2; rm -f "$errf"
        return "$rc"
    done
}

# ── Resource names ──────────────────────────────────────────────────────
NET="$PREFIX-vpc"
SUBNET="$PREFIX-subnet"
ROUTER="$PREFIX-router"
NAT="$PREFIX-nat"
FW_LB="$PREFIX-allow-lb"
FW_IAP="$PREFIX-allow-iap-ssh"
FW_SIM="$PREFIX-allow-sim-link"
FW_LB_SIM="$PREFIX-allow-lb-sim"
FW_PORTAL_SIM="$PREFIX-allow-portal-probe"
TAG_GROUND="$PREFIX-ground"
TAG_SIM="$PREFIX-sim"
SA_GROUND="$PREFIX-ground"
SA_SIM="$PREFIX-sim"
SA_GROUND_EMAIL="$SA_GROUND@$PROJECT.iam.gserviceaccount.com"
SA_SIM_EMAIL="$SA_SIM@$PROJECT.iam.gserviceaccount.com"
SECRET="$PREFIX-link-session"
ADDR_GROUND_INT="$PREFIX-ground-int"
ADDR_SIM_INT="$PREFIX-sim-int"
VM_GROUND="$PREFIX-ground-vm"
VM_SIM="$PREFIX-sim-vm"
IG="$PREFIX-ground-ig"
IG_SIM="$PREFIX-sim-ig"
HC_OPS="$PREFIX-hc-ops"
HC_PLAN="$PREFIX-hc-plan"
HC_SIM="$PREFIX-hc-sim"
HC_LINK="$PREFIX-hc-link"
HC_PORTAL="$PREFIX-hc-portal"
HC_VR="$PREFIX-hc-vr"
BE_OPS="$PREFIX-be-ops"
BE_PLAN="$PREFIX-be-plan"
BE_SIM="$PREFIX-be-sim"
BE_LINK="$PREFIX-be-link"
BE_PORTAL="$PREFIX-be-portal"
BE_VR="$PREFIX-be-vr"          # ops.$DOMAIN/vr*: the VR headset streams and requests, no sign-in
BE_SITE="$PREFIX-be-site"      # $DOMAIN (and www): the public site's bucket, no sign-in
ARMOR="$PREFIX-armor"
URLMAP="$PREFIX-urlmap"
REDIRECT_MAP="$PREFIX-http-redirect"
CERT="$PREFIX-cert"
SECRET_AI="$PREFIX-anthropic-key"
SSL_POLICY="$PREFIX-tls"
T_HTTPS="$PREFIX-https-proxy"
T_HTTP="$PREFIX-http-proxy"
LB_IP="$PREFIX-lb-ip"
FR_HTTPS="$PREFIX-fr-https"
FR_HTTP="$PREFIX-fr-http"
VM_VOICE="$PREFIX-voice-vm"
TAG_VOICE="$PREFIX-voice"
SA_VOICE="$PREFIX-voice"
SA_VOICE_EMAIL="$SA_VOICE@$PROJECT.iam.gserviceaccount.com"
ADDR_VOICE="$PREFIX-voice-ip"
FW_VOICE="$PREFIX-allow-voice"
SECRET_VOICE="$PREFIX-livekit-keys"
SECRET_BATCH="$PREFIX-registry-batch-key"   # signs the admin page's account batches
SA_CTL="$PREFIX-controller"
SA_CTL_EMAIL="$SA_CTL@$PROJECT.iam.gserviceaccount.com"
CTL_FN="$PREFIX-controller"                  # Cloud Run function (2nd gen), in REGION
CTL_JOB="$PREFIX-controller-tick"            # Cloud Scheduler job, every 5 minutes, in REGION
CTL_ROLE="c2oController"                     # custom role: get, list, start, stop VMs; nothing else
# The wake page (README "Wake page"): https://app.$DOMAIN/wake, served by the controller's
# function behind the load balancer's sign-in, so it answers while every VM is off.
# WAKE_USERS: the accounts that may use it, separated by spaces (accounts of this
# organisation; the Google-managed sign-in admits no others). Empty: no wake page.
WAKE_USERS="${WAKE_USERS:-}"
BE_WAKE="$PREFIX-be-wake"                    # backend service (sign-in on) in front of the function
NEG_WAKE="$PREFIX-neg-wake"                  # serverless network endpoint group, in REGION
# LiveKit's documented single-VM ports: 443 (WSS signalling + TURN/TLS, split
# by SNI in Caddy), 80 (Let's Encrypt), 7881/tcp (ICE over TCP), 3478/udp
# (TURN/UDP), 50000-60000/udp (ICE over UDP).
VOICE_PORTS="tcp:80,tcp:443,tcp:7881,udp:3478,udp:50000-60000"

HOST_OPS="ops.$DOMAIN"
HOST_PLAN="plan.$DOMAIN"
HOST_SIM="sim.$DOMAIN"
HOST_LINK="link.$DOMAIN"
HOST_APP="app.$DOMAIN"                # the signed-in welcome page (portal.py)
HOST_WWW="www.$DOMAIN"
SITE_DIR="$REPO_ROOT/deploy/public_site"
HOST_VOICE="voice.$DOMAIN"            # A record -> the voice VM's own IP (not the LB)
HOST_VOICE_TURN="voice-turn.$DOMAIN"  # same IP; TURN/TLS needs its own name and certificate
CERT_DOMAINS="$HOST_OPS,$HOST_PLAN,$HOST_SIM,$HOST_LINK"
[ "$INCLUDE_APEX" = "yes" ] && CERT_DOMAINS="$DOMAIN,$CERT_DOMAINS"

# Tool pages, one host each (the tools use root-relative URLs, so each needs
# its own host rather than a path prefix). Fields:
#   key  host-label  port  where(ground|sim)  who(all|instructors|public)  title
# tools.$DOMAIN is the engineering tools' web front-end (tools/c2o_web): one
# page per installed tool at /<tool>, its health check at /healthz.
# "all" = students + instructors. "public" = no sign-in at all (IAP off): only for a
# read-only page whose server is its own allowlist (wall: tools/wall.py). Ground tools run on the ground VM; the
# instructor tools run next to the simulator on the sim VM (the scenario
# generator must write where the simulator reads).
TOOLS="
tm        tm         8092 ground all         Delayed-TM viewer
orbit     orbit      8093 ground all         Orbit tools
radio     radio      8094 ground all         Radio view (RF bridge)
docs      docs       8095 ground all         Documentation
wall      wall       8099 ground public      Wall display (read-only, no sign-in)
design    design     8000 ground all         SpaceCDF design tool
tools     tools      8100 ground all         Engineering tools (one page per tool)
scenarios scenarios  8096 sim    instructors Scenario generator
adcs      adcs       8097 sim    instructors ADCS failure viewer
"
# On their own certificate, so adding them never re-provisions the main one.
# A managed certificate cannot gain names, so its name carries a hash of its
# name list: changing the list makes setup.sh create a new certificate, swap
# it in and delete the old one.
TOOL_HOSTS="$(awk 'NF{printf "%s%s.'"$DOMAIN"'", (n++?",":""), $2}' <<<"$TOOLS")"
CERT_TOOLS_PREFIX="$PREFIX-cert-tools"
# app. and www. get certificates of their own for the same reason: the main one never changes.
CERT_APP="$PREFIX-cert-app"
CERT_WWW="$PREFIX-cert-www"

# ── Helpers ─────────────────────────────────────────────────────────────
# exists <gcloud args...>: true if `gcloud <args> --format=value(name)` succeeds.
exists() { gcloud "$@" --format='value(name)' >/dev/null 2>&1; }

vm_status() {  # vm_status NAME -> RUNNING / TERMINATED / ... / NONE
    gcloud compute instances describe "$1" --zone="$ZONE" --format='value(status)' 2>/dev/null || echo NONE
}

require_gcloud_login() {
    command -v gcloud >/dev/null || die "gcloud not found. Run this in Google Cloud Shell."
    local acct
    acct="$(gcloud config get-value account 2>/dev/null || true)"
    [ -n "$acct" ] || die "gcloud is not signed in. In Cloud Shell sign in to the console as your @$DOMAIN admin, or run: gcloud auth login"
    case "$acct" in
        *@"$DOMAIN") ;;
        *) warn "gcloud is signed in as $acct, not an @$DOMAIN account. The project lives in the $DOMAIN organisation; if a step fails with PERMISSION_DENIED, open Cloud Shell from the console while signed in as your @$DOMAIN admin." ;;
    esac
    # Bill API quota to our own project. Without a quota project, gcloud
    # counts calls against Google's shared gcloud client project
    # (32555940559), whose per-minute limit is shared with everyone and
    # answers HTTP 429 at busy times. A brand-new project may not have the
    # APIs enabled yet, so fall back to the default if that fails.
    local err
    if CLOUDSDK_BILLING_QUOTA_PROJECT="$PROJECT" gcloud projects describe "$PROJECT" \
            --format='value(projectId)' >/dev/null 2>&1; then
        export CLOUDSDK_BILLING_QUOTA_PROJECT="$PROJECT"
        return 0
    fi
    if ! err="$(gcloud projects describe "$PROJECT" --format='value(projectId)' 2>&1 >/dev/null)"; then
        case "$err" in
            *Reauthentication*|*invalid_grant*|*"auth login"*|*"refresh"*token*)
                die "your gcloud sign-in has expired. Run: gcloud auth login $acct  (then try again)" ;;
            *PERMISSION_DENIED*|*"does not have permission"*|*403*)
                die "gcloud ($acct) has no access to $PROJECT. Switch profile: bash deploy/gcp/switch.sh c2o" ;;
            *NOT_FOUND*|*404*|*"not found"*)
                die "Project $PROJECT not found. Create it first: README step 4." ;;
            *) die "could not reach project $PROJECT. gcloud said:
$err" ;;
        esac
    fi
}

# The two LB forwarding rules (the only LB parts billed by the hour that
# stop.sh --lb removes). Needs the IP and both target proxies to exist.
ensure_forwarding_rules() {
    if ! exists compute forwarding-rules describe "$FR_HTTPS" --global; then
        info "creating $FR_HTTPS (443)"
        gcloud compute forwarding-rules create "$FR_HTTPS" --global \
            --load-balancing-scheme=EXTERNAL_MANAGED --network-tier=PREMIUM \
            --address="$LB_IP" --target-https-proxy="$T_HTTPS" --ports=443
    fi
    if ! exists compute forwarding-rules describe "$FR_HTTP" --global; then
        info "creating $FR_HTTP (80, redirects to https)"
        gcloud compute forwarding-rules create "$FR_HTTP" --global \
            --load-balancing-scheme=EXTERNAL_MANAGED --network-tier=PREMIUM \
            --address="$LB_IP" --target-http-proxy="$T_HTTP" --ports=80
    fi
}

ssh_vm() {  # ssh_vm VM 'command'   (IAP tunnel; the VMs have no external IP)
    gcloud compute ssh "$1" --zone="$ZONE" --tunnel-through-iap --command="$2"
}

# deploy_controller: (re)deploy the timetable controller's function from this checkout
# (deploy/gcp/controller/main.py plus sim/tools/c2o_registry's controller, timetable, tz and
# catalog modules, copied into a temporary folder). setup.sh and `c2o schedule deploy` call it.
deploy_controller() {
    local stage
    stage="$(mktemp -d "${TMPDIR:-/tmp}/c2o-ctl.XXXXXX")"
    mkdir -p "$stage/c2o_registry"
    cp "$GCP_DIR/controller/main.py" "$GCP_DIR/controller/requirements.txt" "$stage/"
    [ -f "$GCP_DIR/controller/.gcloudignore" ] && cp "$GCP_DIR/controller/.gcloudignore" "$stage/"
    for m in __init__ controller timetable tz catalog; do
        cp "$REPO_ROOT/sim/tools/c2o_registry/$m.py" "$stage/c2o_registry/"
    done
    local envs="C2O_PROJECT=$PROJECT,C2O_ZONE=$ZONE,C2O_VM_GROUND=$VM_GROUND,C2O_VM_SIM=$VM_SIM,C2O_VM_VOICE=$VM_VOICE"
    envs="$envs,C2O_CONTROL_BUCKET=$CONTROL_BUCKET,C2O_SIM_MODE=$SIM_MODE,C2O_DOMAIN=$DOMAIN,C2O_CONTACT=$CONTACT_EMAIL"
    envs="$envs,C2O_VOICE=$CREATE_VOICE_VM"
    [ "$PUBLIC_SITE" = yes ] && envs="$envs,C2O_SITE_BUCKET=$SITE_BUCKET"
    # The wake page is on only when WAKE_USERS is set and its backend service exists (setup.sh
    # creates it): the function checks the sign-in header against that backend's audience.
    # "^;^": gcloud's way to use ";" between variables, because the user list may hold commas.
    local wake_bid=""
    if [ -n "$WAKE_USERS" ]; then
        wake_bid="$(gcloud compute backend-services describe "$BE_WAKE" --global --format='value(id)' 2>/dev/null || true)"
    fi
    if [ -n "$wake_bid" ]; then
        local pn
        pn="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')"
        envs="$envs,C2O_WAKE_AUDIENCE=/projects/$pn/global/backendServices/$wake_bid,C2O_WAKE_ORIGIN=https://$HOST_APP"
        envs="$envs,C2O_WAKE_USERS=$(printf '%s' "$WAKE_USERS" | tr ',;' '  ' | xargs)"
    fi
    envs="^;^$(printf '%s' "$envs" | tr ',' ';')"
    info "deploying the function $CTL_FN in $REGION (a minute or two)"
    gcloud functions deploy "$CTL_FN" --gen2 --region="$REGION" --runtime=python312 \
        --source="$stage" --entry-point=tick --trigger-http --no-allow-unauthenticated \
        --run-service-account="$SA_CTL_EMAIL" \
        --memory=256Mi --timeout=120s --max-instances=1 --set-env-vars="$envs" --quiet >/dev/null
    rm -rf "$stage"
}
