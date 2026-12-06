# www.csc.ua/recipe — free email-code access

Owner decision, 2026-12-06: keep the address on the owner's server. Registration
is open to **anyone with a verified email**, superseding the initial friends-only
and password-login proposals. There is no website password, invitation list,
subscription or new paid provider. The separate native Sites R001 retains its
existing private sharing settings.

A visitor enters email, receives a six-digit code, then enters the code. A UUID
account is created only after successful verification. The code expires after ten
minutes, has five attempts, is single-use and is invalidated by a replacement.
Only its keyed HMAC is stored; neither code nor SMTP password enters application
logs or HTTP responses. SMTP uses the existing CSC mail server, authenticated TLS
on127.0.0.1:465 with verified peer mail.csc.ua. Runtime configuration and OTP key
are protected files outside the source and package.

Limits:60 seconds between requests,5 per email/hour,20 per client/hour,500 total
per hour; verification60 per client/hour. Cookies are Secure/HttpOnly/SameSite=Strict
and scoped to /recipe/. Opaque hashed sessions reuse the reviewed IMS pattern,
with30-minute idle and8-hour absolute expiry. Auth state is separate SQLite;
the recipe database is never connected. This unpaid collection does not replace
Entra or shared CSC billing identity for commercial services.

All recipe HTML/JSON/JS/CSS/photos use one authenticated gate. Only the login form
and its limited assets are public. The installer keeps existing Caddy blocks,
adds the exact www.csc.ua /recipe boundary, and binds Gunicorn to loopback8138.

## Installation on Markiz

The reviewed command is:

```bash
sudo bash /mnt/raid0/NA10/Recipe/output/domain-entry-20261206/install.sh
```

The local terminal asks for an **existing CSC sending mailbox**, its SMTP password,
and an email for the delivery/login check. These are entered locally, never in
chat. No mailbox is created automatically. SMTP TLS/authentication is checked
before creating the service. The installer then sends a requested login code;
enter that code locally to verify actual delivery, catalogue access and logout.
Website visitors need only their own email and the code, never SMTP credentials.

The agent cannot run sudo without a local owner action. Until installation passes,
www.csc.ua/recipe is not claimed live and real mail delivery is not claimed tested.

Integrity gates: installer/package/current-config SHA256, hash-locked offline
wheels, full manifest, archive path checks, unoccupied targets/port, matching live
Caddy JSON and files. Root-only backups preserve config/imports/API before changes.
Full validation precedes activation; trusted HTTPS,940 recipes, anonymous denial,
login/logout and unchanged existing services must pass. Rollback refuses to
clobber concurrent edits. Failed first installs need inspection of the private
result.json, not a blind rerun. Previous password package R002 is superseded.

To revoke an existing email account, run locally:

```bash
sudo recipe-site-user disable-user reader@example.com
```

This takes a consistent SQLite backup first and revokes sessions. Nextcloud
permissions remain separate; email verification does not grant access to private
Nextcloud PDF folders. Runtime email delivery is transactional, requested by the
visitor. Agent tests use only local fake SMTP and do not send external mail.

The root N10 checkout is occupied by another session. Its gitlink, execution-log
entry and port8138 reservation remain private pending handoff; mark ACTIVE only
after successful live acceptance.
