#!/usr/bin/env bash
# C2O VM bootstrap: the startup script of both VMs (setup.sh installs it as
# instance metadata). It runs as root on EVERY boot and is idempotent:
#
#   1. install Docker Engine + the compose plugin (first boot only)
#   2. clone C2O into /opt/c2o (first boot only; later updates: `update`)
#   3. fetch the link credentials from Secret Manager (the ground VM creates
#      them if the secret has no version yet; the sim VM waits for them)
#   4. write sim/docker/ground.env or space.env from deploy/gcp/env/*.example
#   5. docker compose up -d --build with the right profiles (ground + rf, or space)
#
# Instance metadata it reads (set by setup.sh):
#   c2o-role       ground | sim
#   c2o-repo       git URL          c2o-ref     branch or tag
#   c2o-domain     c2o.live         c2o-ground-ip  ground VM internal IP
#   c2o-secret     Secret Manager secret holding SMO_LINK_SESSION/SECRET
#   c2o-rf-mode    FRAME | RF: the ground VM's RF bridge mode (radio view)
#   c2o-ai-secret  Secret Manager secret holding the Anthropic API key for
#                  SpaceCDF's AI advisor (ground VM; optional: no version =
#                  SpaceCDF runs in manual mode)
#   c2o-voice-secret, c2o-voice-host, c2o-voice-instructors, c2o-instructors,
#   c2o-video-reviewers, c2o-draft-reviewers
#                  voice loops (ground VM; optional): the LiveKit key pair the
#                  MCS signs tokens with, the voice server's name, and the
#                  accounts with the instructor role -> sim/docker/voice.env
#
# By hand on a VM (gcloud compute ssh ... --tunnel-through-iap):
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh            # same as a boot
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh    # re-read secret, recreate containers
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh rotate     # ground only: NEW credentials
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh update     # git pull c2o-ref, rebuild, restart
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh down       # stop the containers
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh sizes      # size of each data volume (c2o data list)
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh breakpoints ensure|check
#        sim VM only: build (ensure: only the missing or stale ones) or check the course start
#        points inside the sim container (tools/make_course_breakpoints.py), into the
#        space-workspace volume; ensure then restarts the simulator. `c2o breakpoints` runs this.
#   sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh clean telemetry dumps reports [designs] [logbooks]
#        empty those recording volumes on this VM: stops the containers that
#        use them, deletes the files with the already-built image (no pulls),
#        starts them again. Never touches scenarios, breakpoints, config
#        history or link state (space-workspace). `c2o data clean` runs this.
# This script runs ON the VMs (root, Linux). Run from a laptop by mistake, it
# would fail on the first bash-4 line below; say what to do instead.
if [ -z "${C2O_APP_DIR:-}" ] && { [ "$(uname -s)" != Linux ] || [ "$(id -u)" != 0 ]; }; then   # C2O_APP_DIR: offline tests
    echo "vm-bootstrap.sh runs on the C2O VMs as root, not here." >&2
    echo "From your laptop:  deploy/gcp/c2o update    (pull + rebuild + restart both VMs)" >&2
    echo "On a VM:           sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh ${1:-boot}" >&2
    exit 2
fi
set -euo pipefail
shopt -s inherit_errexit

ACTION="${1:-boot}"
APP_DIR="${C2O_APP_DIR:-/opt/c2o}"     # override only for offline tests
SIM_DIR="$APP_DIR/sim"
MD=http://metadata.google.internal/computeMetadata/v1

say() { echo "c2o-bootstrap: $*" >&2; logger -t c2o-bootstrap -- "$*" 2>/dev/null || true; }
die() { say "ERROR: $*"; exit 1; }

md()   { curl -fsS -H 'Metadata-Flavor: Google' "$MD/$1"; }
attr() { md "instance/attributes/$1" 2>/dev/null || printf '%s' "${2:-}"; }

ROLE="$(attr c2o-role)"
REPO="$(attr c2o-repo https://github.com/FNewland/C2O.git)"
REF="$(attr c2o-ref main)"
DOMAIN="$(attr c2o-domain c2o.live)"
GROUND_IP="$(attr c2o-ground-ip)"
SECRET="$(attr c2o-secret c2o-link-session)"
AI_SECRET="$(attr c2o-ai-secret c2o-anthropic-key)"
RF_MODE="$(attr c2o-rf-mode FRAME)"
case "$RF_MODE" in FRAME|RF) ;; *) RF_MODE=FRAME ;; esac
PROJECT="$(md project/project-id)"
MY_IP="$(md instance/network-interfaces/0/ip)"

