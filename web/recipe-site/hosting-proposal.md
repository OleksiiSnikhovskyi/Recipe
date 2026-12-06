# Selected private www.csc.ua/recipe deployment — awaiting owner root install

Owner decision2026-12-06: keep www.csc.ua/recipe in the address bar and provide a
separate protected login. The redirect alternative below was NOT selected.
Prepared implementation: deployment/private-site/README.md. All recipe HTML,
JSON and images share the application auth gate. Installer and offline package
are tested; Linux sudo requires a local owner action before live activation.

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

The adjacent old redirect example is superseded and intentionally non-deployable.
The current route is deployment/private-site/www-recipe.caddy. The owner already
authorized deployment; the remaining blocker is OS privilege, not another request
for deployment approval. Existing Sites audience and main-site routes are preserved.
