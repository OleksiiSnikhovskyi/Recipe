# Recipe website — cumulative revision log

Family: RECIPE-WEBSITE. Current published revision: R001 (Sites). R002 self-hosted candidate prepared,
2026-12-06 Europe/Kyiv / UTC; activation awaits local owner sudo.
Status: published, owner-private; owner design acceptance not yet recorded.
Working source: web/recipe-site/ plus scripts/export_recipe_site.py.
Live URL: https://csc-recipes-library.azurefloat5.chatgpt.site
Site ID: appgprj_6b1526241a288191b4779aebcb9e38d1.

## R001 — private recipe catalogue

Baseline: the R007 reviewed print export snapshot and print-only titles/descriptions;
940 recipes, 8 populated categories. Raw source, transcripts, DB paths and runtime
credentials are excluded. No source recipe fields or PDFs changed in this revision.
Full source verification remains 50 written lists; 890 are still pending. Existing
incomplete-recipe notices and all saved ingredient names/instructions are retained.
Author means the recorded YouTube channel; missing channels are never invented.

Features: Ukrainian title/ingredient/channel search, category filters, alphabetic
or newest ordering, browser-local favourites, readable recipe dialog with component
headings and inline ingredient notes, font-size control, PDF/video links and browser
printing. The collection contains 736 photo occurrences / 731 generated WebP assets.
All existing individual PDF links remain; six unlinked recipes offer browser printing.
Category-book links open their existing Nextcloud folders and retain Nextcloud's
own access requirements. Sites access does not grant a Nextcloud account permission.

Privacy: new Site created private; owner-only custom policy verified with one
account and no groups/external visitors before deployment. User explicitly requested
private access for owner and selected friends. External viewer invites are available;
no friends were invited and no public/link-wide policy was enabled. Native Sites
authentication protects the static catalogue. No app-side credentials or custom
identity stack. Automatic catalogue refresh was not requested or activated.

Checks: browser QA in installed Chrome at 1440 px and 390 px, including large fonts;
search by ingredient, empty results, categories, favourites and persistence, pagination,
modal/Escape, deep links and relative assets under /recipe/. No browser exceptions or
horizontal overflow; mobile menu corrected after visual inspection. Static data check
covers 940 unique IDs, category counts, asset existence, HTTPS links, allowed source fields
and 8 normalizer cases. Source comparison covers all 940 ingredient names and genuine step
instructions. Python suite 63 passed / 1 optional-book module skipped. Exporter compilation,
JS syntax and git whitespace checks passed. No deployed-browser login or friend
invitation flow was tested; native terminal deployment result confirms publication.

Local delegation: Miledy CPU qwen3-coder:30b, 98 prompt + 266 completion = 364 tokens.
KEPT: search normalizer after 8 independent cases. DISCARDED: two wrong model-suggested
punctuation/apostrophe expectations. No percent saving claimed, no other models,
GPU drivers, defaults or services changed. Markiz exported images/data and tested UI;
primary agent handled source security, Sites operations and final verification.

Deployment: native Sites private publication succeeded. Source helper pushed commit
882ff35a6f1e873a9354d1708c9481b14566ba0a; source commit has Agent: Codex trailer.
Version/deployment IDs and native result: output/sites/publication-20261206.json.
Archive: output/sites/recipe-site-v001.tar.gz, SHA256 **477c68b3b391a52336acbfd08d015b20fbf3d827d5d0f78d304678a34c3e5566**.
Hashes: output/sites/release-artifacts-20261206.json. Earlier print editions unchanged.

Requested custom entry www.csc.ua/recipe remains UNAPPLIED. DNS resolves to 46.30.166.72;
HTTPS currently returns a TLS alert; csc.ua redirects 301 to csc-ua.tech. Sites custom
hosting accepts a hostname rather than a path. The application itself is prefix-aware.
web/recipe-site/hosting-proposal.md and recipe-entry.caddy.example describe an optional
redirect entry point, parsed with caddy adapt. Its address bar changes to the Sites
origin, which retains authentication. Keeping the exact address requires separately
reviewed server-side access enforcement. No DNS, TLS, Caddy reload or existing main
website deployment performed. Source Git initial network resolution failure was
resolved through the approved escalated network route; same Site ID reused.

Root N10 handoff/gitlink remains pending because another session's GBEF branch and
PORT_REGISTRY edit occupy the root checkout. Private append draft retained in output/sites/.

## R002 — exact www.csc.ua/recipe address with private login (prepared)

2026-12-06 UTC / Europe/Kyiv. Status: READY_OWNER_ROOT_INSTALL, not live.
Owner explicitly authorized deployment and selected keeping www.csc.ua/recipe
in the browser, rather than redirecting to Sites. No further deployment approval
is required. OS sudo requires a local password, unavailable to the agent.

Baseline: unchanged R001 Site source 882ff35a6f1e873a9354d1708c9481b14566ba0a
and its R007 catalogue, 940 recipes. The existing Sites publication remains private
and available. No recipe DB content, print files or Sites access policy changed.

Prepared an authenticated read-only server for the unpaid personal collection,
following the approved TOR12_IMS login implementation. Security primitives copied
byte-for-byte (provenance in private receipt), Argon2 passwords, hashed opaque
sessions, 30 minute idle  / 8 hour absolute expiry, account/IP limits, Secure/HttpOnly/
Strict cookies scoped to /recipe/, same-origin JSON checks, revocation and separate
immutable account IDs. No public registration, recovery, browser account admin or
billing integration. The paid-service Entra boundary is unchanged. Local CLI owner
administration takes a consistent SQLite backup before each account change.