case "$ROLE" in
    ground) PROFILES=(ground rf design); ENV_NAME=ground.env ;;   # rf: radio view; design: SpaceCDF
    sim)    PROFILES=(space);     ENV_NAME=space.env ;;
    *)      die "instance metadata c2o-role must be 'ground' or 'sim' (got '$ROLE')" ;;
esac
ENV_FILE="$SIM_DIR/docker/$ENV_NAME"

# ── Docker ──────────────────────────────────────────────────────────────
install_docker() {
    if command -v docker >/dev/null && docker compose version >/dev/null 2>&1; then
        return
    fi
    say "installing Docker Engine and the compose plugin"
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -q
    apt-get install -y -q ca-certificates curl git python3
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    # shellcheck disable=SC1091
    codename="$(. /etc/os-release && echo "$VERSION_CODENAME")"
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $codename stable" \
        > /etc/apt/sources.list.d/docker.list
    apt-get update -q
    apt-get install -y -q docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    systemctl enable --now docker
}

# ── Code ────────────────────────────────────────────────────────────────
clone_repo() {
    if [ -d "$APP_DIR/.git" ]; then return; fi
    say "cloning $REPO ($REF) into $APP_DIR"
    git clone --branch "$REF" "$REPO" "$APP_DIR"
}
update_repo() {
    say "updating $APP_DIR to the latest $REF"
    git -C "$APP_DIR" fetch --prune --tags --force origin
    # The VM keeps no edits of its own, so it simply takes what the repository holds now; a
    # fast-forward pull would refuse a branch whose history was rewritten upstream.
    if git -C "$APP_DIR" show-ref --verify --quiet "refs/remotes/origin/$REF"; then
        git -C "$APP_DIR" checkout --force -B "$REF" "origin/$REF"
    else
        git -C "$APP_DIR" checkout --force "$REF"
    fi
}

# ── Secret Manager (REST with the VM's service-account token; no gcloud needed) ──
SM="https://secretmanager.googleapis.com/v1/projects/$PROJECT/secrets/$SECRET"
token() {
    md instance/service-accounts/default/token \
        | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])'
}
# secret_get: credentials on stdout; exit 3 if the secret has no version yet.
secret_get() {
    local body code
    body="$(mktemp)"
    code="$(curl -sS -o "$body" -w '%{http_code}' -H "Authorization: Bearer $(token)" \
        "$SM/versions/latest:access")" || { rm -f "$body"; return 1; }
    if [ "$code" = 200 ]; then
        python3 -c 'import base64,json,sys; sys.stdout.write(base64.b64decode(json.load(open(sys.argv[1]))["payload"]["data"]).decode())' "$body"
        rm -f "$body"; return 0
    fi
    if [ "$code" = 404 ] || { [ "$code" = 400 ] && grep -q FAILED_PRECONDITION "$body"; }; then
        rm -f "$body"; return 3        # no (enabled) version yet
    fi
    say "Secret Manager answered HTTP $code: $(head -c 300 "$body")"
    rm -f "$body"; return 1
}
secret_add() {  # secret_add < payload
    local b64 code body
    b64="$(base64 -w0)"
    body="$(mktemp)"
    code="$(curl -sS -o "$body" -w '%{http_code}' -X POST -H "Authorization: Bearer $(token)" \
        -H 'Content-Type: application/json' \
        -d "{\"payload\":{\"data\":\"$b64\"}}" "$SM:addVersion")"
    [ "$code" = 200 ] || { say "addVersion failed, HTTP $code: $(head -c 300 "$body")"; rm -f "$body"; return 1; }
    rm -f "$body"
}
new_creds() {
    python3 -c 'import secrets
print("SMO_LINK_SESSION=s-" + secrets.token_hex(8))
print("SMO_LINK_SECRET=" + secrets.token_hex(32))'
}
# get_creds: validated credential lines on stdout.
get_creds() {
    local creds rc
    for _ in $(seq 1 90); do      # the sim VM may boot before the ground VM wrote them
        rc=0; creds="$(secret_get)" || rc=$?
        if [ "$rc" = 0 ]; then break; fi
        if [ "$rc" = 3 ] && [ "$ROLE" = ground ]; then
            say "secret $SECRET has no version: creating the first link credentials"
            new_creds | secret_add
            continue
        fi
        if [ "$rc" = 3 ]; then
            say "waiting for the ground VM to create the link credentials (secret $SECRET)"
        fi
        sleep 10
    done
    [ -n "${creds:-}" ] || die "could not read the link credentials from Secret Manager ($SECRET)"
    # Keep only the two expected keys, with the expected shapes.
    printf '%s\n' "$creds" | tr -d '\r' \
        | grep -E '^SMO_LINK_SESSION=[A-Za-z0-9._-]{1,64}$|^SMO_LINK_SECRET=[0-9a-fA-F]{64,}$' \
        | sort -u
}

