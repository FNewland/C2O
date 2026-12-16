# C2O on Google Cloud: runbook

This runbook puts the SMO ground segment (MCS, planner and the instructor console through the space-link
gateway) on the web at `c2o.live`. It sits behind Google sign-in with mandatory 2-step verification. The
simulator runs either on **your laptop** or on a **cloud simulator VM**.

`https://c2o.live` itself is the **public site** (since 2026-12-06, [Public site](#public-site)): static
pages in a Cloud Storage bucket, open without sign-in: what C2O is, the tool guide, the EOSAT-1 worked
example read only, the documentation cleared for students and the released books, with the contact line
for everything else. The signed-in **welcome page** is `https://app.c2o.live`: every screen (mission
control, planner, SpaceCDF, the tool pages, and the instructor screens marked "instructors only") with
its address and a live status (available / not running / waiting for a simulator), plus a mission strip
(simulator link, spacecraft mode from telemetry, next pass) and the signed-in account. Every screen
keeps its own address (`ops.c2o.live` and so on); the welcome page only links to them. It is
`sim/tools/portal.py` on port 8090 of the ground VM.

Written 2026-10-30. **Nothing here has been run against a real Google Cloud project yet.** See
[What was checked offline](#what-was-checked-offline-and-what-was-not); every **[verify]** marks a point
only a real run can settle.

```
                  ┌──────────── Google global external Application Load Balancer (IP: c2o-lb-ip) ───────────┐
browser ─HTTPS──► │ managed cert · TLS 1.2+ · Cloud Armor rate limits · http→https redirect                 │
                  │  c2o.live (public site) ─ IAP OFF, static files     ─► bucket <PROJECT>-site (Toronto)│
                  │  app.c2o.live (welcome) ─ IAP (students+instructors) ─► ground VM :8090 portal        │
                  │  ops.c2o.live           ─ IAP (students+instructors) ─► ground VM :9090 MCS           │
                  │  plan.c2o.live          ─ IAP (students+instructors) ─► ground VM :9091 planner       │
                  │  sim.c2o.live           ─ IAP (instructors only)     ─► ground VM :8080 GSG proxy     │
laptop agent ─WSS►│  link.c2o.live/link     ─ IAP OFF (HMAC secret)      ─► ground VM :9100 GSG /link     │
                  │  tm. orbit. radio. docs ─ IAP (students+instructors) ─► ground VM :8092-8095 tools    │
                  │  tools.c2o.live         ─ IAP (students+instructors) ─► ground VM :8100 eng. tools    │
                  │  scenarios. adcs.       ─ IAP (instructors only)     ─► sim VM :8096-8097 tools       │
                  └──────────────────────────────────────────────────────────────────────────────────────────┘
VPC c2o-vpc 10.20.0.0/24 (Toronto) · no external IPs on VMs · outbound via Cloud NAT · admin SSH via IAP
  c2o-ground-vm 10.20.0.10  docker compose --profile ground --profile rf  (GSG, MCS, planner, RF bridge, tools)
  c2o-sim-vm    10.20.0.11  docker compose --profile space    → ws://10.20.0.10:9100/link (private, never via the LB)
                            (+ scenario generator and ADCS failure viewer)
```

**Who can reach what.** IAP admits only `@c2o.live` accounts, because the Google-managed OAuth client
serves internal users only. Students and instructors reach the welcome page (`app.c2o.live`), ops, plan,
design and the tool pages (tm, orbit, radio, docs, tools); only instructors reach sim, scenarios and adcs. The
welcome page shows a student only that instructor screens exist, with the contact line; a student who
opens one anyway is refused by IAP, which sends them to the public site's accounts page
(`c2o.live/access/`, with the contact line). The
`/link` path is the one way in without IAP: the agent proves the link session secret (HMAC upgrade header,
then a mutual challenge, then a MAC on every frame). The VPC firewall lets in only Google's load-balancer
ranges (and the sim VM on port 9100), plus IAP on port 22. One private rule lets the ground VM reach
the sim VM's tool ports 8096-8097, so the welcome page can say whether they are up.

**Without sign-in, read-only.** Besides `/link` and the public site at `c2o.live` (static files only,
[Public site](#public-site)), three things are open to anyone: the VR streams
(`ops.c2o.live/vr`, `/vr/power`, `/vr2`, `/vr2/power`), the VR request socket (`/vr/requests`,
proposals the Flight Director must accept), and the **wall display** at `wall.c2o.live`: the
planner's `/wide` wall screen for room screens and VR headsets. `wall.c2o.live` is served by
`sim/tools/wall.py`, which is itself the allowlist: GET only; the page, its own scripts, styles,
fonts and translations; the nine planner feeds it polls; the MCS state cut down to its `derived`
block and the radio's last five pass summaries. Queries are rebuilt (no visitor text reaches the
planner), answers are cached a few seconds and shared, and every planner route that changes
anything answers 404. Cloud Armor's per-address limits apply as everywhere.

Any address the load balancer does not know (a typo, or a name whose rule is missing) is
redirected to the public site, never to a screen. **After every `setup.sh` and every
`c2o update`, run `c2o check`**: it visits every address with no sign-in, the way a stranger
would, and fails if any screen answers without the sign-in, if `wall.c2o.live` shows anything
but the wall page, if the public site lacks its headers or shows anything signed-in, or if a write
gets through. Check by hand in a private window too: a browser
already signed in to c2o.live is let through without a prompt, so your own browser cannot tell
you what is public.

**Files in this folder**

| File | What it is |
|---|---|
| `c2o` | **The everyday command**: status and costs, up/down, automatic schedule, recordings, users (§11) |
| `c2o.env.example` | Settings; copy to `c2o.env` (git-ignored) and set `PROJECT` |
| `setup.sh` | Creates or repairs everything. Idempotent, so rerun it after any failure |
| `vm-bootstrap.sh` | The VMs' startup script: Docker, clone, credentials, `docker compose up` |
| `voice-bootstrap.sh` | The voice loops VM's startup script: Docker, LiveKit + Caddy config, `docker compose up` ([Voice loops](#voice-loops)) |
| `start.sh` / `stop.sh` | Class day on and off (what `c2o up` / `c2o down` run) |
| `rotate-link-secret.sh` | New link session secret, rolled out to both VMs |
| `teardown.sh` | Deletes everything `setup.sh` made |
| `env/*.example` | The cloud `ground.env` / `space.env` templates that `vm-bootstrap.sh` fills in |
| `controller/` | The timetable controller's Cloud Run function ([Timetable controller](#timetable-controller)) |
| `registry_cli.py` | The Python side of `c2o users import` (batches, slips), `c2o class sync` and `c2o schedule` |

Run every script from the repository root in **Google Cloud Shell** (gcloud is already signed in there),
for example `bash deploy/gcp/start.sh`, or on your Mac with gcloud installed and signed in as
`admin@c2o.live`. Do not confuse `deploy/gcp/start.sh` (the cloud) with `sim/start.sh` (the simulator
suite on your laptop). Once set up, day-to-day work goes through one command, **`c2o`** (§11). Install
it once, then open a new terminal:

```bash
echo "alias c2o='bash ~/C2O/deploy/gcp/c2o'" >> ~/.zshrc     # Mac (zsh)
echo "alias c2o='bash ~/C2O/deploy/gcp/c2o'" >> ~/.bashrc    # Cloud Shell, or a bash user
c2o help
```

(Adjust `~/C2O` if your checkout is elsewhere. `c2o` runs with the macOS bash 3.2 and with Linux bash.)

**Before you begin:** commit and push `deploy/gcp/` (and the `sim/docker` fixes) to
`github.com/FNewland/C2O` on `main`. The VMs clone the repository on first boot and read their env
templates from it.

---

## 1. Sign up for Cloud Identity Free on c2o.live (30-45 min, plus DNS wait)

Cloud Identity Free gives you `@c2o.live` Google accounts without Gmail or Drive, and it creates the
`c2o.live` Google Cloud **organisation** that the project must live in.

1. In a private browser window, open **<https://workspace.google.com/gcpidentity/signup?sku=identitybasic>**.
2. Follow the guided steps. Business name: e.g. *C2O Open Teaching Platform*. Number of employees: *2-9*.
   Region: *Canada*. Current email: `franz.newland@gmail.com`, which becomes the recovery address.
3. "Does your business have a domain?" Answer **Yes**, enter `c2o.live`, and confirm.
4. Create the first admin account. Use **`admin@c2o.live`**: Google requires the admin username to differ
   from the recovery email, and keeping administration separate from teaching is good practice. You can
   create `franz@c2o.live` for teaching in step 3.
5. Accept the terms. The Admin console (admin.google.com) opens and asks you to **verify the domain**.
   It shows a TXT record like `google-site-verification=AbC…`. Copy the whole value.
6. In another tab, add the TXT record at Squarespace **[verify the exact labels]**:
   1. Go to <https://account.squarespace.com/domains>, click **c2o.live**, then **DNS** in the side panel
      (sometimes labelled *DNS Settings*).
   2. Under **Custom records**, click **Add record**. Set **Type** `TXT`, **Name/Host** `@`, **Data** the
      full `google-site-verification=…` string, and leave TTL at the default. **Save.**
   3. Squarespace may ask for your password or 2FA first.
7. Back in the Admin console, click **Verify** (or *Protect* / *Verify domain*). Squarespace DNS usually
   updates within minutes, but allow up to a few hours. Leave the TXT record in place permanently.
8. When it shows as verified, the organisation `c2o.live` is created automatically within a few minutes.
   Check it at <https://console.cloud.google.com> (signed in as `admin@c2o.live`): the project picker
   should list **c2o.live** as an organisation.

> **User limit.** Cloud Identity Free gives you room for **50 free users** by default. For larger classes,
> the super admin submits Google's *Cloud Identity user increase* form (linked from Google's "How licensing
> works for Cloud Identity" page; the Admin console path is **[verify]**). Google decides,
> so ask **weeks before term**. Suspended users still count; deleted users don't.

Safety net for the admin account: give `admin@c2o.live` a security key or passkey, save its backup codes
(myaccount.google.com → Security → 2-Step Verification → Backup codes), and consider a second super admin
so one lost phone can't lock you out.

## 2. Enforce 2-step verification (10 min)

**Recommendation (owner's requirement "2FA as a minimum"):** 2-step verification (2SV) enforced for
**every** `@c2o.live` account, students included. A C2O account opens mission control, the design
tool and the class's work; a password alone is too little for accounts handed out to a whole class.
New accounts get a **two-week enrolment period**, so the first class (Monday 11 January) sets it up
together. Students use an **authenticator app or a passkey**; text messages are not allowed. Everyone
prints or saves their **backup codes**. communiversity.studio keeps its own sign-in and 2FA; this
section is about c2o.live only.

Admin console → **Security → Authentication → 2-step verification** (direct link:
admin.google.com/ac/security/2sv). Select the **top organisational unit** (`c2o.live`) on the left.

| Setting | Value | Why |
|---|---|---|
| Allow users to turn on 2-Step Verification | **On** | Required before enforcement |
| Enforcement | **On** | Starts immediately. "From date" starts within 24-48 h of the date |
| New user enrollment period | **2 weeks** | A new account can sign in with only its password for this long, then must enrol. Create the class's accounts in the week before the first class (4 to 8 January), so the period runs past 11 January. Allowed values run from 1 day to 6 months **[verify the list]** |
| Frequency | **Allow user to trust the device** ✔ | Students get fewer prompts on their own laptops. Untick it for a stricter regime |
| Methods | **Any except verification codes via text, phone call** | Authenticator apps (Google Authenticator, Microsoft Authenticator, 1Password, Bitwarden…), passkeys, security keys and Google prompts; no SMS. *Only security key* is too strict for students |

Click **Save**. **[verify]** that *Methods* is offered in Cloud Identity Free. If it is missing, *Any*
is the fallback; it permits SMS. Passkeys: Security → Authentication → **Passwordless** (allow users
to skip passwords with a passkey) can stay at its default; a passkey also counts as a second step
**[verify the label]**.

Turn 2SV on for `admin@c2o.live` itself **before** enforcement reaches it.

**Is it on today?** Two ways:

* Admin console → Security → Authentication → 2-step verification, top unit selected: *Enforcement*
  shows **On** (or *From* a date), and each sub-unit shows "Inherited" or "Overridden". Directory →
  Users, add the column *2-step verification enrollment* to see who has enrolled and who is enforced.
* `c2o users policy` (after `c2o users login`, which now also asks for the read-only policy scope)
  lists the 2SV settings Google reports per organisational unit and says whether enforcement is on
  **[verify: Cloud Identity Policy API]**. The admin page's Accounts section shows each student's
  enrolment after `c2o class sync`.

**A student without a smartphone.** In this order: a **passkey** on their own laptop (Windows Hello,
Touch ID, or the browser's passkey store); a **password manager on the laptop** that makes the 6-digit
codes (Bitwarden, KeePassXC, 1Password); a **security key** lent by the department (FIDO2, about CAD
35); last resort, a temporary exception (below). In each case they print the backup codes too.

**A student locked out** (lost phone, new laptop, no backup codes): Admin console → Directory →
Users → the student → **Security → 2-step verification → Get backup verification codes**; give
one code in person or by a call, never by e-mail. A forgotten password: `c2o users reset name`.

**Temporary exception** (a student waiting for a security key): Directory → Organizational units →
create `2SV exception` under the top unit; move the student into it; in the 2SV page select that unit
and set Enforcement **Off** (overridden). Move them back once enrolled; the page lists the unit so it
is not forgotten.

**Alternative, if you choose it: enforced for instructors, optional for students.** One setting,
made possible by putting students in their own unit:

1. Directory → Organizational units → **create `Students`** under `c2o.live`. Set
   `STUDENTS_OU=/Students` in `c2o.env`, so `c2o users import` puts new student accounts there
   (move existing ones: Directory → Users → select → *Change organizational unit*).
2. Security → Authentication → 2-step verification: keep the top unit **enforced** (instructors and
   admins stay there); select **Students**, set *Enforcement* **Off** (overridden), keep *Allow users
   to turn on 2-Step Verification* **On**. Students may still enrol; nobody forces them.

Going back is the same setting: Students → *Inherit*. The OU is useful even with the recommended
policy (exceptions, later scoping), so creating it costs nothing.

## 3. Groups and the first users (15 min, then 1 min per user)

**Groups.** Admin console → **Directory → Groups → Create group**:

| Name | Email | Members |
|---|---|---|
| C2O Instructors | `c2o-instructors@c2o.live` | You, TAs |
| C2O Students | `c2o-students@c2o.live` | The class |

For each group, under *Access settings*, keep "Who can join the group" set to **Only invited users**.
External members should stay **Off**.

**For a class, use the admin page and a batch** ([Class registry and accounts](#class-registry-and-accounts)).
The commands below remain for single accounts and for instructors.

**Users, with `c2o`** (after step 5; the groups above must exist). Sign in once per computer for
user management. A browser opens: choose **admin@c2o.live** and allow the access it asks for.

```bash
c2o users login                                    # once per computer
c2o users add test.student --name "Test Student"   # a bare name means @c2o.live; role student
c2o users add franz --name "Franz Newland" --role instructor
c2o users list                                     # role, 2SV enrolled, suspended, last sign-in
```

`add` creates the account with a random temporary password, **printed once**, that must be changed at
the first sign-in, and puts it in `c2o-students` or `c2o-instructors`. Send the address and password
to the person's university email. For a whole class, put one line per person in a CSV file,
`email,first,last,role` (the header line is optional; role `student` if left empty; a bare name works
for the email):

```
email,first,last,role
jdoe,Jane,Doe,student
asmith,Alex,Smith,
ta.lee,Kim,Lee,instructor
```

```bash
c2o users import class.csv                         # dry run: shows what would happen
c2o users import class.csv --apply --out pw.csv    # does it; pw.csv (mode 600) = email,password
```

Delete `pw.csv` once the passwords are sent. Rerunning an import creates only the missing accounts.
The other user commands are in §11. `c2o users login` runs `gcloud auth application-default login`
with the Admin SDK scopes (`admin.directory.user`, `admin.directory.group.member`, plus
`cloud-platform`) and sets the project as its quota project; `setup.sh` enables the Admin SDK API.
Google blocks gcloud's own sign-in client for these scopes (the browser shows "This app is
blocked"), so the sign-in uses a Desktop OAuth client of this project. Once:

1. Google Cloud console, project `c2o-live-prod`: **APIs & Services → OAuth consent screen**. If none
   exists, create it with user type **Internal** (only c2o.live accounts can use it), any app name,
   and your address as support contact.
2. **APIs & Services → Credentials → Create credentials → OAuth client ID**, application type
   **Desktop app**, name "c2o admin CLI". Download the JSON.
3. `mkdir -p ~/.config/c2o && mv ~/Downloads/client_secret_*.json ~/.config/c2o/oauth_client.json && chmod 600 ~/.config/c2o/oauth_client.json`
4. `c2o users login` and choose admin@c2o.live.

`C2O_OAUTH_CLIENT` points at another file if you keep it elsewhere. The CLI ignores a
`GOOGLE_APPLICATION_CREDENTIALS` variable left in the terminal by another project.

**Or by hand in the Admin console:** **Directory → Users → Add new user** (first name, last name,
`name@c2o.live`, generated password, "ask for a password change at next sign-in"), then open the
group, **Add members**, and paste the addresses. For a class: **Users → Bulk update users**.

Create at least one **test student** (e.g. `test.student@c2o.live`) and add yourself (`franz@c2o.live`,
or `admin@c2o.live`) to `c2o-instructors`. Group changes reach IAP within minutes.

## 4. Project inside the organisation, plus billing (10 min)

Your billing account belongs to `franz.newland@gmail.com`. Give the new admin permission to use it:

1. Signed in as **franz.newland@gmail.com**, open <https://console.cloud.google.com/billing>, pick the
   billing account, then choose **Account management → Add principal**. Enter `admin@c2o.live` with role
   **Billing Account User**, then **Save**.
2. Sign in as **admin@c2o.live** (use a separate browser profile to stay sane), open
   <https://console.cloud.google.com>, and click **Activate Cloud Shell** (the `>_` icon, top right).
3. In Cloud Shell:

```bash
gcloud organizations list                      # note the ID of c2o.live
ORG_ID=123456789012                            # ← yours
PROJECT=c2o-live-prod                          # your choice; global and permanent
gcloud projects create "$PROJECT" --organization="$ORG_ID" --name="C2O Platform"
gcloud billing accounts list                   # note the ACCOUNT_ID (XXXXXX-XXXXXX-XXXXXX)
gcloud billing projects link "$PROJECT" --billing-account=XXXXXX-XXXXXX-XXXXXX
gcloud config set project "$PROJECT"
```

The project **must** be under the organisation (`--organization`). The Google-managed IAP client works
only for an organisation's own users, and that is what keeps out everyone without a `@c2o.live` account.

New organisations come with "secure by default" policies. One of them, *domain-restricted sharing*,
refuses IAM grants to accounts outside `c2o.live`, so you cannot add `franz.newland@gmail.com` to the
project. That is intended. Work as `admin@c2o.live` (or `franz@c2o.live` after granting it *Owner*).

**Set a budget alert now:** Billing → **Budgets & alerts → Create budget**. Scope: project
`c2o-live-prod`; amount e.g. **CAD 120/month**; alerts at 50 %, 90 % and 100 %.

## 5. Run the setup script (15 min)

In Cloud Shell (as `admin@c2o.live`):

```bash
git clone https://github.com/FNewland/C2O.git && cd C2O
cp deploy/gcp/c2o.env.example deploy/gcp/c2o.env
nano deploy/gcp/c2o.env          # set PROJECT; the rest is already c2o.live / Toronto
bash deploy/gcp/setup.sh
```

It enables the APIs (including the Admin SDK for `c2o users`) and creates the following:

- the VPC, subnet, Cloud NAT and three firewall rules;
- two service accounts and the Secret Manager secret `c2o-link-session`;
- two VMs: Debian 12, e2-standard-2, 30 GB, no external IP, Shielded VM;
- the instance group with named ports `mcs:9090 planner:9091 instructor:8080 link:9100`;
- four health checks and four backend services (timeout 3600 s);
- Cloud Armor, IAP and its group bindings;
- permission for the Compute Engine service agent to start and stop the VMs (role *Compute Instance
  Admin (v1)*), which the automatic schedule (`c2o schedule`) needs;
- the URL map with host rules, the managed certificate, the TLS policy, the http→https redirect, the
  global IP and the two forwarding rules.

At the end it prints the **load balancer IP** and the exact DNS records for step 6.

The scripts read the project from `c2o.env`, but the plain `gcloud` commands in steps 6 to 14 use your
shell's default project. If you have other projects, or open a new terminal, set it first:
`gcloud config set account admin@c2o.live && gcloud config set project c2o-live-prod`. An error that
names a different project in its URL means this step was skipped. To flip between several projects,
use `switch.sh` (run it with `help` for usage): `bash deploy/gcp/switch.sh add c2o admin@c2o.live
c2o-live-prod` once, then `bash deploy/gcp/switch.sh c2o`.

If anything fails, read the message, fix the cause and **rerun `setup.sh`**. It checks every resource
first and creates only what is missing.

### 5b. SpaceCDF's AI advisor key (optional, 2 min)

SpaceCDF (https://design.c2o.live) works without it, in manual mode. The advisor is off unless you
turn it on:

```bash
c2o ai key        # once: paste an Anthropic API key (not shown; stored in the secret c2o-anthropic-key)
c2o ai on         # on for every signed-in user; restarts SpaceCDF (about a minute)
c2o ai off        # off again; the key stays stored but SpaceCDF no longer receives it
c2o ai status     # the switch, the key, and the result
```

With the platform off, `on` and `off` take effect at the next start. The switch is the ground VM's
attribute `c2o-ai`; it overrides the master switch in `design/configs/genai.yaml` (which ships as
`enabled: false`), so no code change or push is needed.

While it is on, every signed-in user spends from that key. `design/configs/genai.yaml` sets the limits:
100 000 tokens per session, 30 requests a minute, 4 096 tokens per answer; set a spend limit on the key
in the Anthropic console as well. Requests go to Anthropic's API, outside Canada, and carry the text the
student asks about plus up to 200 elements of the design tree.

## 6. DNS A records at Squarespace (10 min)

The IP is the one `setup.sh` printed. To show it again:

```bash
gcloud compute addresses describe c2o-lb-ip --global --format='value(address)'
```

At <https://account.squarespace.com/domains> → **c2o.live → DNS**, first **delete** any existing records
on these names that point elsewhere. Look for the A, AAAA and CNAME records on `@`, `app`, `ops`, `plan`,
`sim` and `link`. A domain moved from Google Domains or set up by Squarespace may carry preset records
(*Squarespace Defaults*, parked-page A records, a `www` CNAME). `www` itself may stay. Also turn off any
domain forwarding on the bare domain. Then **Add record** for each name below (fifteen in all; `app` is
the welcome page, the last nine are the tool pages, the wall display, SpaceCDF and the engineering
tools; add `www` too only with `SITE_WWW=yes`, after deleting the Squarespace `www` CNAME):

| Name (host) | Type | Data | TTL |
|---|---|---|---|
| `@` | A | *LB IP* | 1 hour (3600) or less |
| `app` | A | *LB IP* | same |
| `ops` | A | *LB IP* | same |
| `plan` | A | *LB IP* | same |
| `sim` | A | *LB IP* | same |
| `link` | A | *LB IP* | same |
| `tm`, `orbit`, `radio`, `docs`, `wall`, `design`, `tools` | A | *LB IP* | same (one record each) |
| `scenarios`, `adcs` | A | *LB IP* | same (one record each) |

Keep the TTL the same on all of them; Squarespace asks for that on its Google-hosted DNS. Do **not** add
AAAA records: the load balancer has an IPv4 address only, and a stray AAAA blocks the certificate. If
you set `INCLUDE_APEX=no`, skip `@`; there is then no welcome page (its back end exists but nothing
routes to it) and every screen is reached by its own address.

The voice loops need **two more** A records, `voice` and `voice-turn`, pointing at the voice VM's own
address rather than the LB IP: see [Voice loops](#voice-loops). `setup.sh` prints them.

Check from Cloud Shell; every name must print the LB IP:

```bash
for h in c2o.live app ops plan sim link tm orbit radio docs design tools scenarios adcs; do
  case $h in *.*) n=$h ;; *) n=$h.c2o.live ;; esac; echo "$n $(dig +short "$n" A)"; done
```

## 7. Wait for the managed certificates (15-60 min, sometimes longer)

```bash
gcloud compute ssl-certificates describe c2o-cert --global --format='yaml(managed)'
gcloud compute ssl-certificates list --global --filter='name ~ ^c2o-cert-tools' --format='yaml(name,managed)'
```

`c2o-cert` covers the five main names; `c2o-cert-tools-<hash>` covers the tool pages and SpaceCDF;
`c2o-cert-app` covers `app.c2o.live` (and `c2o-cert-www` covers `www` with `SITE_WWW=yes`). They
provision independently, so the main site can be up while the others are still waiting. The hash
follows the list of tool names: if that list changes, `setup.sh` makes a new certificate, swaps it in
and deletes the old one, and the tool pages are briefly on the old one until the new one is ACTIVE.

Wait until `status: ACTIVE` and every domain shows `ACTIVE`. `PROVISIONING` with `FAILED_NOT_VISIBLE` on
a domain means Google can't yet see that name pointing at the LB IP: check step 6. Once DNS is right it
normally takes 15-60 min, and Google allows up to 24 h. Every listed name must resolve, including the
apex if it's on the certificate.

## 8. The two VMs bootstrap themselves (automatic, 10-15 min after setup)

You don't need to do anything here. On every boot `vm-bootstrap.sh` runs these steps:

1. It installs Docker Engine and the compose plugin (first boot only).
2. It clones `REPO_URL`@`REPO_REF` into `/opt/c2o` (first boot only).
3. It fetches the link credentials from Secret Manager. The ground VM **creates** them the first time;
   the sim VM waits for them.
4. It writes `sim/docker/ground.env` or `space.env` (mode 600) from `deploy/gcp/env/*.example`:
   - ground: `SMO_PUBLISH_ADDR=<its internal IP>`, `SMO_GSG_ALLOWED_ORIGINS=https://sim.c2o.live`, …
   - sim: `SMO_LINK_URL=ws://10.20.0.10:9100/link`
5. It runs `docker compose --env-file docker/<role>.env -f docker/compose.yaml --profile ground|space
   up -d --build`.

Watch progress:

```bash
gcloud compute instances get-serial-port-output c2o-ground-vm --zone=northamerica-northeast2-a | grep c2o-bootstrap
gcloud compute ssh c2o-ground-vm --zone=northamerica-northeast2-a --tunnel-through-iap   # then:
sudo journalctl -u google-startup-scripts -f                 # live log of the bootstrap
cd /opt/c2o/sim && sudo docker compose --env-file docker/ground.env -f docker/compose.yaml --profile ground ps
curl -s 10.20.0.10:8080/link-status; echo                    # "UP" once a simulator is connected
```

(The LB-facing ports, including the tool pages, listen on the VM's internal IP, not on `localhost`:
from an SSH session use `curl 10.20.0.10:8092/`.)

**By hand** (to redo a step on a VM, or if the startup script failed):

```bash
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh            # same as a boot
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh    # re-read the secret, recreate containers
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh update     # git pull REPO_REF, rebuild, restart
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh sizes      # data volume sizes (c2o data list)
sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh clean telemetry dumps reports   # c2o data clean
# if /opt/c2o is missing because the clone failed, run the startup script again:
sudo google_metadata_script_runner startup
```

**Tool pages.** Each tool has its own address, behind the same sign-in:

| Address | Tool | Who | Runs on |
|---|---|---|---|
| https://tm.c2o.live | Delayed-TM viewer | students + instructors | ground VM :8092 |
| https://orbit.c2o.live | Orbit tools | students + instructors | ground VM :8093 |
| https://radio.c2o.live | Radio view (RF bridge) | students + instructors | ground VM :8094 |
| https://docs.c2o.live | Documentation | students + instructors | ground VM :8095 |
| https://design.c2o.live | SpaceCDF design tool | students + instructors | ground VM :8000 |
| https://tools.c2o.live | Engineering tools, one page per tool ([below](#engineering-tools-toolsc2olive)) | students + instructors | ground VM :8100 |
| https://scenarios.c2o.live | Scenario generator | instructors | sim VM :8096 |
| https://adcs.c2o.live | ADCS failure viewer | instructors | sim VM :8097 |

- The **RF bridge** runs as a tap beside the MCS: it reads the same telemetry and shows the S-band
  picture, but the MCS does not depend on it. (Putting the MCS behind it would hide the UHF beacon
  telemetry of LEOP, which the bridge does not model.) Its controls change the radio for everyone.
- The **scenario generator** saves into the simulator's workspace volume, which the simulator loads at
  start. To use a new scenario, restart the simulator:
  `gcloud compute ssh c2o-sim-vm --zone=northamerica-northeast2-a --tunnel-through-iap --command='sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh'`.
- **scenarios** and **adcs** run next to the simulator, so they are down when the sim VM is stopped
  (`start.sh --sim=laptop`). On the laptop they are at http://localhost:8096 and :8097.

### Engineering tools (tools.c2o.live)

The C2O engineering tools (`tools/`, MIT: thermnet, powerbal, testlevels, …) are on the web at
**https://tools.c2o.live**, behind the same sign-in, for students and instructors. Design:
`docs/plan_2026-12/TOOLS_WEB.md`. It is `tools/c2o_web`, the compose service `tools` on port
**:8100** of the ground VM, in its own image (`tools/c2o_web/Dockerfile`, built from the repository
root; it pip-installs every `tools/*/`, so a new tool appears after `c2o update` without any change
here) and its own network namespace (a case run cannot reach the MCS).

**GenCube on the server.** The SpaceCDF image (`design/Dockerfile.web`) and the tools image
(`tools/c2o_web/Dockerfile`) each download one pinned commit of the public GenCube repository
(https://github.com/FNewland/GenCube) at build time and install it under `/opt/gencube`. With it,
SpaceCDF's stack check and its GenCube part records work, and so do the tools' part references
(`{part: …}`, `{profile: …}`). Only GenCube's public tier is installed: no private store is mounted,
so no vendor pin data is on the server, and a part whose pins are private is reported as
"not checked: pin data missing". To move to a newer GenCube, change `ARG GENCUBE_REF` to the new
full commit id in both Dockerfiles (a test checks that they agree), push, and run `c2o update ground`.
If GitHub cannot be reached during a build, the build goes on without GenCube and prints
`NOT INSTALLED: GenCube`; both tools then fall back as before. A build that installed it prints
`GenCube installed: N public part records` once per image in the output of `c2o update ground`.

| Address | What |
|---|---|
| `https://tools.c2o.live/` | Every installed tool, in the design-to-operations chain |
| `https://tools.c2o.live/<tool>` | One tool (`<tool>` = the name after `c2o-`: `thermnet`, `se_trace`, …): EOSAT-1 examples, my cases, the editor, results |
| `https://tools.c2o.live/admin` | Instructors: usage counts (never anyone's case text) |
| `https://tools.c2o.live/healthz` | The load balancer's health check |

- **Sign-in.** The server verifies IAP's signed header (`C2O_WEB_AUTH=iap` in `ground.env`)
  against the `tools` backend only: `setup.sh` writes the metadata `c2o-iap-audience-tools`,
  `vm-bootstrap.sh` turns it into `C2O_WEB_IAP_AUDIENCES`. After updating to this version, rerun
  `setup.sh` once, then `vm-bootstrap.sh refresh` on the ground VM; until then every page says the
  sign-in cannot be verified. Instructors are `SMO_INSTRUCTORS` (`VOICE_INSTRUCTORS` in `c2o.env`).
- **Private workspaces.** Each person's cases and runs are kept in the volume `tools-workspace`,
  in a folder named by a hash of their account. Only the owner reads them; students download a ZIP
  (case and results) to hand in. The server deletes a workspace **7 days** after its owner's last
  change (`C2O_WEB_RETENTION_H`, default 168), each run's results after **48 h**
  (`C2O_WEB_RUN_RETENTION_H`) and any file after 30 days (`C2O_WEB_MAX_AGE_H`), at start-up and
  hourly. `c2o data list` shows the volume's size; to empty it at the end of term, stop the
  service and remove the volume (`docker compose … rm -sf tools && docker volume rm smo_tools-workspace`
  on the ground VM). Disk snapshots contain it while they exist.
- **Runs.** Each run is a child process with a time limit (`C2O_WEB_RUN_TIMEOUT_S`, 120 s), a memory
  limit (`C2O_WEB_RUN_MEM_MB`, 1536 in the cloud template), no network, no other processes, and no
  file access outside its own folder, the tools' own files and the EOSAT-1 configuration. At most
  `C2O_WEB_CONCURRENCY` (2) run at once, 20 wait, one per person.
- **Check:** as a student, open `https://tools.c2o.live/thermnet`, **Run** an example, see the checks
  and the temperature chart; open the same address in a private window as another student: the
  first student's runs are not listed. `curl -sI https://tools.c2o.live` without sign-in gives the
  IAP redirect, like every other screen.

## 9. The laptop as the simulator (10 min the first time)

Only **one** simulator may be connected. A new agent supersedes the old one, and the old one keeps
reconnecting, so two running simulators knock each other off every few seconds. **Always stop one
before starting the other.**

1. Run the **same commit** as the cloud (`git pull`). The link refuses a different mission config
   (close 4409, `config-mismatch`).
2. In Cloud Shell, fetch the credentials and switch the cloud to laptop mode. This stops the sim VM:

   ```bash
   gcloud secrets versions access latest --secret=c2o-link-session > session.env
   bash deploy/gcp/start.sh --sim=laptop
   ```

   Download `session.env` (Cloud Shell ⋮ menu → **Download**), then delete it in Cloud Shell
   (`rm session.env`). On the laptop, put it at **`C2O/sim/workspace/link/session.env`** and run
   `chmod 600` on it. That path is git-ignored. With gcloud on the laptop (signed in as an `@c2o.live`
   admin) you can instead run
   `gcloud secrets versions access latest --secret=c2o-link-session --project=c2o-live-prod > sim/workspace/link/session.env`.
3. On the laptop, from `C2O/sim`:

   ```bash
   SMO_LINK_URL=wss://link.c2o.live/link SMO_PROFILE=space ./start.sh
   ```

   (The Docker alternative is `deploy/gcp/env/space.env.laptop.example`.)
4. Open <https://sim.c2o.live/link-status> and check for `"state": "UP"`.

**Switching**

| From → to | Do |
|---|---|
| laptop → cloud sim | Ctrl+C the laptop's `start.sh` first, then `bash deploy/gcp/start.sh --sim=cloud` |
| cloud sim → laptop | `bash deploy/gcp/start.sh --sim=laptop` (stops the sim VM), then start the laptop |

The spacecraft state does not move with the switch: each simulator has its own. Save a breakpoint in the
instructor console before switching if you need continuity. After a secret rotation (step 11) the laptop
needs the new `session.env`.

## 10. Smoke test (20 min)

Use a private browser window for each identity.

| # | Do | Expect |
|---|---|---|
| 1 | `bash deploy/gcp/start.sh` | All five backends (welcome, ops, plan, sim, link) `HEALTHY` |
| 2 | `curl -sI http://ops.c2o.live` | `301` to `https://ops.c2o.live/` |
| 3 | `curl -sI https://ops.c2o.live` | `302` to `accounts.google.com` (IAP) |
| 4 | `curl -si https://link.c2o.live/link \| head -1` | `401` from the GSG (IAP off, no HMAC header) **[verify]** (a 400 also means "reached the GSG, refused") |
| 5 | Browser, a personal Gmail account → ops.c2o.live | Refused by Google (not an internal user) |
| 6 | Browser, `test.student@c2o.live` → ops.c2o.live | Password, then 2SV enrolment or prompt, then the **MCS** |
| 7 | Same student → plan.c2o.live | Planner |
| 7b | Same student → https://app.c2o.live | The welcome page: "Signed in as test.student@c2o.live", every screen with its status; the simulator link reads "No simulator connected" until one binds |
| 7c | Private window, no sign-in → https://c2o.live | The public site; "Sign in" leads to app.c2o.live |
| 8 | Same student → sim.c2o.live | IAP "You don't have access" |
| 9 | Instructor → sim.c2o.live | Instructor console (through the link) |
| 10 | Instructor → sim.c2o.live/link-status | JSON, `"state": "UP"` |
| 11 | Instructor → sim.c2o.live/config | `403` (never proxied) |
| 12 | Speed up the sim in the instructor console until a pass; in the MCS send S17.1 (connection test) | TM arrives; verification `COMPLETED` |
| 13 | Leave the MCS open 5 min | Live values keep updating (WebSocket through IAP) **[verify]** |
| 14 | `bash deploy/gcp/stop.sh --sim` (or Ctrl+C the laptop) | link-status `DOWN`; MCS shows *No TC connection* |
| 15 | `bash deploy/gcp/start.sh --sim=cloud` | link `UP` again within ~2 min, TM resumes |
| 16 | Leave a console open > 1 h | The LB closes WebSockets at 3600 s; the page should reconnect by itself **[verify]** |

## 11. Daily operations

Everything here is one command, `c2o` (install: see the top of this runbook). `c2o help` shows the
overview; `c2o COMMAND --help` the details. Anything that deletes asks first; `--yes` skips the
question. Run it on your Mac or in Cloud Shell, from anywhere.

**Everyday**

| Command | What it does |
|---|---|
| `c2o status` | Both VMs, the load balancer rules, every screen's health, both certificates, the simulator link (UP/DOWN), the automatic schedule, and a rough **cost per day in CAD** for the state things are in now, with one line on how to save more. `--quick` skips the link check (an SSH session) |
| `c2o up` | Class on: runs `start.sh` (3-5 min until healthy). `--sim=laptop` keeps the cloud simulator off (step 9); `--sim=cloud` uses it; default `SIM_MODE` in `c2o.env` |
| `c2o down` | Class off: runs `stop.sh`. A stopped VM costs only its disk; data, IP, certificates and sign-in all stay. `--sim` stops only the cloud simulator |
| `c2o down --all` | Also deletes the two load-balancer forwarding rules (`stop.sh --lb`): about CAD 0.50 a day less, but the site is unreachable until `c2o up`, which then takes a few minutes longer. For breaks of weeks |

**Automatic start and stop:** the timetable controller ([Timetable controller](#timetable-controller)).
`c2o schedule show` prints its plan; `c2o up --for 3h` and `c2o down` override it. The older
instance schedule (`c2o schedule set "Mon-Fri 08:00-18:00"`, `clear`; one Compute Engine schedule,
time zone America/Toronto, one window for all chosen days, up to 15 minutes late) is for
`CONTROLLER=no` only.

**Users** (sign in once with `c2o users login`, step 3)

| Command | What it does |
|---|---|
| `c2o users list` | Every account: name, email, role (student / instructor / admin), 2SV enrolled, suspended, last sign-in |
| `c2o users seats` | Accounts used of the 50 Cloud Identity Free allows (suspended accounts count) |
| `c2o users add jdoe --name "Jane Doe" [--role instructor]` | New account, temporary password printed once, put in the role's group |
| `c2o users import class.csv [--apply]` | A class list (`email,first,last,role`), dry run first |
| `c2o users import c2o-b-….json [--apply]` | A batch from the admin page: student accounts, printable slips ([Class registry](#class-registry-and-accounts)) |
| `c2o users policy` | The 2-step verification settings Google reports, per organisational unit |
| `c2o class sync` | Account states and 2SV enrolment to the admin page |
| `c2o users reset jdoe` | New temporary password (lost password) |
| `c2o users role jdoe instructor` | Move between `c2o-students` and `c2o-instructors` |
| `c2o users suspend jdoe` / `unsuspend` | Block or allow sign-in; the account still uses a seat |
| `c2o users remove jdoe` | Delete the account and free a seat. Permanent for the person; administrators are refused (use the Admin console for them) |

They sign in at <https://app.c2o.live> (the welcome page), change their password and enrol 2SV within
the enrolment period. At the end of term, `suspend` or `remove` accounts; removing frees a place
under the 50-user cap. Passwords and the access token never appear on a command line (`ps`): they
travel in temporary files readable only by you, deleted at once.

**Lost phone / 2SV lockout:** Admin console → Users → the user → **Security** →
*Get backup verification codes*, which you then give to the student.

**Recordings** (the data that grows: telemetry, dumps, reports)

```bash
c2o data list                                   # size of each store on each VM, plus snapshots
c2o data clean --telemetry                      # the MCS telemetry archive
c2o data clean --dumps --reports                # delayed-TM dumps (both VMs); reports and RF pass roll-ups
c2o data clean --all --snapshot                 # all three, after a disk snapshot (a way back)
c2o data clean --logbooks                       # every participant logbook, now (see below)
c2o data snapshot                               # snapshot both disks now
c2o data snapshots                              # list them
c2o data prune --keep 3                         # keep the newest 3 per VM, delete older
```

`clean` needs the VMs running (`c2o up`). It runs `vm-bootstrap.sh clean …` on each VM (your local copy,
sent over the IAP SSH session, so a VM does not need updating first): it stops the containers that
use those volumes, deletes the files with the image already on the VM (no downloads), and starts
them again; the screens are back in about a minute. It **never** touches saved scenarios, breakpoints,
config history or link state. `--designs` also deletes every SpaceCDF design; it asks twice, the
second time by typing `delete-designs`, even with `--yes`. Snapshots cost about USD 0.05 per GB-month
**[verify]**: prune them.

| Store (Docker volume) | VM | Holds | Cleared by |
|---|---|---|---|
| `ground-archive` | ground | MCS telemetry archive (SQLite) | `--telemetry` |
| `ground-dumps` | ground | Dumps received by the GSG | `--dumps` |
| `space-dumps` | sim | Dumps written by the simulator | `--dumps` |
| `ground-workspace` | ground | Reports, RF pass roll-ups | `--reports` |
| `ground-workspace/logbook` | ground | Participant logbooks (all screens and SpaceCDF) | `--logbooks` |
| `space-workspace` | sim | Scenarios, breakpoints, config history, link state | never |
| `space-workspace/logbook` | sim | The instructor's own logbook (console on the sim host) | `--logbooks` |
| `spacecdf-data` | ground | SpaceCDF designs | `--designs` only |

**Logbooks: privacy and retention.** Every screen has a **Logbook** button: participants note
decisions, observations and reflections and answer the course-workbook worksheets in context
(docs/plan_2026-11/LOGBOOK_SPEC.md).

- **Private.** A logbook belongs to the signed-in account (the IAP email; "this browser" when run
  locally). Only its owner can read it, through the screen they are using. Instructors get no view of
  participants' text, and `c2o` has no command that shows it. Students hand in the download if it is to
  be graded.
- **Kept 48 hours.** The server deletes a person's whole logbook 48 h after their last entry, and any
  entry older than 7 days even if they keep writing. Every screen runs this purge at start-up and
  hourly. Participants download it (Markdown, or printable HTML for a PDF) from the panel; the screens
  remind them at the end of a session and when less than 12 h remain.
- **Where.** One JSON-lines file per person (named by a hash of the account) in
  `ground-workspace/logbook/` on the ground VM, `space-workspace/logbook/` on the simulator VM for the
  instructor console. The logbook never crosses the space link. `c2o data list` shows its size;
  `c2o data clean --logbooks` deletes all of them at once (for example at the end of a term). It is not
  part of `--all`. Disk snapshots taken with `c2o data snapshot` contain logbooks for as long as the
  snapshot exists: prune them.
- **Settings** (ground.env / space.env): `SMO_LOGBOOK_RETENTION_H` (default 48) and
  `SMO_LOGBOOK_MAX_AGE_H` (default 168).

**Rotating the link secret** (each term, or at once if `session.env` may have leaked):

```bash
bash deploy/gcp/rotate-link-secret.sh
```

The ground VM issues the new pair, stores it in Secret Manager and restarts the ground containers. The
TM archive and dumps survive on volumes, and open consoles reconnect. A running sim VM re-reads it; a
stopped one picks it up at its next boot. Old versions are disabled. A laptop needs the new
`session.env` (step 9.2).

**Updating C2O** (push to GitHub first; update both VMs **and** the laptop to the same commit):

```bash
deploy/gcp/c2o update            # both VMs; or: c2o update ground | c2o update sim
```

(It runs `vm-bootstrap.sh update` on each VM over IAP SSH: git pull of `REPO_REF`, rebuild, restart.
`vm-bootstrap.sh` itself only runs on the VMs; started on a laptop it says so and stops.)

A stopped sim VM must be started for this (`c2o up --sim=cloud`). Otherwise it keeps its old
checkout. After editing anything in `deploy/gcp/` itself, rerun `setup.sh`: it refreshes the startup
script in the VMs' metadata.

**Logs** (on the ground VM, `cd /opt/c2o/sim`):
`sudo docker compose --env-file docker/ground.env -f docker/compose.yaml --profile ground logs -f gsg mcs`.
Link events are `key=value` lines (`event=link_up`, `link_down`, `link_superseded`, …).

**What `c2o` calls** (to do a step by hand): `c2o up` = `bash deploy/gcp/start.sh [--sim=…]`;
`c2o down` = `bash deploy/gcp/stop.sh` (`--all` = `--lb`, removing the forwarding rules
`c2o-fr-https` and `c2o-fr-http`); `c2o data snapshot` =
`gcloud compute disks snapshot c2o-ground-vm --zone=northamerica-northeast2-a`; the schedule is
`gcloud compute resource-policies create instance-schedule c2o-schedule` plus
`gcloud compute instances add-resource-policies`; users go to the Admin SDK Directory API
(`admin.googleapis.com/admin/directory/v1`, users and group members).

## Class registry and accounts

The class registry keeps, for each class: the people (given and family name, language, level,
account, the address the class list gave), the missions, the design roles, the two operations teams
with their positions, and the timetable. It runs in the welcome page process on the ground VM
(`sim/tools/c2o_registry`); its files are in the ground workspace volume (`registry/`) on the VM's
disk in Toronto, never in Git, never on the public site (the site's audit refuses them), never in an
export. Contract: `docs/plan_2027-01/CLASS_REGISTRY.md`. Instructors work on
**https://app.c2o.live/admin** (English and French); students see only their own classes, and only
their classmates' names.

Three signed-in views sit on the welcome page (screenshots: `docs/plan_2027-01/registry_views/`):

| Address | Who | What it shows |
|---|---|---|
| `https://app.c2o.live/admin` (lands on **Today**) | you (`VOICE_INSTRUCTORS`) | today's slots, what runs, the controller's last report and overrides, what needs attention (start points not built, no failure scenario chosen for a graded simulation, accounts without 2SV, drafts, clock changes), links to each tool's instructor screens; then the sections below |
| `https://app.c2o.live/teach` | the class's teaching team (Classes → *Teaching team*: instructor or teaching assistant) and you | today's slot and plan, the course week, who is in which role, team and position, the simulator (start, pause, load a breakpoint of the slot and freeze, start or stop a failure scenario), the failure scenarios kept on the server for each simulator slot, prepared sets, links to the class panel and the Crew view. No account, class-list, timetable or platform route |
| `https://app.c2o.live/class` (and a card at the top of the welcome page) | every signed-in account | the student's class, team, roles and position for the slot in force, what is open now and until when, the next sessions of their class and team, links to what they may open, where to hand in work (Brightspace, named only), and a plain message when nothing runs for them |

| Section | What you do there |
|---|---|
| Today | The landing page above |
| Classes | Create a class; upload a class list (CSV or XLSX from uOttawa's systems, English or French column names); check the dry run (new, check, already there, duplicates, errors; accounts proposed); apply; edit or remove a person |
| Accounts | Seats used of the 50; each person's account state and 2SV enrolment; prepare the batch of accounts to create |
| Roles | Design roles (room size, any number of people per role, one person in several roles, "Everyone to this role") and operations teams (Garnet, Grey, seven positions, operators and observers); drag and drop, or select and *Add* with the keyboard; **prepared sets** made ahead and applied in one action in class (week 2 at about 19:20, week 7 at 18:35) |
| Missions and simulator | Which class or team may edit or read each mission; which simulator configurations and start points (cold boot, the card breakpoints, breakpoints saved in the simulator) the class may use; whether class members may watch the simulator screens outside their own slots |
| Timetable | Week view, next session, new and edited slots (hosts on, class, team, start point: cold, a course start point `crs-`, a card, a saved breakpoint or the end state of an earlier slot; *Hold* freezes the simulator after the load until the instructor starts it), copy a week, *Publish* a draft, import WP1's `schedule.yaml` with a dry run first (its `proposed` slots arrive as **drafts**: only instructors see them and no VM starts for them), the cost of the timetable, a note in weeks where the clocks change. Failure scenarios are never set here: see `/teach` |
| Platform | What runs now and what the controller plans, "Extend this session by 30 minutes", "A simulator session is running" (the stop safeguard), the cost of the timetable |

**Settings it needs** (all written by `setup.sh` and `vm-bootstrap.sh`; nothing to edit by hand):
`sim/docker/registry.env`, read only by the welcome page: the batch-signing key (Secret Manager
`c2o-registry-batch-key`), the welcome page's IAP audience (metadata `c2o-iap-audience-portal`), the
controller's bucket and the account cap. **After updating to this version: rerun `setup.sh`, then
`sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh` on the ground VM**, and `c2o users login`
once on your Mac (a new read-only scope for `c2o users policy`). Until the audience is set the admin
pages show everything but refuse changes ("audience-unset").

### Course start points: `c2o breakpoints build`

The simulator sessions of weeks 7 to 11 start from the course breakpoints (`crs-…`,
`sim/configs/eosat1/course_breakpoints.yaml`). They are built on the simulator VM, in its workspace
volume, and never committed. Once before week 7 and after every `c2o update sim`, outside class time:

```bash
c2o up --sim=cloud --for 1h        # if the simulator VM is off
c2o breakpoints build              # about 25 minutes; builds only what is missing or out of date, checks, restarts the simulator
c2o breakpoints check              # a few minutes: loads each one and checks its state
```

It refuses while a slot is on or starts within 45 minutes (`--force` overrides). The registry agent
loads a slot's start point once, from 15 minutes before the slot; for a class session (*Hold*, on
by default) it then freezes the simulator, so the spacecraft is still 5 minutes before its pass when
the instructor presses *Start* on `/teach` (or resumes in the instructor console). A slot's start
point never loads while another simulator slot is in force or its end state is not yet saved, so
the 20:35 and 21:50 practice slots follow the class without cutting into it; the end state of each
slot is saved as `<class>-<slot>-end`, which a later slot can start from.

### Creating the accounts (decided: from your computer, not from the server)

1. Admin page → **Classes**: upload the class list, check, apply.
2. **Accounts** → *Prepare a batch*: the page downloads `c2o-b-….json`, signed with the batch key.
   It holds names and account names; no password and no contact address.
3. On your Mac: `c2o users import ~/Downloads/c2o-b-….json` (dry run), then the same with
   `--apply`. The command checks the signature, refuses anything but new **student** accounts in
   `@c2o.live` (it never changes an existing account, so an instructor in the list stays an
   instructor), stops at the 50-account cap (`--over-cap` if Google raised it), creates the accounts
   with a random first password that must be changed at first sign-in (in `STUDENTS_OU` if set),
   and opens **a sheet of slips to print**: one per student, in their language first and the other
   below, with the account, the first password and the four sign-in steps. No password appears on
   the screen, on a command line, in a log or in the registry. Press Enter when it is printed: the
   sheet is deleted. Then it sends the account states to the admin page (`c2o class sync`).
4. Hand out the slips in the first class (below). A student who was absent: `c2o users reset name`,
   and give them the new password in person.

**Why not from the admin page (option a).** The Admin SDK can be called by a service account that
holds an admin role, without domain-wide delegation (Admin console → Account → Admin roles → a
custom role with *Users: Create, Read, Update* → *Assign service accounts*). Even narrowed to user
management, that credential would sit on the internet-facing ground VM, and *Update* includes
resetting passwords: anyone who broke into the VM could take over every student account. Google's
page does not show an organisational-unit scope for service-account assignments, so it could not be
narrowed to `/Students` with certainty. Option b keeps the only admin credential on your Mac and
shows you every account before it exists, at the cost of one command per class list. Not built.

**Why slips and not e-mail.** Cloud Identity Free has no mail service, so the server cannot send;
a password e-mailed to a university address sits in two mailboxes indefinitely; and the first class
sets up 2SV together anyway. Slips are handed out once, and the first password dies at first sign-in.

### First class: accounts and 2-step verification checklist

For WP1's week 1 session plan (accounts must work by 18:20).

* **Two to three weeks before** (by 21 December): `c2o users seats` (room for the class under 50?
  if not, ask Google for more now: §1 "User limit"); §2 settings in place, `c2o users policy` says
  enforcement is on; create OU `Students` and set `STUDENTS_OU` (optional, §2); test with
  `test.student` from a private window: password change, 2SV enrolment with an authenticator app.
* **4 to 8 January**: upload the class list, apply, prepare the batch, `c2o users import … --apply`,
  print the slips (and a spare set of instructions without passwords for the room screen).
  Check the timetable (Timetable → Import from the course schedule) and `c2o schedule show`.
* **11 January, 17:15**: the controller has started the ground VM (`c2o schedule show`, or the
  admin page's Platform section); `https://app.c2o.live` opens.
* **In class**: hand out the slips; everyone signs in at app.c2o.live, chooses a password, installs
  an authenticator app or makes a passkey, enrols in 2SV, prints or photographs the backup codes;
  students without a smartphone take the laptop paths of §2; note anyone who could not finish.
* **After class**: `c2o class sync`; the Accounts section shows who has not enrolled; they have
  until the enrolment period ends (two weeks after their account was made). Collect the unused slips
  and destroy them.

## Timetable controller

The simulator VM and the voice VM run only during `sim` slots; the ground VM (design tool, tools,
mission control) during every slot. Outside the slots everything is off and the signed-in addresses
show a plain page: the platform is asleep, the next session, the open material at c2o.live, the
contact line.

```
admin page ──timetable.json, control.json──► gs://<PROJECT>-control (Toronto) ◄──override.json── c2o up/down/schedule
                                                   │  ▲ status.json
Cloud Scheduler (Toronto, every 5 min) ──OIDC──► Cloud Run function c2o-controller (Toronto)
                                                   ├─ Compute Engine: start / stop c2o-ground-vm, c2o-sim-vm, c2o-voice-vm
                                                   └─ gs://<PROJECT>-site/asleep/index.html (the "asleep" page)
```

**Chosen: Cloud Scheduler + a Cloud Run function** (workflow §7.4 option A). It runs while every VM
is off, which a controller on the ground VM cannot; Compute Engine instance schedules allow one
start and one stop time per schedule, which a weekly timetable with labs and team practices does not
fit. The decision code (`sim/tools/c2o_registry/controller.py`) is the same in the function, in
`c2o schedule show` on your Mac and on the admin page, and the tests run it with a fake clock.

**Rules.** A window starts 15 minutes before its first slot (boot, then the ground agent loads the
slot's start point through the space link) and ends 10 minutes after its last; slots less than 30
minutes apart are one window. Each run compares the wanted with the actual state and corrects only
the difference, so a missed run is caught by the next. A break inside a slot (weeks 10 and 11) never
stops anything; pause the simulation in the instructor console as usual. At the end of a `sim` slot,
during the grace period, the welcome page saves a breakpoint named `<class>-<slot>-end`. Draft slots
start nothing.

**Overrides and safeguards.**

| You do | Effect |
|---|---|
| `c2o up [--for 3h]` | VMs on now and kept on for that long (`--sim=cloud` default from `SIM_MODE`) |
| `c2o down [--sim] [--for 2h]` | VMs off now; the controller keeps them off until the current window would have ended (or `--for`); the next slot starts as planned. `--sim`: the simulator only |
| Admin page → *Extend this session by 30 minutes* | Whatever runs stays on 30 minutes past its planned stop (repeatable, up to 120 minutes at a time) |
| Admin page → *A simulator session is running* | A planned stop is held for up to an hour, with a warning on the Platform section; after that hour it stops anyway. Untick at the end |
| `c2o schedule pause` / `resume` | The controller starts and stops nothing (for maintenance) |
| `c2o schedule show` | Now, the next windows, overrides, the controller's last report, warnings and the cost |
| `c2o schedule sync` | Copy the timetable from the ground VM now (the welcome page does it within a minute of a change while the ground VM runs) |
| `c2o schedule tick` | One dry run from your Mac with the real VM states |
| `c2o schedule deploy` | Redeploy the function after a code update |

The older `c2o schedule set` (one window for all days) still exists for `CONTROLLER=no`; with the
controller on, `setup.sh` and `c2o schedule show` warn if one is left attached: `c2o schedule clear`.

**The asleep page.** The URL map has a custom error response policy: when a screen's back end
answers 502, 503 or 504 (its VM is off, or its containers are restarting or not answering), the load balancer serves `/asleep/index.html` from the public site's
bucket with status 503. An application's own error (500) is passed through as it is, so a fault in one tool does not read as "asleep". The controller rewrites that page when the next session changes; it has
no script, no style attribute, both languages, no names (the bucket is public). `c2o site push`
leaves `asleep/` alone. **[verify]** in the real project that Google applies the policy to the load
balancer's own "no healthy upstream" answer (its documentation covers errors from back ends and
says load-balancer errors are covered, with exceptions). If it is not, the fallback is a second URL
map that the controller swaps in while everything is off; that needs `compute.urlMaps.update` for
the controller, so it is not built until the first check says it is needed.

**Permissions and residency.** The function's service account `c2o-controller` has a custom role
with `compute.instances.get/list/start/stop/resume` and `compute.zoneOperations.get` only, object
rights on the control bucket, and object rights on the public bucket limited by an IAM condition to
`asleep/`. The ground VM's account may read and write the control bucket. Bucket, function, its
build artefacts (Artifact Registry `gcf-artifacts`) and the Scheduler job are all in
`northamerica-northeast2`. The function is not public (IAM invoker: the controller's account, used
by Scheduler through an OIDC token).

**Cost.** Scheduler: 3 jobs free per billing account (one used). Function: about 8,700 short calls
a month, inside the free tier. Bucket: a few kilobytes. For the winter timetable (12 classes, 4
design labs, 5 team practice slots, 1 preparation slot): about 65 h of ground VM, 32 h of
simulator and 32 h of voice VM over the term, roughly **CAD 11 of VM time for the whole term**,
against about CAD 176 a month for those VMs running around the clock. The fixed costs (load
balancer rules, Cloud Armor, disks, addresses: about CAD 61 a month) do not change. `c2o schedule
show` and the Platform section print the month-by-month estimate. **[verify]** prices in the
calculator.

**Set up:** `CONTROLLER=yes` (default) in `c2o.env`, then `bash deploy/gcp/setup.sh` (it enables
Cloud Scheduler, Cloud Functions, Cloud Run, Cloud Build and Artifact Registry, and creates the
bucket, service account, role, function and job), then `c2o schedule show` after five minutes.

### Wake page

`https://app.c2o.live/wake` starts the platform from a browser while every VM is off, for one
or three hours, with or without the simulator. It is the same decision as `c2o up --for 3h`:
the page writes the `up` entry in `override.json` and runs the controller at once, and the
wake ends by itself. "Back to the timetable now" drops it early. The asleep page carries a
small "Course staff: start the platform" link to it.

Turn it on by naming the accounts in `c2o.env`, then run the set-up script again:

```bash
WAKE_USERS="you@c2o.live"          # spaces between several accounts
bash deploy/gcp/setup.sh
```

How it is protected:

- The page is served by the controller's function through the load balancer, with Google
  sign-in (IAP) on its own backend service, `c2o-be-wake`. Only the accounts in `WAKE_USERS`
  hold the access role on that backend.
- The function still refuses unauthenticated calls. Its only invokers are the scheduler's
  service account and IAP's service agent.
- The function checks IAP's signed header itself (signature, audience, issuer, expiry) and
  then the account's name against `WAKE_USERS`, so a mistake in the access list alone does
  not open it.
- A wake or release is accepted only from the page's own form (the request's origin must be
  `https://app.c2o.live`).
- The page can do two things: keep the VMs on for at most three hours, and drop that again.
  It cannot pause the timetable, change it, or reach any class data.

Each use is recorded in `override.json` as `by: wake-page:<account>` and shows in
`c2o schedule show`. Accounts are still created from your computer (`c2o` on the Mac); the
wake page is for the things the web pages can do once the platform is up: timetable, classes,
simulator sessions.

Not yet checked on Google Cloud: see "What was checked offline and what was not".

## Voice loops

Mission-control voice loops in the browser (WP-4 prototype; Franz's rulings V1-V4 of 2026-11-02 in
`docs/plan_2026-11/REDESIGN_DECISIONS.md`): **LiveKit**, on **its own small VM with a static public
IP**, started and stopped with `c2o up` / `c2o down`, **recordings off**.

```
browser on ops.c2o.live (IAP)                       c2o-voice-vm  e2-small, static IP, Debian 12 + Docker
  /voice  keyset panel ──POST /api/voice/token──► MCS (ground VM): IAP identity + position
          (or the Voice button in the MCS header)     + voice_loops.yaml -> one JWT per loop (10 min)
          ──WSS 443  voice.c2o.live ─────────────────► Caddy ─► LiveKit :7880  (signalling)
          ──UDP 50000-60000 / TCP 7881 ──────────────► LiveKit  (audio, ICE)
          ──UDP 3478 / TLS 443 voice-turn.c2o.live ──► LiveKit embedded TURN (restrictive networks)
```

**Why audio does not go through the load balancer.** WebRTC media is UDP (or TURN) and cannot pass
the HTTPS load balancer or IAP. So the voice VM has a public address and only LiveKit's ports open.
Nobody gets in without a **token**, and only the MCS mints tokens, behind IAP. The token names
the person (the IAP email), their position, the one loop it is for, and whether they may talk. It
is valid for 10 minutes; the panel fetches new ones at 7.5 minutes.

**Loops are data**: `sim/configs/eosat1/voice/voice_loops.yaml`. Today there are nine: the FD loop (all
positions), Ops coordination, one per subsystem (EPS/TCS, AOCS/FD, TT&C, Payload, FDIR/Systems,
Propulsion) and Instructor/SIM. Each loop is one LiveKit room, `c2o-<loop id>`. For each position the
file gives the highest state (`OFF`, `MON` to listen, `TALK` to listen and push-to-talk) and the
state when the panel opens.

- A student's browser is **never told** that a loop with `OFF` access exists. The Instructor/SIM loop is
  `instructor_only`, and the MCS refuses to load a file that gives any student position access to it.
- `canPublish` is set only on TALK loops, so even a modified browser cannot talk on a MON loop.
- You talk on one loop at a time.
- The microphone is published muted and opened only while push-to-talk is held (Space, or the button)
  or latched. Echo cancellation, noise suppression and automatic gain are on.

**Who is who.**
- **Position:** until seat binding exists (WP10), the position is the one selected in the MCS
  header. It is browser-claimed, exactly like the MCS's own commanding position today.
- **Name:** the talker indicator shows the IAP email, which nobody can type over.
- **Instructor and SIM role-player seats, and the Instructor/SIM loop:** these need an account listed
  in `VOICE_INSTRUCTORS` in `c2o.env`. The app cannot read the `c2o-instructors` group, so keep the two
  lists in step. The same list decides who sees the instructor tools on the welcome page
  (`SMO_INSTRUCTORS` in `sim/docker/ground.env`, written by `vm-bootstrap.sh`); students do not see them.

### Set it up (once, about 20 minutes plus DNS)

1. **`c2o.env`** (see `c2o.env.example`): leave `CREATE_VOICE_VM=yes`. List the instructor accounts:
   `VOICE_INSTRUCTORS="admin@c2o.live prof@c2o.live"`. Optionally set `VOICE_ACME_EMAIL` (the address
   Let's Encrypt writes to).
2. **`bash deploy/gcp/setup.sh`**. In addition to everything else, it creates:
   - the secret `c2o-livekit-keys`. The API key pair is generated on your computer and piped
     into Secret Manager; it never appears on a command line or in a file.
   - the service account `c2o-voice`
   - the static IP `c2o-voice-ip`
   - the firewall rule `c2o-allow-voice`
   - the VM `c2o-voice-vm`

   It also gives the ground VM the voice settings (instance metadata).
3. **Two A records at Squarespace**, printed at the end of `setup.sh`. Both point to the **voice VM's
   address**, *not* the load balancer's:

   | Name (host) | Type | Data |
   |---|---|---|
   | `voice` | A | *voice IP* |
   | `voice-turn` | A | *voice IP* |

   To show the address again:
   `gcloud compute addresses describe c2o-voice-ip --region=northamerica-northeast2 --format='value(address)'`.
   TURN over TLS needs its own name and certificate, hence the second record. Caddy on the VM gets
   both certificates from Let's Encrypt as soon as the names resolve. It retries by itself, so the
   order does not matter.
4. **Ground VM:** push the branch, then bring the ground VM's code up to date. The new MCS code and the
   `livekit-api` package are in the image, and `voice.env` is written from the secret:

   ```bash
   gcloud compute ssh c2o-ground-vm --zone=northamerica-northeast2-a --tunnel-through-iap \
       --command='sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh update'
   ```

5. **Check:**
   - `curl https://voice.c2o.live/` prints `OK`.
   - `c2o status` shows "Voice loops server … UP".
   - In the MCS, the **Voice** button opens the panel; **Join voice loops**, then hold Space to talk.
   - The direct address is `https://ops.c2o.live/voice`.

### Every day

`c2o up` starts the voice VM along with the others and prints the voice address. `c2o down` stops it.
`c2o schedule set …` includes it, because the voice VM follows the ground VM. `c2o status` shows it,
whether LiveKit answers, and its cost. Stopped, it costs only its disk and its reserved IP.

**Using the panel.** Open it from the **Voice** button in the MCS header, or **Pop out** to a window
of its own (useful when you move around the console).
- Hiding the docked panel keeps you on the loops. **Leave** disconnects.
- Space talks while the panel has the keyboard focus, so click into the panel first. In a pop-out
  window this is always the case.
- Use a headset.

### Ports (firewall rule `c2o-allow-voice`, source anywhere)

These are LiveKit's documented ports for a single VM (checked 2026-11-02 against docs.livekit.io,
"Firewall configuration" and "Deploy to a VM", and the v1.13.10 source):

| Port | What |
|---|---|
| TCP 443 | Caddy, split by TLS name: `voice.` → LiveKit signalling (WSS); `voice-turn.` → TURN/TLS. TURN/TLS is the path through networks that allow only HTTPS |
| TCP 80 | Let's Encrypt HTTP-01 challenges |
| TCP 7881 | WebRTC over TCP, when UDP is blocked |
| UDP 3478 | Embedded TURN/UDP (also STUN) |
| UDP 50000-60000 | WebRTC over UDP, the normal path |

Port 7880 (LiveKit's HTTP) listens on 127.0.0.1 only. TURN/TLS: Caddy ends TLS and passes the
client address with a PROXY v2 header (`turn.proxy_protocol: true`); without it Firefox rejects the
TURN allocation. The two images are pinned by tag and digest in `voice-bootstrap.sh`
(`livekit/livekit-server:v1.13.10`, `livekit/caddyl4:v2.11.3`). No Redis, because a single node does
not need it.

### Change the loops

1. Edit `sim/configs/eosat1/voice/voice_loops.yaml` (comments at the top). Write `"OFF"` in quotes:
   YAML reads a bare OFF as false.
2. Run `python3 -m pytest -q sim/tests/test_content/test_voice_loops_config.py`.
3. Push, then run `vm-bootstrap.sh update` on the ground VM.

An invalid file switches off only voice: the MCS log says why and the panel says "unavailable".
Nothing on the voice VM changes, because rooms are created when someone joins.

### Rotate the voice keys

```bash
python3 -c 'import secrets; print("LIVEKIT_API_KEY=API" + secrets.token_hex(6)); print("LIVEKIT_API_SECRET=" + secrets.token_urlsafe(32))' \
  | gcloud secrets versions add c2o-livekit-keys --data-file=-
gcloud compute ssh c2o-voice-vm  --zone=northamerica-northeast2-a --tunnel-through-iap --command='sudo bash /opt/c2o-voice/voice-bootstrap.sh refresh'
gcloud compute ssh c2o-ground-vm --zone=northamerica-northeast2-a --tunnel-through-iap --command='sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh'
```

People on the loops are disconnected once and must press **Rejoin**.

### On a laptop (no cloud)

From `sim/`:

```bash
docker compose -f docker/compose.yaml --profile voice up -d livekit   # LiveKit dev mode, loopback only
SMO_VOICE=dev ./start.sh                                             # or SMO_VOICE=dev in docker/ground.env
```

Open `http://localhost:9090`, then **Voice**. The `livekit` service runs `livekit-server --dev` on
127.0.0.1:7880 (signalling), 7881/tcp and 7882/udp with a fixed development key that the MCS knows
under `SMO_VOICE=dev`. Locally there is no sign-in: you type a name, which the panel shows as
"unverified", and anyone on the machine may take the instructor seats (`SMO_VOICE_LOCAL_INSTRUCTOR=0`
turns that off). Two browser windows with two names are enough to try a loop.

### Costs (list prices, Toronto, retrieved 2026-11-02)

| Item | Unit price | 24/7 | Class schedule (40 h/month) |
|---|---|---|---|
| Voice VM e2-small | $0.0184/h | $13.43 | $0.74 |
| 10 GB balanced disk | $0.11/GB-month | $1.10 | $1.10 |
| Static IPv4 | $0.005/h in use, $0.01/h reserved while the VM is stopped | $3.65 | $7.10 |
| Internet egress (audio flows only while someone talks: Opus about 30-50 kbit/s per listener) | $0.12/GiB | < $1 | < $0.20 |
| **Total** | | **≈ US$18 (CAD 25)** | **≈ US$9 (CAD 13)** |

The reserved IP is the largest part of the class-schedule cost. Releasing it would change the address
every term, and with it the two DNS records. One e2-small comfortably serves a class on audio only
(LiveKit forwards Opus packets, it does not mix) **[verify]** in a real class with `docker stats`.

### Not in the prototype

- **Recordings:** they stay off (`recordings: false`). The plan is an instructor-only switch using
  LiveKit egress into a Toronto bucket, stamped with UTC and sim time and indexed in the console log.
  `smo_mcs/voice.py: start_recording` is the stub.
- Seat binding (WP10) and the IAP-signed JWT are now done: see "Console seats" below. A voice
  token is minted only for a desk the caller holds.
- **Private lines and bots on the loops (WP-8).**
- **Per-session room prefixes:** the prefix is `c2o` for everyone. Set `SMO_VOICE_ROOM_PREFIX` per
  ground stack once there is more than one team.

## Console seats

Who holds which MCS desk is decided by the MCS on the ground VM, from the IAP sign-in (redesign WP10,
REDESIGN_DECISIONS #4 and #6). The MCS manual explains the screens (`sim/docs/OPERATIONS_GUIDE.md`,
"Console seats"). What the deployment needs:

- **Identity.** The MCS verifies IAP's signed header `X-Goog-IAP-JWT-Assertion` (ES256, Google's
  public keys from `www.gstatic.com/iap/verify/public_key-jwk`, cached 12 h, fetched through Cloud
  NAT) and takes the person from its `email` claim. The audience must be one of the backend services
  the request can come through: `ops` (the MCS), `sim` (the instructor console's `/api/seats*`, which
  the GSG forwards to the MCS on the same VM) and `plan` (the planner's uploads, which now carry the
  person). `setup.sh` reads their numeric ids and the project number and stores them in the ground VM's
  metadata `c2o-iap-audiences`; `vm-bootstrap.sh` writes them to `sim/docker/ground.env` as
  `SMO_IAP_AUDIENCES`. `deploy/gcp/env/ground.env.example` sets `SMO_SEATS=iap`.
- **After updating to this version:** rerun `bash deploy/gcp/setup.sh` once (it only adds the metadata;
  nothing else changes), then on the ground VM
  `sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh`. Until then the MCS refuses every command
  with "Sign-in could not be verified (audience-unset)", and the bootstrap log says so. No `c2o.env`
  change is needed.
- **Instructors** are the accounts in `VOICE_INSTRUCTORS` (c2o.env), written as `SMO_INSTRUCTORS`. Only
  they get the seat board (`https://ops.<domain>/seats`, and the *Crew* view at `https://sim.<domain>`),
  the anonymous ground-activity feed, and the assign / vacate / rotate / lock / pair actions. The
  server checks; hiding the buttons is not the guard.
- **No identity crosses the link.** `/api/seats*` is answered on the ground by the GSG (forwarded to the
  MCS on `127.0.0.1:9090`, `SMO_GSG_MCS_URL`). It is not on the link allowlist, and the instructor
  timeline's ground lanes (alarm acknowledgements, procedure steps, GO/NO-GO, voice talk, desk staffing)
  come from an identity-free summary by position (`sim/docs/web_2026-10/LINK_DESIGN.md` §3.9).
- **Escape hatch (not for classes):** `SMO_IAP_VERIFY=0` in `ground.env` trusts the plain email header
  (logged as a warning; every person is then marked unverified). `SMO_SEATS=off` removes the seats:
  positions are self-asserted again and every command is logged unverified.
- **Smoke test:** a student opens `https://ops.<domain>`, *Desk* → *Claim* a desk; *Desk* shows the
  name; a command sent from a desk they do not hold is refused; the instructor sees them on
  `https://sim.<domain>` → *Crew*.

## Data residency (Canada)

Everything C2O keeps is in Toronto (`REGION`, `northamerica-northeast2`): the VMs and their disks, disk
snapshots (`--storage-location`), and the secrets (user-managed replication in `REGION`). `setup.sh` also:

- routes the project's logs to a bucket `c2o-logs` in `REGION` (30-day retention). Google's default
  `_Default` bucket is "global"; logs written before the change expire there on their own. The
  `_Required` bucket (admin audit logs) is created by Google as global and cannot be moved.
- sets the resource-locations policy on the project to `in:canada-locations`, so nothing new can be
  created outside Canada. Global resources (the load balancer, its address and certificates) are not
  affected. Setting it needs the Organization Policy Administrator role; `setup.sh` prints the command
  if your account lacks it.

The load balancer is Google's global front end: visitors connect at Google's nearest edge, which
forwards to the Toronto VMs; it stores nothing.

The class registry (class lists, accounts, roles, timetable, its audit trail) is on the ground VM's
disk in the ground workspace volume; disk snapshots contain it while they exist. The timetable
controller's bucket holds the timetable and the instructors' overrides (slot ids, dates, class ids,
no names) in `REGION`; its function, build artefacts and Scheduler job are in `REGION` too. Account
batches pass through your Mac's Downloads folder (names and account names, no passwords); the slip
sheet lives in a private temporary folder until you press Enter.

## Public site

Decided by Franz Newland on 2026-12-06: what needs little computing is open to everyone without signing
in, and everything else says to contact him at franz.newland@gmail.com. `https://c2o.live` is that open
part; the signed-in welcome page moved to `https://app.c2o.live`. The tools, SpaceCDF, the simulator and
every other screen keep their addresses and their sign-in.

**What is public.** Static pages in English and French (language switch, light and dark, no cookies,
no tracking, no request to any other site), generated by `deploy/public_site/build.py`:

| Address | What |
|---|---|
| `/` | What C2O is, the seven lifecycle stages with the tools in each, what is open here and what needs an account, the contact line |
| `/tools/<tool>/` | Tool guide, one page per tool and per operations screen: what it does, where it sits, what it needs and produces, pictures from the worked example |
| `/example/` and `/example/<step>/` | The EOSAT-1 worked example (`tools/missions/eosat1`), read only: every step's cases, seeds, approval, actions and notes, and the stored results with charts (the tools host's own chart library) and tables. Checked against the package manifest (SHA-256) at build time |
| `/docs/` | The PDFs `smo_common/downloads.yaml` lists for students, minus any that fail the content rules (the four ORBIT NORTH syllabi carry a second e-mail address and are left out); course videos only when built with `--videos` |
| `/books/` | The volumes of `books/series.yaml` that are not drafts (D1, O1, O2, O3); the e-book only where `downloads.yaml` lists it for students (D1 and O1 in English and French; O2 and O3 are excluded there until released) |
| `/access/` | Accounts and sign-in; also IAP's refusal page for a signed-in account without the role |

**What is not.** Running anything (tools, SpaceCDF, simulator, mission control), loading or comparing
the worked example, logbooks, workspaces, the draft books (`/drafts` on the apex redirects to
`app.c2o.live`), instructor documents, anything `downloads.yaml` excludes, anything matching GNG1103,
the worked example's internal reports (`LEARNER_JOURNEY.md`, `INDEPENDENT_CHECK.md`, `CORRECTIONS_V3.md`).
The build's audit fails (and leaves nothing to push) on any of these, on a secret, an `.env` file, an
e-mail address other than the contact address, a person's name in an approval, an absolute build path,
a file from `deploy/` other than the site's own assets, a repository file git does not track, an
external URL other than the contact mailto and the `app`/`tools`/screen hosts, an inline script or
style (the Content-Security-Policy forbids them) or a restrictive marking (EXPORT_CHECK_SPEC MK-03/04).

**How it is served.** Bucket `SITE_BUCKET` (default `<PROJECT>-site`) in `REGION`, uniform bucket-level
access, readable by `allUsers`, no versioning, no soft delete, no usage logs; main page `index.html`,
error page `404.html`. The load balancer reaches it through the backend bucket `c2o-be-site` (Cloud CDN
off unless `SITE_CDN=yes`), which adds the headers of `deploy/public_site/headers.txt`:
Strict-Transport-Security, X-Content-Type-Options, Referrer-Policy (no-referrer), X-Frame-Options and a
Content-Security-Policy that allows only the site's own scripts, styles, images, fonts and media. The
only logs are the load balancer's request logs, already in `c2o-logs` in Toronto; no IAP, so no account
names in them. `setup.sh` creates all of it (`PUBLIC_SITE=yes`, the default).

**Publish** (on the laptop or in Cloud Shell, from the repository root; python3 with pyyaml and
`pdftotext` from poppler):

```bash
git push                      # the audit requires every published file to be in the repository
c2o site build                # -> deploy/public_site/out, audited; prints what it left out and why
python3 deploy/public_site/serve.py deploy/public_site/out     # optional: look at http://127.0.0.1:8085
c2o site push                 # copies only changed files; deletes files no longer in the build
c2o check                     # the public site answers, app.c2o.live and every screen ask for sign-in
```

`c2o site build --videos` adds the course videos published by `video/` (`sim/workspace/videos`; MP4,
captions, poster and transcript only, never the narration review); `--noindex` asks search engines not
to index the site. Accessibility and screenshots: `python3 deploy/public_site/check_site.py` (Playwright
with Chromium and axe-core, installed locally). Tests: `python3 -m pytest deploy/public_site/tests`.

**Take it down quickly:** `c2o site down` removes the public read permission; visitors get 403 within
about a minute and the files stay in the bucket (`c2o site up` reverses it). By hand:
`gcloud storage buckets remove-iam-policy-binding gs://c2o-live-prod-site --member=allUsers --role=roles/storage.objectViewer`.

**Org policies.** New organisations come with "secure by default" policies, and two of them stop a
public bucket:

1. `iam.allowedPolicyMemberDomains` (domain-restricted sharing) refuses `allUsers`. `setup.sh` warns
   "could not be made public" and carries on. The narrowest fix is an exception for resources carrying
   a tag, put on the bucket only. As `admin@c2o.live`, with `ORG` the organisation ID and `CUST` the
   directory customer ID (`gcloud organizations list` shows both) **[verify]**:
   ```bash
   gcloud resource-manager tags keys create c2o-public --parent=organizations/$ORG
   gcloud resource-manager tags values create yes --parent=$ORG/c2o-public
   gcloud resource-manager tags bindings create --tag-value=$ORG/c2o-public/yes \
       --parent=//storage.googleapis.com/projects/_/buckets/c2o-live-prod-site --location=northamerica-northeast2
   cat > /tmp/drs.yaml <<EOF
   name: projects/c2o-live-prod/policies/iam.allowedPolicyMemberDomains
   spec:
     rules:
     - condition: {expression: "resource.matchTag('$ORG/c2o-public', 'yes')"}
       allowAll: true
     - values: {allowedValues: ["$CUST"]}
   EOF
   gcloud org-policies set-policy /tmp/drs.yaml
   ```
   The rest of the project keeps refusing outside accounts. (Coarser: `allowAll: true` with no
   condition on the project; that also lets an owner add a Gmail account to the project's IAM.)
2. `storage.publicAccessPrevention` keeps every bucket private. Same tag, a project policy with
   `- condition: {expression: "resource.matchTag('$ORG/c2o-public', 'yes')"}` / `enforce: false` then
   `- enforce: true`, set with `gcloud org-policies set-policy`. Then rerun `setup.sh`.
3. `gcp.resourceLocations` (`in:canada-locations`, set by `setup.sh`) is met: the bucket is in
   `REGION`; the backend bucket and certificates are global resources outside its scope.

Setting these needs the Organization Policy Administrator and Tag Administrator roles on the
organisation. If the owner does not want to relax them, use the fallback below.

**Fallback without a public bucket (designed, not built).** Serve the same `out/` tree from the ground
VM: a compose service `site` (`nginx:alpine`, read-only root, the tree mounted read-only from
`/opt/c2o/deploy/public_site/out`, the headers of `headers.txt` in its config, GET and HEAD only) on
port 8089 of the internal address; firewall `c2o-allow-lb` gains `tcp:8089`; a named port
`site:8089`, a health check `/`, a backend service `c2o-be-site-vm` with Cloud Armor and IAP
**disabled**, and the apex host rule pointing at it instead of the backend bucket. `c2o site push`
would copy the tree with `gcloud compute scp` like `c2o drafts push`. The cost is the catch: the public
site is down whenever the ground VM is stopped (`c2o down`, the class schedule), and it puts a
public, unauthenticated path on the VM that runs mission control.

**Cost** (list prices, Toronto, December 2026, **[verify]**): storage of about 90 MB, under CAD 0.01 a
month; requests, a few cents per hundred thousand; the load balancer is already paid for (same
forwarding rules, no new hourly charge); what grows with visitors is internet egress at about
USD 0.12/GiB plus load-balancer data processing at USD 0.008/GiB. The textbook PDFs are the large
files (about 25 MB each): a hundred downloads a month is about 2.5 GB, roughly CAD 0.45. Cloud CDN
(`SITE_CDN=yes`) lowers egress per GiB for popular files but adds its own cache fill charges.

## Draft books for review

The first drafts of the open space book series (the 17 volumes with `status: draft` in
`books/series.yaml`) can be read and annotated at **`https://app.c2o.live/drafts`** (the old address
`c2o.live/drafts` redirects there). Only the instructors
and the accounts in `DRAFT_REVIEWERS` see the link on the welcome page; everyone else, students
included, gets 403 on every drafts page and file. Each volume page shows the PDF beside a notes panel:
a reviewer gives the printed page number, a kind (correction, question, needs a ruling, style,
other) and the note. Instructors mark notes done or "will not change" and download every note as
CSV from `/drafts`. Notes are kept on the ground VM in `workspace/draft-review/` and survive a new push.

1. **Who may read.** In `c2o.env`, list co-authors and TAs who are not instructors (each needs a
   `@c2o.live` account, like a student), then rerun setup and refresh the ground VM:
   ```bash
   DRAFT_REVIEWERS="gurpreet@c2o.live ta1@c2o.live"
   bash deploy/gcp/setup.sh
   gcloud compute ssh c2o-ground-vm --zone=northamerica-northeast2-a --tunnel-through-iap \
       --command='sudo bash /opt/c2o/deploy/gcp/vm-bootstrap.sh refresh'
   ```
2. **Pack and ship** (on the laptop, after rebuilding any PDF with `sh books/kit/editions.sh ID`):
   ```bash
   python3 books/kit/publish_drafts.py      # -> sim/workspace/drafts (e-book PDF, cover, REVIEW.md per volume)
   c2o drafts push                          # about 230 MB; replaces the drafts on the ground VM
   ```
3. **Check** in a private window signed in as a student: `app.c2o.live` shows no "Drafts for review"
   link and `app.c2o.live/drafts` answers 403. The public site never lists or links a draft volume
   (its build fails if it does).

The zone in step 1 is `ZONE` from `c2o.env`. The files are served by the welcome
page itself (`sim/tools/draft_library.py`), never as a static folder, so a file the catalogue does
not name is never reachable.

**Revisions of published books.** A published volume can carry a revision for review (`revision:` in
`books/series.yaml`; today O1, revision 1, for the iodine thruster). It is built to the volume's own
`pdf/` folder under `*_REVISION1*.pdf` names, so the published PDFs in `design/docs/pdf`, the student
downloads and the public site keep the edition already sent to eCampusOntario. `publish_drafts.py` packs
it with the drafts under the id `O1R1`, in English and French; on `/drafts` its card is marked as a
revision of a published book, and its notes record which language edition a page number refers to.
```bash
python3 books/kit/build_revision.py O1      # EN and FR e-books, about 10 min; refuses any published name
python3 books/kit/publish_drafts.py
c2o update ground                           # once, so the welcome page knows revision entries
c2o drafts push
```

## 12. Costs

List prices in USD from Google's pricing pages, retrieved **2026-10-30**. CAD at an **assumed 1.39**: if
your billing account is in CAD, Google bills its own CAD prices. Month = 730 h. Taxes excluded.
**[verify]** in the Pricing Calculator (region Toronto) before relying on it.

| Item | Unit price (Toronto) | 24/7 | Class schedule¹ |
|---|---|---|---|
| Ground VM e2-standard-2 | $0.0738/h | $53.87 | $2.95 |
| Sim VM e2-standard-2 | $0.0738/h | $53.87 | $2.95 |
| 2 × 30 GB balanced disk | $0.11/GB-month | $6.60 | $6.60 |
| ALB forwarding rules (2, first-5 bundle) | $0.025/h | $18.25 | $18.25 |
| ALB data processing (~30 GiB in+out) | $0.008/GiB | $0.24 | $0.10 |
| Cloud Armor policy + 2 rules² | $5 + $1/rule per month | $7.00 | $7.00 |
| Cloud Armor requests (5 M / 2 M) | $0.75 per M | $3.75 | $1.50 |
| Cloud NAT gateway (2 VMs) | $0.0014/VM-h | $2.04 | $0.11 |
| Cloud NAT IP³ | $0.005/h | $3.65 | $3.65 |
| Internet egress, premium tier (~30 / 10 GiB) | $0.12/GiB after 1 GiB free | $3.48 | $1.08 |
| LB IP address | free while attached to a forwarding rule | $0 | $0 |
| IAP, Cloud Identity Free, Secret Manager (<6 versions), Logging (<50 GiB) | free tier | $0 | $0 |
| Public site: bucket storage, requests, egress (~2 GiB) | see [Public site](#public-site) | ≈ $0.30 | ≈ $0.30 |
| **Total USD** | | **≈ $153** | **≈ $44** |
| **Total CAD (×1.39)** | | **≈ CAD 212** | **≈ CAD 61** |

¹ Both VMs running 40 h/month (e.g. 2 × 3 h classes a week plus prep), stopped otherwise; LB left up.
With `stop.sh --lb` between classes: about **CAD 47**. With the laptop as simulator instead of the sim
VM: subtract about CAD 9 (its hours, disk and NAT share), or about CAD 76 from the 24/7 figure.
² The default rule may also be billed at $1 **[verify]**.
³ Assumes the auto-allocated NAT IP is billed even while no VM uses it **[verify]**.

Biggest levers: stop the VMs (`c2o down`), or let a schedule do it:
`c2o schedule set "Mon-Fri 08:00-18:00"` runs both VMs about 217 h a month, roughly CAD 45 of VM time
instead of CAD 150 around the clock; a schedule for class hours only comes close to the "class
schedule" column. The voice loops VM adds about CAD 13 a month on a class schedule, CAD 25 around the
clock ([Voice loops](#voice-loops)). The schedule does not touch the load balancer: its ~CAD 25/month is the floor while
the site is up, and `c2o down --all` between terms removes most of it (the reserved IP then costs about
CAD 10/month). `c2o status` shows the rate for the state things are in now. An e2-standard-2 for the ground VM is a guess. Check `docker stats` in a real class and resize if
it is idle or saturated (`gcloud compute instances set-machine-type`, VM stopped).

## 13. Teardown

1. Keep anything you want first: a snapshot (`c2o data snapshot`; note that teardown does not delete
   snapshots, so `c2o data prune --keep 0` removes them when you no longer need them), or copy reports and dumps off the VM
   (`gcloud compute scp --tunnel-through-iap c2o-ground-vm:/path . --zone=…`).
2. `bash deploy/gcp/teardown.sh`. Type the project id to confirm. It deletes the VMs **and their
   disks**, the LB, IP, certificate, Armor policy, network, secret and service accounts. The project,
   billing link and Cloud Identity remain.
   *Or*, if the project holds nothing else: `gcloud projects delete c2o-live-prod`. Google keeps it
   recoverable for 30 days, and billing stops at once.
3. Delete the A records at Squarespace (fifteen, including `app`, the tool pages, SpaceCDF and the
   engineering tools, plus `voice` and `voice-turn`, and `www` if you added it). `teardown.sh` also
   deletes the public site's bucket and every file in it.
4. Cloud Identity Free costs nothing, so keep it for next term. To close it, delete the users, then
   remove the subscription in the Admin console under *Billing*.

## 14. Troubleshooting

| Symptom | Check |
|---|---|
| MCS: every command refused, "Sign-in could not be verified (audience-unset)" | `SMO_IAP_AUDIENCES` is empty in `sim/docker/ground.env`: rerun `setup.sh`, then `vm-bootstrap.sh refresh` on the ground VM (Console seats) |
| MCS: "You do not hold the … desk" | Working as designed: claim the desk under *Desk*, or ask the instructor (seat board) |
| Instructor console *Crew* view: "The MCS on the ground is not reachable" | The GSG forwards `/api/seats*` to `SMO_GSG_MCS_URL` (default `127.0.0.1:9090`): is the `mcs` container up? |
| Certificate stays `PROVISIONING`, a domain says `FAILED_NOT_VISIBLE` | `dig +short NAME` must give the LB IP for **every** name on the cert. Remove old Squarespace A/AAAA/CNAME/forwarding on those names. A CAA record on the domain must allow `pki.goog`. After DNS is right, wait up to an hour |
| Browser: *"The server encountered a temporary error"* / 502 / `no healthy upstream` | Backend unhealthy. `gcloud compute backend-services get-health c2o-be-ops --global`. VM stopped or still building (step 8)? On the VM: `compose ps`, then `ss -ltnp \| grep -E '9090\|9091\|8080\|9100'`. Those ports must listen on **10.20.0.10**, not 127.0.0.1 (see the `--env-file` note below) |
| Ports listen on 127.0.0.1 only | Compose was started without `--env-file docker/ground.env`. `SMO_PUBLISH_ADDR` is read for the `ports:` lines only from the shell or `--env-file`, not from `env_file:`. Use `vm-bootstrap.sh refresh` |
| IAP: *"You don't have access"* | User not in the right group (sim = instructors only), group change still propagating (minutes), or the browser is signed into another Google account: use a private window |
| IAP error mentioning `org_internal` / external users | Expected for non-`@c2o.live` accounts. If it hits `@c2o.live` users, the project isn't under the c2o.live organisation (step 4) |
| `setup.sh`: IAP enable fails asking for an OAuth client / consent screen | **[verify]** case: the script relies on `--iap=enabled` without a client ID falling back to the Google-managed client. Enable IAP once in the console instead: *Security → Identity-Aware Proxy*, toggle the three backends, accept the Google-managed client. Then rerun `setup.sh` |
| Instructor console: 403 `host not allowed` | `SMO_GSG_ALLOWED_ORIGINS` in ground.env must be `https://sim.c2o.live` |
| link-status `DOWN`, agent logs `status=401` | Session/secret differ (a laptop with an old `session.env` after rotation) or a clock is > 120 s off |
| Agent: `refusing plaintext ws://` | The URL must be `wss://link.c2o.live/link` (laptop) or `ws://10.20.0.10:9100/link` (sim VM): private **IP literal** only |
| Agent: `config-mismatch` (4409) | Different commits on the two sides: update both (step 11) |
| Agent: HTTP 429 | Cloud Armor banned that IP for 10 min after > `LINK_RATE_PER_MIN` upgrades a minute. Wait, or raise it in `c2o.env` and rerun `setup.sh` |
| Link flaps, GSG logs `link_superseded` over and over | **Two simulators** are connected (laptop and sim VM). Stop one (step 9) |
| Students get 429 in class | A class behind one campus NAT IP shares `UI_RATE_PER_MIN`. Raise it and rerun `setup.sh` |
| Sim VM log: `waiting for the ground VM to create the link credentials` | The ground VM hasn't booted yet or can't write the secret: check its bootstrap log |
| Bootstrap: `deploy/gcp/env/… missing` | `deploy/gcp/` isn't pushed to `REPO_URL`@`REPO_REF` yet |
| `gcloud compute ssh` fails | Add `--troubleshoot`. Firewall `c2o-allow-iap-ssh` must exist; you need *IAP-secured Tunnel User* and OS Login rights (Owner has both) **[verify]** |
| MCS burn-plan card or classic map shows no planner data | The MCS now proxies the planner under its own origin (`/planner/api/...`, read-only), so this works behind the load balancer and IAP. If it still fails, check that the ground VM's MCS can reach the planner on `127.0.0.1:9091` (`docker compose logs mcs`). `SMO_PLANNER_PUBLIC_URL` overrides the address given to the browser |
| Changing the certificate's names (e.g. `INCLUDE_APEX`) | Managed certs are immutable. `gcloud compute ssl-certificates create c2o-cert-2 --global --domains=…`, then `gcloud compute target-https-proxies update c2o-https-proxy --global --ssl-certificates=c2o-cert-2`. Once it is ACTIVE, delete the old one (`gcloud compute ssl-certificates delete c2o-cert --global`) and set `CERT="$PREFIX-cert-2"` in `common.sh` so `setup.sh` keeps using it |
| Org-policy error adding a Gmail account to IAM | Intended (domain-restricted sharing). Use `@c2o.live` accounts |
| `c2o users …`: "needs a sign-in with admin rights" | Run `c2o users login` and sign in as `admin@c2o.live`. In Cloud Shell too: its built-in credentials lack the Admin SDK scopes |
| `c2o users …`: "Admin SDK API is not enabled" | Rerun `setup.sh` (it enables `admin.googleapis.com`), wait a minute |
| Admin page: every change refused, "audience-unset" | Rerun `setup.sh` (it writes `c2o-iap-audience-portal`), then `vm-bootstrap.sh refresh` on the ground VM |
| Admin page: "This page is out of date" | The welcome page restarted or the batch key changed: reload the page |
| `c2o users import`: "signature does not match" | The file was edited, or comes from another deployment: prepare the batch again on the admin page |
| VMs do not start for a slot | `c2o schedule show`: is the slot a draft? paused? the controller's last report and warnings; Cloud Run logs of `c2o-controller` in Logging; `c2o schedule tick` |
| Signed-in hosts show Google's own 502/503 text while asleep | The custom error policy does not cover it ([Timetable controller](#timetable-controller), [verify]); tell the owner, the URL-map fallback is designed |
| `c2o schedule`: VMs never start or stop | The Compute Engine service agent needs *Compute Instance Admin (v1)*: rerun `setup.sh` (or `c2o schedule set` again). Check the schedule's audit logs (Logging, resource *VM instance*, `compute.instances.start`) |

---

## What was checked offline and what was not

Checked on 2026-10-30 in a container with gcloud 570.0.0, Docker Compose v5.6.1 (no daemon) and
ShellCheck 0.11.0, **without any Google Cloud credentials**:

- **Every gcloud command group and flag** used in the scripts was checked against
  `gcloud <group> <command> --help`, mechanically (184 command/flag pairs; a planted bad flag was
  caught). Enumerated values were also checked: `rate-based-ban`, `throttle`, `deny-429`, `ip`, `MODERN`,
  TLS `1.2`, `EXTERNAL_MANAGED`, `--condition=None`, the `--iap=enabled` syntax and the IAP
  `--resource-type=backend-services` binding. The help text confirms that the backend `--timeout` caps a
  WebSocket's lifetime.
- `bash -n` and `shellcheck -x` are clean on all scripts.
- **Dry runs against a gcloud stub:** `setup.sh` from empty, then again with everything present
  (second run creates nothing); `start.sh --sim=laptop`, `stop.sh --lb`, `rotate-link-secret.sh`,
  `teardown.sh` (with and without confirmation). The generated URL map and redirect map YAML parse as
  intended.
- **`vm-bootstrap.sh` against stubbed metadata and Secret Manager:** the ground VM creates the first
  version, the sim VM reads the same pair, rotate adds a version, and rotate is refused on the sim VM.
  Env files are written mode 600.
- **`docker compose config`** with the rendered cloud env files: `--profile ground` publishes 9090,
  9091, 8080, 9100 and the tools 8092-8095 on 10.20.0.10, and `SMO_GSG_ALLOWED_ORIGINS=https://sim.c2o.live`.
  `--profile space` gives the agent `SMO_LINK_URL=ws://10.20.0.10:9100/link`. `--profile local-demo`
  also validates.
- **SpaceCDF online (2026-11-02):** `design/Dockerfile.web` built and run in Docker: the built frontend
  is served by the backend, unknown paths fall back to the app, `/api/whoami` reads the IAP header
  and pre-fills the name, a study survived a container restart on the `/data` volume, and the health
  check passes. The setup dry run creates the `design` backend, IAP grants, the AI-key secret and
  the seven-name tool certificate.
- **Tool pages (2026-11-01):** the whole stack (`local-demo` plus `rf`) built and run in Docker. All
  eleven pages answered 200; the MCS kept its telemetry with the RF bridge as a tap (behind the bridge it
  lost the LEOP beacon telemetry, hence the tap); a scenario saved in the generator appeared in the
  simulator after a restart; the ADCS viewer ran a simulation. `setup.sh` was dry-run against a gcloud
  stub for the new backends, IAP grants, URL map and second certificate.
- The agent's plaintext rule (`smo_link/channel.py host_is_private`) was exercised directly:
  `ws://10.20.0.10:9100/link` is accepted; `ws://link.c2o.live/link` and `ws://<public IP>` are refused;
  `wss://…` is accepted.

- **Welcome page (2026-11-02):** `sim/tools/portal.py` run against stub services (some up, some
  down); EN/FR, light/dark, 1440 and 390 px screenshots, axe clean. `setup.sh` dry run: the apex
  host rule routes to `c2o-be-portal` (named port `portal:8090`, health check `/healthz`, IAP for
  students + instructors); with `INCLUDE_APEX=no` the URL map has no apex rule and no portal
  matcher. `teardown.sh` deletes the portal back end, health check and the probe firewall rule.

- **`c2o` (2026-11-02):** `sim/tests/test_content/test_gcp_admin_cli.py` runs it against stub
  `gcloud`, `curl` and `ssh`: status and its cost line, schedule parsing and the resource-policy and
  IAM calls, `data clean` (confirmation, the `vm-bootstrap.sh clean` action, snapshot first),
  `data prune`, users add/remove/suspend/reset/role/import (dry run and apply), bare names, no
  password or token in any process's arguments, the missing or expired sign-in message. The main
  paths also ran under a real **bash 3.2.57** (the macOS version), which caught a bash 3.2 bug in
  `common.sh` (a failing `command gcloud … || …` ended the script; it now calls gcloud by path).
  `vm-bootstrap.sh clean` / `sizes` ran against a stub docker: right volumes and containers per
  role, no pulls or builds, the in-container delete keeps directories and other files.
  ShellCheck clean at `-S warning`.

- **Voice loops (2026-11-02):** the MCS token service and the `/voice` panel ran against a real
  **livekit-server v1.13.10** (built from source; dev mode, loopback). In two Chromium browsers with
  fake microphones, a Flight Director talking on the FD loop was shown as the active speaker
  ("Flight Director · name") in a Power & Thermal console monitoring it. The student never received
  the Instructor/SIM loop. Repeat it with
  `SMO_E2E=1 LIVEKIT_SERVER_BIN=<livekit-server> python3 -m pytest sim/tests/test_mcs/test_voice_livekit_e2e.py`.
  `voice-bootstrap.sh` rendered its config against stub metadata and Secret
  Manager, and that `livekit.yaml` was loaded by the same server binary. Not checked: Caddy's
  certificates and TURN/TLS on the real VM, and a class-sized load **[verify]**.

- **Public site (2026-12-06):** `deploy/public_site/tests` build the real site (68 pages per language,
  about 90 MB) and check the audit, the exclusions, the manifest, both languages, every link and the
  bucket-like local server; `check_site.py` ran axe-core 4.14 on home, a tool page, the mission page
  and a step page (and docs, books, accounts) in light and dark, EN and FR, 1280 and 375 px: no
  violations, no console or CSP errors, nothing wider than 375 px. `setup.sh`, `teardown.sh` and
  `c2o site push|down` ran against a stub gcloud (`test_deploy_site.py`). Not checked: the bucket, the
  org-policy exception, the backend bucket's headers and IAP's access-denied page in a real project
  **[verify]**.

- **Class registry and timetable controller (2026-12-11):** `sim/tests/test_registry` (104 tests):
  the registry API (identity, every instructor route refused to a student, CSRF and origin, the
  signed-header rule, role and team editors, prepared sets, timetable editing, copy, overlap, drafts,
  WP1 import, `/now` gating, extend and session flags), class lists (CSV and XLSX, English and French
  headers, Windows-1252, accents, duplicates, numbered accounts, size and zip-bomb limits), timetable
  arithmetic across 14 March 2027 and the two no-class Mondays (against the time-zone database and
  the built-in rule), the controller with a fake clock, the Cloud Run function and the slot agent
  with fake Google and simulator calls, `c2o users import` with a batch (signature, no password on
  screen or command line, slips, class sync) and `c2o up/down/schedule` against stub gcloud and curl,
  and `setup.sh`/`teardown.sh` dry runs (function, role, job, IAM condition, URL-map error policy).
  Not checked: the function deploy, Scheduler's OIDC call, the custom error policy on a real load
  balancer, the Policy API, `gcloud storage` from the ground VM's containers through the metadata
  server **[verify]**.

**Not checked (needs a real project):** anything that calls Google: API enablement, resource creation,
IAP with the Google-managed client, WebSockets through IAP and the 3600 s reconnect, health-check
results, the certificate, Secret Manager from the VM, instance schedules firing, the Admin SDK
with gcloud's sign-in client, script transfer over `gcloud compute ssh` stdin, the Docker image build and first-boot time on
Debian 12, the Cloud Identity / Admin console / Squarespace click paths, and prices. All are marked
**[verify]**, or covered by the smoke test in step 10.

- **Wake page** (2026-12-13): the function's page, sign-in header check, origin check and
  override logic are tested offline with a locally signed header
  (`sim/tests/test_registry/test_controller_function.py`). Not checked on Google Cloud: the
  serverless network endpoint group, IAP in front of the function (IAP's service agent as
  invoker), the `/wake` path rule, and the `^;^` form of `--set-env-vars`.
