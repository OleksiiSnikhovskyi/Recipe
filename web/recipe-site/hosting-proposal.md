# Optional www.csc.ua/recipe entry point — NOT APPLIED

Requested audience: owner and specifically admitted friends. The completed Site
uses Sites authentication and an owner-private access policy. External viewers
can be added by the owner through Site sharing; no visitors were invited by an agent.

Observed 2026-12-06 UTC: www.csc.ua resolves to 46.30.166.72, but HTTPS ends with
a TLS alert; csc.ua returns 301 to https://csc-ua.tech/. No DNS, certificates or
production Caddy configuration were changed.

Sites custom-domain attachment takes a hostname, not a /recipe path. The static
application itself was browser-tested under /recipe/ and uses relative assets.
Two hosting choices are distinct:

1. Add a /recipe entry point that redirects to the private Sites URL. The browser
   then shows the Sites URL; Sites keeps authentication and access enforcement.
2. Keep www.csc.ua/recipe in the address bar by hosting the static export on the
   existing server. This requires server-side access enforcement before serving
   HTML, JSON and image assets, using the existing approved identity integration.
   An unprotected static file_server or a URL known only to friends is insufficient.
   Do not assume a reverse proxy to the private Sites origin preserves its login.

The adjacent Caddy example implements choice 1 only. It must be reconciled with
the actual active Caddy configuration, reviewed and explicitly approved before
installation/reload. Preserve the current main-site routes and take a config
backup first. It does not change the private Site's audience.