# ── Env file ────────────────────────────────────────────────────────────
write_env() {
    local tmpl="$APP_DIR/deploy/gcp/env/$ENV_NAME.example" creds tmp
    [ -f "$tmpl" ] || die "$tmpl missing: push deploy/gcp/ to $REPO ($REF) before booting the VMs"
    creds="$(get_creds)"
    [ "$(grep -c . <<<"$creds")" = 2 ] || die "secret $SECRET must hold SMO_LINK_SESSION=... and SMO_LINK_SECRET=<64+ hex>"
    tmp="$(mktemp "$ENV_FILE.XXXX")"
    chmod 600 "$tmp"
    {
        sed -e "s|@DOMAIN@|$DOMAIN|g" -e "s|@GROUND_IP@|$GROUND_IP|g" -e "s|@MY_IP@|$MY_IP|g" -e "s|@RF_MODE@|$RF_MODE|g" "$tmpl" \
            | grep -v -E '^SMO_LINK_(SESSION|SECRET)='
        echo
        echo "# From Secret Manager ($SECRET), written by vm-bootstrap.sh $(date -u +%FT%TZ)"
        printf '%s\n' "$creds"
        # Instructor accounts (c2o.env VOICE_INSTRUCTORS, mirrors the
        # c2o-instructors group): the welcome page and the voice loops read
        # SMO_INSTRUCTORS; empty = nobody (closed by default behind IAP).
        echo "SMO_INSTRUCTORS=$(printf '%s' "$(attr c2o-instructors)" | tr -cd 'A-Za-z0-9._%+@ -')"
        # Course-video narration reviewers (c2o.env VIDEO_REVIEWERS): the
        # review pages under /videos/<id>/review, besides the instructors.
        echo "SMO_VIDEO_REVIEWERS=$(printf '%s' "$(attr c2o-video-reviewers)" | tr -cd 'A-Za-z0-9._%+@ -')"
        # Draft-book reviewers (c2o.env DRAFT_REVIEWERS): /drafts, besides the instructors.
        echo "SMO_DRAFT_REVIEWERS=$(printf '%s' "$(attr c2o-draft-reviewers)" | tr -cd 'A-Za-z0-9._%+@ -')"
        # Console seats (WP10): the IAP audiences the MCS accepts when it
        # verifies X-Goog-IAP-JWT-Assertion (setup.sh writes the metadata).
        # Empty = every command is refused until setup.sh has been rerun.
        echo "SMO_IAP_AUDIENCES=$(printf '%s' "$(attr c2o-iap-audiences)" | tr -cd 'A-Za-z0-9/ _-')"
        # Engineering tools (tools/c2o_web, tools.<domain>): verify the IAP signed
        # header against the tools backend only (setup.sh writes the metadata).
        echo "C2O_WEB_IAP_AUDIENCES=$(printf '%s' "$(attr c2o-iap-audience-tools)" | tr -cd 'A-Za-z0-9/ _-')"
    } > "$tmp"
    if [ "$ROLE" = ground ] && [ -z "$(attr c2o-iap-audiences)" ]; then
        say "WARNING: no c2o-iap-audiences metadata: rerun deploy/gcp/setup.sh, then 'vm-bootstrap.sh refresh'."
        say "         Until then the MCS refuses every command (it cannot verify the IAP sign-in)."
    fi
    mv -f "$tmp" "$ENV_FILE"
    say "wrote $ENV_FILE (session $(sed -n 's/^SMO_LINK_SESSION=//p' "$ENV_FILE"))"
}

