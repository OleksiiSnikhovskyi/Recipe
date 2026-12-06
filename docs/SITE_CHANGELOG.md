# Recipe website — cumulative revision log

Family: RECIPE-WEBSITE. Current revision: R001, 2026-12-06 Europe/Kyiv / UTC.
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
