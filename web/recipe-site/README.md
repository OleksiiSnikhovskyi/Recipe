# Recipe private website

Canonical UI source: `Recipe/web/recipe-site/`. Offline data exporter:
`Recipe/scripts/export_recipe_site.py`. Hosted by the Sites plugin; source pushes
use its native helper and owner-private deployment. No browser-side credentials,
raw transcripts, database paths or live database connection.

The catalogue is a dated snapshot. Favourites and text-size settings persist only
in the visitor's browser. A full source review of all recipes is still pending;
existing incomplete-recipe notices are retained. Author means the recorded
YouTube channel. Unknown channels are omitted, never invented.

Run the exporter using a reviewed snapshot, matching final-renders manifest and
print overrides. Exported data/images remain in the private Sites repository;
they are not committed to the main Recipe GitHub repository. New source recipes
need a new export and reviewed publication; no unattended updater was activated.

QA: `node tests/recipe_site.browser.mjs <dist> <absolute-evidence-prefix>` uses an
already-installed Google Chrome, ephemeral loopback server and disposable profile.
The server/browser are stopped after checks. It verifies the `/recipe/` base path,
search, categories, favourites, font size, modal, pagination and mobile layout.

`www.csc.ua/recipe` is not a Sites custom hostname: custom-domain attachment works
at hostname level. Exact-path self-hosting needs an approved HTTPS route and
server-side identity/access integration. A redirect to the private Sites URL is
an alternative entry point; the browser then shows the Sites URL. Neither DNS nor
production Caddy configuration was changed by creating this Site.