# SpaceCDF's AI key (ground VM only). Absent or unreadable = manual mode;
# never fatal, because SpaceCDF works without it.
write_design_env() {
    [ "$ROLE" = ground ] || return 0
    local file="$SIM_DIR/docker/design.env" body code tmp key="" ai
    # c2o ai on|off sets the instance attribute c2o-ai. on: the key is passed and SPACECDF_AI=on
    # overrides the master switch of design/configs/genai.yaml. off: no key reaches SpaceCDF at
    # all. Unset (the state before c2o ai existed): the key is passed and the file decides.
    ai="$(attr c2o-ai)"
    if [ "$ai" = off ]; then
        tmp="$(mktemp "$file.XXXX")"; chmod 600 "$tmp"
        echo "SPACECDF_AI=off" > "$tmp"
        echo "SPACECDF_INSTRUCTORS=$(printf '%s' "$(attr c2o-instructors)" | tr -cd 'A-Za-z0-9._%+@ -')" >> "$tmp"
        mv -f "$tmp" "$file"
        say "wrote $file (AI advisor off: c2o ai off)"
        return 0
    fi
    body="$(mktemp)"
    code="$(curl -sS -o "$body" -w '%{http_code}' -H "Authorization: Bearer $(token)" \
        "https://secretmanager.googleapis.com/v1/projects/$PROJECT/secrets/$AI_SECRET/versions/latest:access" \
        2>/dev/null)" || code=000
    if [ "$code" = 200 ]; then
        key="$(python3 -c 'import base64,json,sys; sys.stdout.write(base64.b64decode(json.load(open(sys.argv[1]))["payload"]["data"]).decode().strip())' "$body")"
    fi
    rm -f "$body"
    tmp="$(mktemp "$file.XXXX")"; chmod 600 "$tmp"
    if [[ "$key" =~ ^sk-ant-[A-Za-z0-9_-]{20,}$ ]]; then
        printf 'ANTHROPIC_API_KEY=%s\n' "$key" > "$tmp"
        if [ "$ai" = on ]; then
            echo "SPACECDF_AI=on" >> "$tmp"
            say "wrote $file (AI advisor on: c2o ai on)"
        else
            say "wrote $file (key present; design/configs/genai.yaml decides whether the advisor is on)"
        fi
    else
        [ "$ai" = on ] && say "c2o ai on was asked for, but there is no usable key: run c2o ai key"
        [ -n "$key" ] && say "secret $AI_SECRET does not look like an Anthropic key (sk-ant-...): AI advisor off"
        [ -z "$key" ] && say "no version in secret $AI_SECRET (HTTP $code): SpaceCDF runs without the AI advisor"
        : > "$tmp"
    fi
    # SpaceCDF seats: only these IAP-verified accounts are instructors (the
    # same list as the SMO screens). Empty = nobody, never "first come".
    echo "SPACECDF_INSTRUCTORS=$(printf '%s' "$(attr c2o-instructors)" | tr -cd 'A-Za-z0-9._%+@ -')" >> "$tmp"
    mv -f "$tmp" "$file"
}

# Voice loops (ground VM only): sim/docker/voice.env for the MCS token
# service. No secret or no voice VM = an empty file = the Voice panel says
# "unavailable"; never fatal.
write_voice_env() {
    [ "$ROLE" = ground ] || return 0
    local file="$SIM_DIR/docker/voice.env" vsecret vhost vinstr body code tmp kv=""
    vsecret="$(attr c2o-voice-secret)"; vhost="$(attr c2o-voice-host)"; vinstr="$(attr c2o-voice-instructors)"
    tmp="$(mktemp "$file.XXXX")"; chmod 600 "$tmp"
    if [ -n "$vsecret" ] && [ -n "$vhost" ]; then
        body="$(mktemp)"
        code="$(curl -sS -o "$body" -w '%{http_code}' -H "Authorization: Bearer $(token)" \
            "https://secretmanager.googleapis.com/v1/projects/$PROJECT/secrets/$vsecret/versions/latest:access" \
            2>/dev/null)" || code=000
        if [ "$code" = 200 ]; then
            kv="$(python3 - "$body" <<'PY'
import base64, json, re, sys
raw = base64.b64decode(json.load(open(sys.argv[1]))["payload"]["data"]).decode()
kv = dict(l.split("=", 1) for l in raw.replace("\r", "").splitlines() if "=" in l)
k, s = kv.get("LIVEKIT_API_KEY", ""), kv.get("LIVEKIT_API_SECRET", "")
if re.fullmatch(r"[A-Za-z0-9_-]{3,64}", k) and re.fullmatch(r"[A-Za-z0-9_-]{32,128}", s):
    print("LIVEKIT_API_KEY=" + k)
    print("LIVEKIT_API_SECRET=" + s)
PY
)" || kv=""
        fi
        rm -f "$body"
    fi
    if [ -n "$kv" ] && [[ "$vhost" =~ ^[a-z0-9.-]+$ ]]; then
        {
            echo "# Voice loops, written by vm-bootstrap.sh $(date -u +%FT%TZ) from $vsecret"
            echo "LIVEKIT_URL=wss://$vhost"
            printf '%s\n' "$kv"
            echo "SMO_VOICE_REQUIRE_IAP=1"
            echo "SMO_VOICE_INSTRUCTORS=$(printf '%s' "$vinstr" | tr -cd 'A-Za-z0-9._%+@ -')"
        } > "$tmp"
        say "wrote $file (voice loops via wss://$vhost)"
    else
        [ -n "$vsecret" ] && say "voice loops off: no readable LiveKit key pair in ${vsecret} (HTTP ${code:-none})"
        : > "$tmp"
    fi
    mv -f "$tmp" "$file"
}