Every HTML/JS/CSS/JSON/photo request is gated by the same app. No public static
alias bypass. Login form and limited login assets alone are anonymous. Authenticated
responses use no-store and a restrictive CSP. Bind 127.0.0.1:8138 only, isolated
venv, unprivileged service account and constrained systemd unit. Credentials are
entered in the local terminal, never command arguments/files/logs/chat. The initial
owner account is not pre-created and no password was generated or disclosed.

Root installer is integrity-bound and downloads nothing:12 offline wheels with
exact hashes, complete package manifest and archive path checks. It refuses stale
active-config SHA, file/API drift, occupied targets/port or missing running Caddy
environment. Root-only backups preserve original config/imports and API snapshot.
Full validation precedes persistent changes; candidate/installed JSON must agree.
It verifies trusted HTTPS, anonymous denial, owner login/catalog/logout, unchanged
existing services/imports, and rolls back only when concurrent edits are absent.
Full privileged validation/ACME/service activation has not yet run.

Verification: 82 Python tests passed, 1 optional book module skipped (19 focused
private-auth/installer tests). Real Chrome over disposable TLS: login, wrong-password
rejection, 940 records, ingredient search, logout, HttpOnly cookie and unchanged
/recipe/ address, mobile 390 px. Actual Caddy 2.6.2→Gunicorn 27.0.1→Flask 3.1.3 stack:
JSON/media denial, spoofed identity rejection, proxy-overwritten client IP,
authenticated catalogue/photo access and cookie revocation. Production untouched.
The case-boundary probe found ordinary Caddy path matching is case-insensitive;
a named path_regexp now enforces exact case/boundaries, and all 6 probes passed.
Unit syntax verified with a staged executable; final executable and Caddy full
configuration are checked by the root installer. No live HTTPS acceptance claimed.

Local delegation: Miledy CPU qwen3-coder:30b, 58 prompt + 119 completion = 177 tokens;
KEPT six isolated boundary test cases after contract and actual-proxy checks.
Architecture, auth, privileged operations and final checks remained primary-agent
work. No model/default/driver/service changed and no savings percentage claimed.

Artifacts: output/domain-entry-20261206/deployment-ready.json, verification-summary.json,
release-artifacts.json and release-r002-final/package-receipt.json. Final root input:
output/domain-entry-20261206/release-r002-final/recipe-private-site.tar.gz;
SHA256 **5dfa3b7d1d513a2cb6a0786e45255eb6d3c795269454859a7e119b313ba3af69**.
One reviewed local command: sudo bash /mnt/raid0/NA10/Recipe/output/domain-entry-20261206/install.sh.
The wrapper pins installer/package/current-Caddy checksums. Earlier candidate
packages are private intermediate builds, not additional delivered revisions.

Native Sites R001 and old approved print exports remain unchanged. Root N10
IMPORT_LOG/port-registry/gitlink update remains pending on the other session's
occupied checkout; private handoff drafts retain the required information.


## R003 — free open email-code registration, 2026-12-06, Codex

Baseline: R002 source main b8d2ed89f4ae390110feea576559c769ba56d723, never
installed. Native Sites R001 remains published and unchanged. Owner explicitly
changed registration to anyone with verified email; password/friends-only R002
is superseded, with originals preserved in Git and private release artifacts.

Replaced username/password setup and UI with email → six-digit emailed code →
automatic UUID account/session. Added authenticated CSC SMTP over verified TLS,
keyed code hashes,10-minute expiry,5attempts, single-use/replacement invalidation,
request/verification limits. All catalogue/assets remain gated; secure opaque
sessions, expiry, revocation, backup-before-admin-change and CSRF remain. Removed
unused Argon2 dependency/copied password module and its scoped whitespace rule.
No billing, recipe content, print files, Sites audience or live service changed.

Verification:85 Python passed,1 optional module skipped;22 focused auth/installer/
SMTP cases. Real Chrome over disposable TLS/mobile390px: new email registration,
wrong code rejection,940records/search/logout/HttpOnly/path preservation. Actual
local Caddy→Gunicorn:6URL boundaries,anonymous media denial,spoof rejection,
proxy IP overwrite and session revocation. Actual fake SMTP TLS/AUTH/message
exchange passed; untrusted certificate/wrong TLS peer rejected. Tests sent no
external emails. Clean offline venv installation from11 hash-locked wheels and
packaged application login/catalogue smoke passed;767archive files verified.

Root installer prompts locally for an existing CSC SMTP account and verification
recipient, validates SMTP before provisioning, then checks real delivery/code/
catalogue/logout before success. Credentials/code never appear in argv or logs.
SMTP configuration and OTP key live only in mode600 runtime files. The root entry
command now pins R003 and refuses changed installer/package/current Caddy hashes.
Its backup/config-drift/rollback safeguards remain. Actual root install/live TLS/
real delivery remain OPEN: sudo requires a local owner action. No live success
claimed. No website password or SMTP password was generated for the owner.

Local delegation: Miledy CPU qwen3:14b,114prompt+94completion=208tokens, KEPT the
reviewed email field label; remaining wording candidates reviewed and integrated
with specific UI actions. Architecture/security/deployment stayed with Codex.
Receipts: output/email-code-20261206/{model-review,verification-summary,browser,
proxy-acceptance,deployment-ready}.json and release-r003/package-receipt.json.
Package SHA256:e483152d6cb5f990be2bd528761533289b8c0c1e4efdb6db702dc07d3654ec3f.
Installer SHA256:274d9bfc4ade3f63808a6f97ce3d359df2b39a12beea09abe2a86de5648724b0.
One local command: sudo bash /mnt/raid0/NA10/Recipe/output/domain-entry-20261206/install.sh.
N10 checkout remains occupied; root IMPORT_LOG/lesson/port/gitlink handoff is
preserved privately for its owning session.
