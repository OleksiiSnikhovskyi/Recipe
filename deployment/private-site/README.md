# Private www.csc.ua/recipe deployment

The owner selected self-hosting with the address retained, rather than a redirect
to Sites (2026-12-06). This is an unpaid personal collection, not a commercial CSC
identity or billing service. The login follows the existing NA10 operating-note
instruction to reuse TOR12_IMS authentication: identical Argon2 primitives, opaque
tokens stored by hash, idle/absolute expiry, account locks and revocation. It does
not replace Microsoft Entra for commercial products. No public registration or
password recovery endpoint is provided; account administration is local only.

Source: `server/private_site/`. The copied security.py is byte-identical to
`EU4Reconstruction/TOR12_IMS/app/security.py`; provenance SHA is recorded in the
private release receipt. Auth data is a separate protected SQLite database; the
recipe catalogue is a reviewed, read-only export. Recipe DB is never connected.

The prepared first-install package and the single root command are recorded in
`output/domain-entry-20261206/deployment-ready.json`. Run on **Markiz**:

```bash
sudo bash /mnt/raid0/NA10/Recipe/output/domain-entry-20261206/install.sh
```

The local terminal asks for sudo, then a recipe-owner username and a password
(12–256 characters), with confirmation. No passwords are placed in command
arguments, files, source or logs. The agent has no passwordless sudo, so deployment
is not active until the owner runs this command successfully.

Installer gates: exact package and active-config SHA256; first-install targets must
be absent; expected loopback port free; live Caddy JSON must match its file with
the **running service environment**. No referenced secrets are printed. Full Caddy
file/imports/API snapshot are backed up in root-only `/var/backups/recipe-site-*`.
The full candidate is validated before changing the persistent configuration.

Installation is offline from hash-locked wheels into an isolated venv, with an
unprivileged service account and a loopback-only Gunicorn listener on8138. Only
`www.csc.ua` is added. All /recipe bytes pass through the authenticated app;
neither JSON nor media has a public file_server alias. Existing site blocks/imports
are retained. Caddy obtains trusted HTTPS using the existing DNS record.

Before success, the installer checks anonymous denial, owner login,940recipes,
logout revocation, unchanged company/apex/Nextcloud responses and other imports.
On failure it restores the prior configuration only when no concurrent operator
change is detected. Otherwise it leaves a manual-reconciliation receipt rather
than overwrite another deployment. New account state is preserved, not deleted.
Do not blindly rerun a failed first install: inspect its private result.json.

After a successful install, add/reset a friend or revoke access locally:

```bash
sudo recipe-site-user set-user friend1
sudo recipe-site-user disable-user friend1
```

Account changes first take a consistent SQLite backup. Password reset and account
disable revoke existing sessions. Cookies are Secure/HttpOnly/SameSite=Strict and
limited to /recipe/; idle limit30minutes, absolute limit8hours. Existing Sites
viewer permissions do not automatically create local accounts, and Nextcloud
folder permissions remain separate. No messages or invitations are sent.

The registry row for127.0.0.1:8138 and N10 handoff are staged privately because
the root checkout is occupied by another session. Record the port ACTIVE only
after live acceptance passes. The Sites edition remains available independently.