# Class registry (ground VM only): sim/docker/registry.env for the welcome page, which alone
# reads it (compose: portal env_file). The batch-signing key from Secret Manager, the welcome
# page's IAP audience, the controller's bucket and the account cap. Missing pieces only turn
# features off (unsigned batches are refused by c2o users import; without the audience the
# admin pages refuse changes); never fatal.
write_registry_env() {
    [ "$ROLE" = ground ] || return 0
    local file="$SIM_DIR/docker/registry.env" body code tmp key=""
    body="$(mktemp)"
    code="$(curl -sS -o "$body" -w '%{http_code}' -H "Authorization: Bearer $(token)" \
        "https://secretmanager.googleapis.com/v1/projects/$PROJECT/secrets/$(attr c2o-batch-secret c2o-registry-batch-key)/versions/latest:access" \
        2>/dev/null)" || code=000
    if [ "$code" = 200 ]; then
        key="$(python3 -c 'import base64,json,sys; sys.stdout.write(base64.b64decode(json.load(open(sys.argv[1]))["payload"]["data"]).decode().strip())' "$body")"
    fi
    rm -f "$body"
    tmp="$(mktemp "$file.XXXX")"; chmod 600 "$tmp"
    {
        echo "# Class registry, written by vm-bootstrap.sh $(date -u +%FT%TZ)"
        if [[ "$key" =~ ^[A-Za-z0-9_-]{32,}$ ]]; then echo "SMO_REGISTRY_BATCH_KEY=$key"; else
            say "no batch-signing key readable (HTTP $code): batches are made unsigned (rerun setup.sh)"; fi
        # the welcome page's own audience, then SpaceCDF's (it reads the registry with the
        # caller's forwarded IAP token, minted for design.<domain>)
        echo "SMO_REGISTRY_IAP_AUDIENCES=$(printf '%s %s' "$(attr c2o-iap-audience-portal)" "$(attr c2o-iap-audience-design)" | tr -cd 'A-Za-z0-9/ _-' | sed 's/ *$//')"
        echo "SMO_REGISTRY_CONTROL_BUCKET=$(printf '%s' "$(attr c2o-control-bucket)" | tr -cd 'a-z0-9._-')"
        echo "SMO_REGISTRY_USER_CAP=$(printf '%s' "$(attr c2o-user-cap 50)" | tr -cd '0-9')"
    } > "$tmp"
    mv -f "$tmp" "$file"
    [ -n "$(attr c2o-iap-audience-portal)" ] || say "WARNING: no c2o-iap-audience-portal metadata: the admin pages refuse changes until setup.sh has run"
}

# registry FILE KIND: put a file made by `c2o class sync` / `c2o users import` (KIND accounts)
# into the registry folder of the ground workspace volume, by an atomic rename.
# registry-export NAME: print timetable.json or control.json (c2o schedule sync).
registry_dir() {
    local mp
    mp="$(docker volume inspect -f '{{.Mountpoint}}' "${VOL_PREFIX}ground-workspace" 2>/dev/null)" \
        || die "registry: the ground-workspace volume does not exist yet (start the ground services once)"
    mkdir -p "$mp/registry"; chown 10001:10001 "$mp/registry"; chmod 700 "$mp/registry"
    printf '%s' "$mp/registry"
}
registry_put() {
    local src="${1:-}" kind="${2:-}" dir
    [ "$ROLE" = ground ] || die "registry: run this on the ground VM"
    [ "$kind" = accounts ] || die "registry: only an accounts snapshot can be dropped in"
    [ -s "$src" ] || die "registry: no file at '$src'"
    python3 - "$src" <<'PY' || die "registry: the file is not an accounts snapshot"
import json, sys
d = json.load(open(sys.argv[1]))
assert d.get("c2o_registry") == 1 and d.get("kind") == "accounts" and isinstance(d.get("accounts"), dict)
PY
    dir="$(registry_dir)"
    install -m 600 -o 10001 -g 10001 "$src" "$dir/.accounts.json.new"
    mv -f "$dir/.accounts.json.new" "$dir/accounts.json"
    rm -f "$src"
    say "registry: accounts snapshot in place"
}
registry_export() {
    local name="${1:-}" dir
    case "$name" in timetable|control) ;; *) die "registry-export: timetable or control" ;; esac
    dir="$(registry_dir)"
    if [ -f "$dir/$name.json" ]; then cat "$dir/$name.json"; else echo '{}'; fi
}

# ── Compose ─────────────────────────────────────────────────────────────
compose() {
    # --env-file: the compose file interpolates SMO_PUBLISH_ADDR (and the
    # image tag) from it; env_file inside compose.yaml only reaches the
    # containers, not the `ports:` lines.
    local pargs=() p
    for p in "${PROFILES[@]}"; do pargs+=(--profile "$p"); done
    (cd "$SIM_DIR" && SMO_CONFIG_HASH="$(sh docker/config-hash.sh)" \
        docker compose --env-file "docker/$ENV_NAME" -f docker/compose.yaml "${pargs[@]}" "$@")
}
# Disk housekeeping. Every update builds images under a new tag (the config
# hash), and Docker keeps the old images and the build cache, so without this a
# 30 GB boot disk fills after a handful of updates ("no space left on device").
# Before a build: drop the build cache if less than 8 GB is free. After a good
# start: remove every image no container uses (the running ones are kept) and
# trim the build cache to 3 GB. Data volumes are never touched.
free_gb() { df -BG --output=avail / | tail -1 | tr -dc '0-9'; }
tidy_docker() {
    case "$1" in
        before)
            if [ "$(free_gb)" -lt 8 ]; then
                say "only $(free_gb) GB free: clearing the Docker build cache before building"
                docker builder prune -af >/dev/null 2>&1 || true
            fi ;;
        after)
            docker image prune -af >/dev/null 2>&1 || true
            docker builder prune -af --keep-storage 3gb >/dev/null 2>&1 || true
            say "disk: $(free_gb) GB free after removing unused images" ;;
    esac
}
up() {
    say "docker compose --profile ${PROFILES[*]} up (first build: several minutes)"
    tidy_docker before
    compose up -d --build --remove-orphans
    compose ps
    tidy_docker after
}

# ── Course breakpoints (c2o breakpoints build|check) ────────────────────
breakpoints() {
    local mode="${1:-}"
    [ "$ROLE" = sim ] || die "breakpoints: run on the simulator VM (role sim)"
    case "$mode" in ensure|check) ;; *) die "breakpoints: ensure or check" ;; esac
    say "course breakpoints: --$mode in the sim container (workspace volume space-workspace)"
    # The builder flies the LEOP and commissioning cards with the acceptance fly-through, which lives
    # in tests/ and is left out of the image. Mount that one folder from the checkout, read-only.
    local fly="$SIM_DIR/tests/test_acceptance"
    [ -f "$fly/test_leop_commissioning_flythrough.py" ] || die "breakpoints: $fly/test_leop_commissioning_flythrough.py is missing (c2o update sim)"
    compose run --rm --no-deps -T -v "$fly:/opt/smo/tests/test_acceptance:ro" sim \
        python tools/make_course_breakpoints.py "--$mode" </dev/null
    if [ "$mode" = ensure ]; then
        say "restarting the simulator so that it lists the breakpoints"
        compose restart sim
    fi
}

# ── Recordings (c2o data list / clean) ──────────────────────────────────
# Compose names its volumes <project>_<volume>; the project is "smo".
VOL_PREFIX=smo_

# recording_spec WHAT: "volume|services that mount it|paths inside it" for
# this VM's role, or nothing if this VM holds no such recording. Paths are
# relative to the volume root; "." = every file in the volume.
recording_spec() {
    case "$ROLE:$1" in
        ground:telemetry) echo "ground-archive|mcs|." ;;
        ground:dumps)     echo "ground-dumps|gsg mcs dtm-viewer|." ;;
        ground:reports)   echo "ground-workspace|gsg mcs planner rfsim dtm-viewer|reports pass_rollups*" ;;
        ground:designs)   echo "spacecdf-data|spacecdf|." ;;
        # Participant logbooks (LOGBOOK_SPEC.md): every ground screen and
        # SpaceCDF write workspace/logbook; on the sim VM only the instructor.
        ground:logbooks)  echo "ground-workspace|gsg mcs planner rfsim dtm-viewer orbit-tools doc-viewer portal spacecdf|logbook" ;;
        sim:dumps)        echo "space-dumps|sim|." ;;
        sim:logbooks)     echo "space-workspace|sim|logbook" ;;
        *:telemetry|*:dumps|*:reports|*:designs|*:logbooks) ;;
        *) die "clean: unknown recording '$1' (telemetry, dumps, reports, designs, logbooks)" ;;
    esac
}

# videos TARBALL: replace workspace/videos in the ground workspace volume (the
# welcome page serves it at /videos) with the tarball made by `c2o videos push`.
# The swap is a rename, so viewers never see a half-copied folder; review notes
# (workspace/video-review) are left alone.
videos() {
    local tgz="${1:-}" mp
    [ "$ROLE" = ground ] || die "videos: run this on the ground VM"
    [ -s "$tgz" ] || die "videos: no tarball at '$tgz'"
    mp="$(docker volume inspect -f '{{.Mountpoint}}' "${VOL_PREFIX}ground-workspace" 2>/dev/null)" \
        || die "videos: the ground-workspace volume does not exist yet (start the ground services once)"
    rm -rf "$mp/videos.new" "$mp/videos.old"
    mkdir -p "$mp/videos.new"
    tar -xzf "$tgz" -C "$mp/videos.new" --no-same-owner
    [ -f "$mp/videos.new/catalog.json" ] || { rm -rf "$mp/videos.new"; die "videos: the tarball has no catalog.json"; }
    chown -R 10001:10001 "$mp/videos.new"
    chmod -R u+rwX,g+rX,o-rwx "$mp/videos.new"
    [ -d "$mp/videos" ] && mv "$mp/videos" "$mp/videos.old"
    mv "$mp/videos.new" "$mp/videos"
    rm -rf "$mp/videos.old" "$tgz"
    say "videos: $(find "$mp/videos" -maxdepth 1 -mindepth 1 -type d ! -name h5p-libraries | wc -l | tr -d ' ') published, $(du -sh "$mp/videos" | cut -f1)"
}

# drafts TARBALL: replace workspace/drafts in the ground workspace volume (the welcome page
# serves it at /drafts, to instructors and DRAFT_REVIEWERS only) with the tarball made by
# `c2o drafts push`. Same rename swap as videos; review notes (workspace/draft-review) stay.
drafts() {
    local tgz="${1:-}" mp
    [ "$ROLE" = ground ] || die "drafts: run this on the ground VM"
    [ -s "$tgz" ] || die "drafts: no tarball at '$tgz'"
    mp="$(docker volume inspect -f '{{.Mountpoint}}' "${VOL_PREFIX}ground-workspace" 2>/dev/null)" \
        || die "drafts: the ground-workspace volume does not exist yet (start the ground services once)"
    rm -rf "$mp/drafts.new" "$mp/drafts.old"
    mkdir -p "$mp/drafts.new"
    tar -xzf "$tgz" -C "$mp/drafts.new" --no-same-owner
    [ -f "$mp/drafts.new/catalog.json" ] || { rm -rf "$mp/drafts.new"; die "drafts: the tarball has no catalog.json"; }
    chown -R 10001:10001 "$mp/drafts.new"
    chmod -R u+rwX,g+rX,o-rwx "$mp/drafts.new"
    [ -d "$mp/drafts" ] && mv "$mp/drafts" "$mp/drafts.old"
    mv "$mp/drafts.new" "$mp/drafts"
    rm -rf "$mp/drafts.old" "$tgz"
    say "drafts: $(find "$mp/drafts" -maxdepth 1 -mindepth 1 -type d | wc -l | tr -d ' ') volumes, $(du -sh "$mp/drafts" | cut -f1)"
}

vol_kb() {  # vol_kb VOLUME -> size in KiB, or nothing if the volume does not exist
    local mp
    mp="$(docker volume inspect -f '{{.Mountpoint}}' "$VOL_PREFIX$1" 2>/dev/null)" || return 0
    du -sk "$mp" 2>/dev/null | awk '{print $1}' || true
}

# sizes: one line per data volume ("vol NAME KiB"), the participant logbooks
# inside a workspace volume ("sub VOLUME/logbook KiB FILES"), plus the boot
# disk ("disk USED_KiB SIZE_KiB"), for c2o data list.
sizes() {
    local v kb mp n
    echo "role $ROLE"
    for v in $(docker volume ls -q 2>/dev/null | sed -n "s/^$VOL_PREFIX//p" | sort); do
        kb="$(vol_kb "$v")"
        echo "vol $v ${kb:-0}"
        case "$v" in
            ground-workspace|space-workspace)
                mp="$(docker volume inspect -f '{{.Mountpoint}}' "$VOL_PREFIX$v" 2>/dev/null)" || continue
                [ -d "$mp/logbook" ] || continue
                kb="$(du -sk "$mp/logbook" 2>/dev/null | awk '{print $1}')"
                n="$(find "$mp/logbook" -maxdepth 1 -name '*.jsonl' 2>/dev/null | wc -l | tr -d ' ')"
                echo "sub $v/logbook ${kb:-0} ${n:-0}" ;;
        esac
    done
    df -Pk / | awk 'NR == 2 {print "disk", $3, $2}'
}

# image_for SERVICE: the image an existing container of SERVICE was created
# from (already on this VM, so nothing is pulled or built).
image_for() {
    local id
    id="$(compose ps -a -q "$1" 2>/dev/null | head -n 1)"
    [ -n "$id" ] && docker inspect -f '{{.Image}}' "$id" 2>/dev/null
}

clean() {
    [ "$#" -gt 0 ] || die "usage: vm-bootstrap.sh clean telemetry|dumps|reports|designs|logbooks ..."
    local what spec vol svcs paths img stop_all=no todo=() stop=() s line
    for what in "$@"; do
        spec="$(recording_spec "$what")"
        if [ -z "$spec" ]; then say "clean $what: nothing of that kind on the $ROLE VM"; continue; fi
        todo+=("$spec")
        svcs="${spec#*|}"; svcs="${svcs%%|*}"
        for s in $svcs; do
            case " ${stop[*]:-} " in *" $s "*) ;; *) stop+=("$s") ;; esac
            # Other services share the GSG's (ground) or the simulator's
            # (sim) network namespace: stopping either means stopping all.
            case "$s" in gsg|sim) stop_all=yes ;; esac
        done
    done
    [ "${#todo[@]}" -gt 0 ] || { say "clean: nothing to do on this VM"; return 0; }

    if [ "$stop_all" = yes ]; then
        say "stopping all containers (they share the ${ROLE} network namespace)"
        compose stop
    else
        say "stopping ${stop[*]}"
        compose stop "${stop[@]}"
    fi
    for line in "${todo[@]}"; do
        vol="${line%%|*}"; svcs="${line#*|}"; paths="${svcs#*|}"; svcs="${svcs%%|*}"
        if ! docker volume inspect "$VOL_PREFIX$vol" >/dev/null 2>&1; then
            say "volume $VOL_PREFIX$vol does not exist yet: nothing to clean"; continue
        fi
        img="$(image_for "${svcs%% *}")" || img=""
        [ -n "$img" ] || img="$(docker images -q "smo-suite" | head -n 1)"
        [ -n "$img" ] || die "no local image to run the clean-up with (no pull is attempted)"
        say "emptying $VOL_PREFIX$vol ($paths) - was $(vol_kb "$vol") KiB"
        # Root inside a throw-away container of the SAME image, no network:
        # the files belong to the image's runtime user. Directories are kept
        # (with their owners), only files go.
        docker run --rm --network none --user 0:0 --entrypoint sh \
            -e C2O_PATHS="$paths" -v "$VOL_PREFIX$vol:/v" "$img" -c '
                cd /v || exit 1
                for p in $C2O_PATHS; do
                    [ -e "$p" ] || continue
                    if [ -d "$p" ]; then find "$p" -mindepth 1 ! -type d -exec rm -f {} +
                    else rm -f "$p"; fi
                done' </dev/null
        say "now $(vol_kb "$vol") KiB"
    done
    say "starting the containers again"
    compose up -d </dev/null
}

case "$ACTION" in
    boot)
        install_docker; clone_repo; write_env; write_design_env; write_voice_env; write_registry_env; up ;;
    refresh)
        write_env; write_design_env; write_voice_env; write_registry_env; up ;;
    rotate)
        [ "$ROLE" = ground ] || die "rotate runs on the ground VM only (the sim VM then runs: refresh)"
        say "issuing NEW link credentials"
        new_creds | secret_add
        write_env; write_design_env; write_voice_env; write_registry_env; up ;;
    update)
        # Pull, then hand over to the NEW copy of this script: bash keeps
        # running the version it started with, which would apply the old
        # profiles and env templates to the new code.
        update_repo
        say "re-running the updated bootstrap (refresh)"
        exec bash "$APP_DIR/deploy/gcp/vm-bootstrap.sh" refresh ;;
    down)
        compose down ;;
    sizes)
        sizes; exit 0 ;;
    clean)
        shift; clean "$@" ;;
    videos)
        shift; videos "$@" ;;
    drafts)
        shift; drafts "$@" ;;
    registry)
        shift; registry_put "$@" ;;
    registry-export)
        shift; registry_export "$@"; exit 0 ;;
    breakpoints)
        shift; breakpoints "$@" ;;
    *)
        die "usage: vm-bootstrap.sh [boot|refresh|rotate|update|down|sizes|clean WHAT...|videos TARBALL|drafts TARBALL|registry FILE accounts|registry-export timetable|control|breakpoints ensure|check]" ;;
esac
say "done ($ACTION, role $ROLE, $MY_IP)"
