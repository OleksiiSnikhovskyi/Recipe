# Recipe print library — cumulative change log

Document family: `RECIPE-PRINT-LIBRARY`. Current revision: **R007**, 2026-12-06 UTC
(2026-12-06 Europe/Kyiv). Status: published under the owner's implementation and
category-book instructions; final edition not separately owner-reviewed.
Working source: canonical `recipe_db` rows plus print-only overrides and local
book generator. Current receipts: `output/category-books-20261206-R007/`.
Current individual PDFs: `final-renders.json` and `Recipe-print-R007.zip` (940 PDFs).
Current category books: `books/books-manifest.json`; eight books with integrated
contents, eight separate contents, plus CSV indexes and print instructions in
`Книги рецептів — R007.zip`. All 934 existing individual destinations/URLs retained;
six unlinked individual pairs remain local and are included in the category books.
Owned folder: https://nextcloud.csc-ua.tech/index.php/apps/files/?dir=/Documents/Recipe
Previous editions, including R006 and the owner-shown R005, remain unchanged locally.

## R001 — readable print and source-checked newest ingredients

Baseline: read-only snapshot of all 935 `recipes` rows, newest first,
`output/readability-20261201/recipes-baseline.json`, SHA-256
`66dbad96b7b9d5fd756b7f8b9a63a21fa4d62f2de72af9eabffb1db99326f1dd`. Original 1,730 distinct local document paths
(935 records shared some paths) are preserved in the verified
`original-documents.tar.gz`, SHA-256 `183323ab51e2a0a7a05b5864eb81af9491ca165b076e77080cca1b1ab856c1fb`;
per-file hashes: `original-documents-manifest.json`. Full database backup
`recipe-db-before.dump`, SHA-256 `9037a73957031a1796986a33b54d397375381ad917521dcc4f9780b383debefb`, checked with
`pg_restore --list`. Private artifacts stay outside Git.

Changes requested by the owner: A4, body and ingredient text 16 pt, smaller
service text 14 pt, photo width 5.4 → 4.05 inches (25% reduction).
Two ingredient columns give the name enough room at 16 pt. Owner feedback
implemented: one heading for «Тісто», each «Начинка», «Крем» etc., followed
by its ingredients; component names no longer repeat under each ingredient.
The optional `component` field is separate from preparation `notes`.

Parser corrections: preserve separate repeated ingredient amounts, even
identical amounts; do not overwrite a translated Ukrainian title with the
original East Asian/Latin-only title. Preserve the original in
`source.original_title`. No runtime service or workflow was restarted.

Ingredient corrections are prepared for IDs 1026–1022 only, checked by Codex
against authors' original descriptions fetched in one official YouTube API
request. Counts before → after: 1026 12→16; 1025 14→17; 1024 13→19;
1023 11→13; 1022 17→20. Restored sugar portions and other separate quantities
for cakes, fillings, cream and glaze. ID1024 explicitly says two poppy cakes
with quantities per ONE cake. ID1022 has no cooking method/temperature/time
in its description; the prepared print removes unsupported instructions and
points to the source video. These checks do not verify every cooking step
of all five recipes or the video recordings themselves.

Sources and exact evidence spans: private `youtube-sources.json`, SHA-256
`7658b2645e0e89cb7900f44580052cc4e14f66b397aacf8fd49a167768096cd8`; current reviewed patches:
`reviewed-patches.json`, SHA-256 `77f1c599fa066129ad2b34d35c374291c24d07ec319c729edd04e720134ffdb0`.
Source URLs: https://www.youtube.com/watch?v=SRzyZxuEcC8 ,
https://www.youtube.com/watch?v=R4vOLsQeigs ,
https://www.youtube.com/watch?v=hh1cRdbkx5Q ,
https://www.youtube.com/watch?v=6ELpOa7icWA ,
https://www.youtube.com/watch?v=OM2mkvaHmjo .

Artifacts, all under `output/readability-20261201/`:

| Artifact | SHA-256 |
| --- | --- |
| `Recipe-print-R001.zip` — 935 PDFs and audit CSV | `3120e409f55efd6bc2cf2041d8ea3489215b5668797ec7d3069243a6c397f93c` |
| `Recipe-newest-five-R001.zip` — five revised PDFs | `02225fa010eb519caa61a9f6f7772ac3adf5a54dfc2c61db072a92e09317c3f8` |
| `current-renders.json` — per-file DOCX/PDF hashes | `b6ab8ba1d8553b1bfec4739df263881701b03f0d6bfceed0867d2b97c5401d17` |
| `audit.json` — all 935 preliminary screening records | `1c7c33106b88e4f42b28d871ffd4b0bfbac3f6c9a1638e869c64b96fc7fab045` |

Checks: **31 tests passed**; `git diff --check`; 935 unique recipe output
folders; every delivered DOCX/PDF hash rechecked; all 935 PDFs have readable
text with minimum alphabetic character size ≥14 pt, 1,950 pages total.
Visual review of the newest corrected layout, including separate fillings.
Compared all 935 old/new DOCX image lists: no image-count losses; all 687
old photos now have width 4.05 inches. Photos missing from metadata for
IDs623,622,621,285,29 were recovered from original DOCX files, recorded in
`photo-recovery-receipt.json` and the existing local photo map; the five
resulting PDFs also contain images. Both ZIPs passed CRC checks.

Open: the other 930 recipes have only preliminary screening, not a complete
source/quantity verification. Screening signals overlap: 5 without ingredients,
41 without steps, 112 with incomplete-step markers, 506 with unknown amounts,
170 needing component/sugar review and 143 with repeated sugar mentions in
steps. Unknown amounts may be legitimate «за смаком» entries, and repeated
source mentions are not confirmed errors. Four East Asian titles remain in
IDs1000,999,997,995. No new translations or model extractions were fabricated.

Local-model batch contract: bounded parser/template diff review and test
suggestions for qwen3-coder:30b; source-bound structured recipe candidates for
qwen3:14b, retained only after primary source checking. Both were
**BLOCKED_RESOURCE**: Miledy unreachable on two read-only probes; coordinator
failed, legacy GBEF inactive, no recognized competing client. No inference
request was sent; no USAGE receipt returned. Owner explicitly directed
continuation on Markiz. Deterministic parsing, DOCX generation, PDF conversion,
font checks, image recovery and packaging ran locally on Markiz CPU.

Publication gate: automatic approval review rejected the combined
Nextcloud DOCX/PDF replacement and database updates because those side effects
and the remote destination required separate owner confirmation. The command
never ran: production rows, remote files, shares, notifications and workflows
are unchanged. `publish_reviewed_prints.py` is prepared but not executed;
it requires backups, row baseline agreement, remote originals, If-Match
preconditions and SHA-256 readback; failures stop for review. Authorize the
exact changes before applying them. Keep existing filenames/share URLs.
The main N10 checkout was already on another project's dirty branch; leave
its unrelated work intact and update the Recipe gitlink through its own PR
once that checkout is free.

## R002 — Miledy pilot and one source-verified fraction correction

2026-12-01 Europe/Kyiv; internal review, not published. Owner reported Miledy
available and explicitly authorized its use for this processing. Fourteen
new source descriptions were archived in one official YouTube API request:
next ten recipes1021–1012 and four East Asian titles1000,999,997,995.
R001 files and ZIPs are preserved unchanged.

Miledy reachable; qwen3:14b was85% GPU resident, ~1GiB GPU free; coordinator
failed, legacy GBEF inactive, recognized model-client preflight clear.
Normal residency preflight refused before extraction. A single explicit
GPU+CPU request used the existing model, no forced reload/unload, no service,
schedule, account/model default or production change. USAGE569prompt +1236
completion =1805tokens,66.145seconds evaluation. Outcome **DISCARDED**:
model represented1/4 as quantity1 with unit"/4…",1/2 as quantity1 with
unit"/2…", mixed Russian/Ukrainian and merged pepper into salt notes.
All exact source quotes passed membership; that alone did not validate
quantities or language. No discarded model content was applied or silently
repaired into an accepted candidate.

Primary source check independently confirmed recipe1021 parsley quantity
must be0.25cups rather than stored1cup: exact source span
`1/4стакана нарезанной зелени петрушки`. Only that field is corrected in the
new local working DOCX/PDF; the other fields are retained, not newly verified.
The author description contains a short ingredients list and baking settings,
not evidence for every previously generated cooking action.

Live UTC was checked after the first pilot:22:09UTC, within the protected
n8n22:00–01:00UTC reserve. Further inference was stopped; no claim that the
pilot respected that time boundary. Next batches must check live UTC BEFORE
the first request as well as current jobs/residency; do not rely on an expired
allocation or absence of recognized local clients. Thirteen prepared prompts
remain unprocessed; no worker/timer was activated or scheduled.

Artifacts under `output/source-review-20261201-R002/`:
- `1021-ovocheva-zapikanka-R002.pdf`, SHA-256 `71b46475fba61f56ae8e18c4b0d6433d6b0e18b90d9775f22d809ff2b6976d12`.
- `Recipe-print-R002.zip`, SHA-256 `3471edc8b6cba06c532c21983224182d23ea9fc2b57502d8e0dc7148183112ec`:935PDFs plus
  baseline screening CSV; only1021changed,934PDFs byte-identical toR001.
- `sources.json`, SHA-256 `599789e8f013bde912606b3066d6bb75e46578a81f9fa5b1c33b7fb420511bfd`.
- `reviewed-patches.json`, SHA-256 `1a76ed2f72f9be86aca90c6c7cb0b867aed5007b4f7d69c9d6be38aa6a4b6689`.
- `pilot-receipt.json`, SHA-256 `5e80d2e736fde5adbda1007d9a41e8f9fa894382e8db4e9c263303979e8cb938` records discarded
  output, USAGE, source binding and the independent confirmed correction.

Checks: generated PDF text/font check passed, minimum14pt; DOCX/PDF hashes
recorded, new ZIP CRC passed. No application code changed, no additional
implementation tests required; prior31tests remain the code baseline.
Nextcloud, database, service activation and publication remain pending the
separate owner confirmation recorded inR001. Do not rerun the rejected upload
without that authorization. The R002 patch is a separate candidate and has
not been merged into the R001 publisher's input directory.

## R003 — owner-authorized existing-library publication

2026-12-04 Europe/Kyiv. Owner explicitly answered the request to replace
PDF/DOCX in the existing owned Nextcloud folder and save prepared database
corrections: «Даю дозвіл на виправлення з використанням локальних можелей».
This resolves the earlier approval rejection for that exact scope; do not
request the same storage/database approval again. No new public shares,
notifications, workflow activation or service deployment authorized by this entry.

Fresh snapshot:937rows (935old unchanged plus1028/1027). Baseline
`output/publish-20261204-R003/recipes-baseline.json`, SHA-256
`ffe5513c28b72f05c7f68874fa466bbef9ee99010cdc3c30826d79a4695a350d`; verified full PostgreSQL backup
`recipe-db-before.dump`, SHA-256 `d641ce1d76c821749e6e9bb04ddb1e9b38df32a32db0d28e52a035bb3c1e9f5f`;
original document archive SHA-256 `a83c56d52ac5d54378c872a599d9fd0ff27b1a930156ebf408017225f18b9ba4`.
R003 reused935checked R001/R002 renders and generated the two new prints.
Applied the six prepared source-checked patches1026–1021 (1021parsley only).

Publication:931existing PDF/DOCX pairs replaced with If-Match and SHA-256
readback for both files; remote originals retained. Existing sharing URLs and
processed flags unchanged. Six rows866,865,862,858,857,856 had no existing
Nextcloud links: only their local documents/database paths were updated,
no remote file/share created. Initial row1026stopped before its first write
on404: recomputed sanitized names differed from actual stored names. Bound
931pairs to current OCS share metadata/direct DAV URLs instead of inventing
new filenames; three mismatches1026,1024,995. Completed rows were not replayed.
Publisher now accepts explicit root/ID-bound paths and preserves local-only
rows; remote preconditions/readback failure still stop for reconciliation.
Targeting is verified against the existing links, not title similarity.

R003 audit trail: private `owner-authorization.json`, `remote-paths.json`,
`remote-path-resolution.json` and `publish-manifest.jsonl`, publication journal
SHA-256 `65774d631b99dd680e8f9a7f5d96dcc5145ce1effe49f63e2c7532afbbe6e8b3`. Remote originals and backup hashes
are retained in that journal. No copied credentials or tokens in Git/chat.

## R004 — four further source-verified recipe repairs

2026-12-04 Europe/Kyiv. Baseline: R003 published rows/documents for1020–1017,
`output/source-fixes-20261204-R004/recipes-baseline.json`, SHA-256
`6b53f14551a3f7a4f9b9c02490e3124acfbe3cc5c8e68496c19545063820c8ad`. Fresh post-R003 database backup
SHA-256 `5c4fb3e8734bd3398b00d4a2413ed16c96b2876f372b8832e0f103c0410c783f` and original four-document archive
SHA-256 `78d69159cda8b2b95bb02600fb943d3d25d3ff2385621147f5fe538e71fdd303`. Written source edition:
original YouTube descriptions archived01December, retained in `sources.json`,
SHA-256 `56dfc2fbbc80c41a966e87ee2a4a2ed504bece2970ba13f5825ca27336f09ca3`. These are written-description checks,
not verification of video recordings or all cooking instructions.

Concrete corrections:1020restores the source's100g raisins/almonds garnish
as one combined entry (ratio unspecified);1021's earlier quarter-cup fix is
retained.1020/1019names normalized to Ukrainian and only explicit cooking
settings retained.1020has40–50minutes/180°C and garnish5minutes before end;
1019has ingredients only, so no invented baking settings.1028/1027only format.
For1018, replace five erroneous1piece quantities with104g egg white,150g
sugar,145g almond flour,18g cocoa,94g icing sugar; Nutella quantity remains
unknown, with a separate filling heading. For1017, retain50–100g sugar,
150–200g dairy,60–70g butter,330–350g flour as ranges, split salt/leavening,
remove the oven instruction from ingredients; source says180°C/25–30minutes.
Cherry filling amount/method absent from description is explicitly unverified.
All four corresponding database fields, PDF/DOCX and original Nextcloud
filenames/shares were updated and independently read back.

Parser prevention in code: preserve newlines, parse hyphenated name/weight
forms, skip obvious headings/baking lines, never infer1piece/1spoon from an
unknown amount, retain unquantified repeated portions, avoid foreign raw
fragments replacing Ukrainian model ingredients or discarding component
headings. These are bounded heuristics, not a blanket multilingual QA guarantee.
Renderer prints canonical source-range notes in the amount column without
choosing a midpoint; unknowns and zero remain distinct. Parser/range code is
prepared and tested but active `recipe-parse`/`recipe-docx` were not restarted.
Older renderer versions still retain the source ranges as notes, so no data
is lost while deployment awaits a separately reviewed service action.

Local-model work on Miledy: GPU probe returned NVIDIA device unknown error,
coordinator failed/legacy GBEF inactive, no recognized competing model client;
live UTC checked before dispatch, outside n8n22–01UTC. Explicit existing-model
CPU route only, no drivers/services/schedule/defaults changed. qwen3:14b:
fraction microtask226tokens **DISCARDED** (quantity_text contained units,
notes not Ukrainian); constrained source ingredient-line classification of
1018/1017 **KEPT for ingredient IDs only**,540tokens (generic heading omission
unused);38-phrase Ukrainian lexical draft1509tokens **DISCARDED** wholesale
(mixed language, wrong culinary/onion terms). Total2275tokens, no percentage
saving claim. Final quantities/units and Ukrainian normalization were checked
independently from the sources, not repaired candidate text. Approved family
Hermes attempt failed DNS before a response; no USAGE/public AI fallback.
Routine coder review **BLOCKED_RESOURCE** by GPU failure/CPU source jobs;
primary integrated the small parser/renderer and path/consistency changes.
Receipts: `model-receipts.json`, SHA-256 `83f134443e25c1fb95e1c72065356683ca58bb32a0fecdf014daa4888347cf86`.

Checks: **42 tests passed**, staged credential scan and diff checks; 937DB
paths checked,10targeted corrected records checked, URLs/processed flags
unchanged; nine complete ingredient-description checks plus targeted parsley
check1021, not10fully verified recipes. All937local DOCX/PDF hashes checked,
minimum alphabetic PDF text14pt,1955pages; all689old photos preserved at
4.05in (25% smaller than5.4in), no image-count loss. Actual PDF text checked
for repaired grams/ranges; macaron print visually reviewed. ZIP CRC passed.

Artifacts:
- `Recipe-print-R004.zip` (937PDFs + status CSV), SHA-256
  `cd898756c1ff72ce573bc32de477a9ca204cbe8496ecd0ada0d5db9253442c16`.
- `release-artifacts.json` records per-artifact/source/backup hashes;
  `render-manifest.jsonl` records the four new DOCX/PDF hashes;
  `output/publish-20261204-R003/final-renders.json` records all937current pairs.
- R004 publication journal SHA-256 `d1851a25491142daeb11003f4d162e128ac9f8caaed2df17f1b73c0c2200b19a`.

Open:927other recipes have no targeted content correction yet;1021only had a
fraction check. Full ingredient-description checking remains open for928,
and video/method checking remains broader. Miledy GPU recovery or the approved
private Hermes is needed for efficient continued batches; repeated full-model
recipe/translation attempts were stopped after poor results. Four East Asian
titles remain queued. No worker/timer scheduled. R002 date clarification:
the pilot recorded01Dec22:09UTC belongs to02DecEurope/Kyiv; its filenames and
historical bytes are retained, not silently renamed.

## R005 — whole-library source inventory and 60 reviewed corrections

2026-12-04 UTC. Baseline R004: 937 live rows, captured read-only in
`output/full-audit-20261204-R005/recipes-baseline.json`. One immutable bundle
binds each ID to the original source and SHA256: 814 original document texts
and 123 video-description records (three bounded official YouTube API calls).
932 texts are nonempty; five are empty and three have only title/service text.
No videos were bulk-downloaded and no workflow was activated.

Read-only quantity screening covered all 937. Initial 64 proposed embedded
amount conflicts were individually reviewed. Calories and cooking instructions
were rebuilt/removed from ingredient lists rather than assigned food quantities;
package counts retained “2 × 180 g”. Exact number occurrence never grants full
recipe approval. `proposal-dispositions.json` records all 64 decisions.

60 existing Nextcloud DOCX/PDF pairs and their DB rows were corrected under the
owner's existing consent; conditional ETag writes and SHA256 readback verified.
Existing filenames/share URLs and processed flags stayed stable. Other 877 rows'
content and document paths are unchanged. Original raw OneDrive text is preserved
byte-for-byte; translated structured titles retain source.original_title.
Fresh DB dump (`pg_restore --list`) and verified local/remote originals precede
writes. `release/` contains the baseline, patches, verified renders and journal.

41 complete written ingredient lists were checked in this revision; the other
19 changes are targeted fields. Across R001–R005, 69 distinct recipes have
corrections and 50 complete written ingredient lists were checked. **887 lists
still need full review. This is not full verification of all cooking methods or
videos.** The remaining 109 sugar-portion signals are review candidates, not
confirmed omissions; bilingual repetitions are possible. Source-content gaps:
1002,987,861,857,849,845,844,10. No source content was invented for them.

Concrete corrections: separate filling sugar for lemon pie1016, syrup sugar1011,
cream sugar/milk/butter1009, identical separate sugar portions980, distinct creams982,
and the author's corrected syrup20g sugar/10g cocoa996. All dishes restored in
video menus1005 (8) and1006 (6). Four Korean titles1000/999/997/995 translated;
cocoa, cream, soda, original gram units, unknowns and component portions restored.
995 retains separate with-strip and updated without-strip recipes plus ganache;
choose one base. 999's convection substitution is an alternative, not extra soda.

Source contradictions remain explicit:393 names thighs in its ingredient list
and breast in its method;487 gives different flour/sugar ranges between list and
method.1000 omits the dry cocoa/powder insertion point in its written method;
this gap points to the original video. Unsupported servings removed from newly
fully checked lists; explicit6 cupcakes999 and4 cut portions1000 retained.
When no full written method exists, unsupported prior instructions were replaced
with the actual available settings and a precise source-gap note.

Final validation found six targeted reviews must retain their incomplete-method
notice:480,416,402,335,303,302. Their first published R005 files and full pack were
preserved (`first-published-*`, `warning-fix/original-documents.tar.gz`); fresh DB
backup, conditional replacement and readback followed in `warning-fix/`.
Final renders combine60 unique updates, including those six notices. These are
one revision's corrections, not six separate deliverables.

Local models, sequential on Miledy CPU (GPU reports unknown error):
qwen3-coder:30b helper draft DISCARDED (759 tokens: decimal/range/unit bugs).
Gemma4:12b sheet extraction KEPT for10 quotes/amounts and8 names (684 tokens),
cream extraction KEPT for11 quotes/amounts and10 names (709 tokens); wrong cake
flour and strawberry-puree names discarded.995 sections/quantities/settings KEPT
as independently checked locators (1260 tokens); lexical prose not directly
applied. **3412 usage tokens** in four successful calls; no savings percentage
claimed. An initial sandbox network denial made no inference. Secondary code
review BLOCKED_RESOURCE by existing residency; automatic review rejected an unload
request, which never executed and was not bypassed. Family Hermes DNS probe failed,
no inference. Final factual decisions and all filesystem/DB changes stayed with
Codex; all receipts and field-level rejections are in `model-receipts.json`.

Markiz CPU: python-docx/LibreOffice, primary source checks and tests. **55 tests
passed**. All937 current DOCX/PDF hashes and DB paths verified; all689 photos
retained at4.05in, body/ingredients16pt, minimum alphabetic PDF character14pt.
Selected actual PDF amounts, thirds/ranges, package counts, image counts and
component row counts checked; visual review of995/1009. ZIP CRC passed.
Runtime services, model defaults/schedules, shares, notifications and n8n were
not activated/restarted. Local replacement code does not authorize runtime deployment.

Artifacts (private, outside Git): `release-artifacts.json` is the hash/size ledger;
`source-review-index.json` gives all937 review scopes; `publication-and-review-status.csv`
is included in both packs. Final full pack: `Recipe-print-R005.zip`;
60 corrected PDFs: `Recipe-corrected-60-R005.zip`.

Final full-pack SHA256: `fc4ee43b72d183dc2b22776369629dd4ac82b94764c8e84c1f6dd31e450e5efa`; 1952 pages.

## R006 — compact title/header and adaptive readable prose

2026-12-04 UTC. Baseline: R005 `output/full-audit-20261204-R005/Recipe-print-R005.zip`,
SHA256 `fc4ee43b72d183dc2b22776369629dd4ac82b94764c8e84c1f6dd31e450e5efa`.
Fresh937-row snapshot, verified pg_dump and original document archive precede writes.
The owner approved the compact plan and then instructed “Please implement the plan.”
Accepted refinement: ingredients always16pt; long-recipe description AND preparation
steps may use14pt, title18pt; two pages is a goal, not permission to omit content.

Changes: borderless top block puts QR beside the preserved4.05in photo (or beside
metadata when no photo). Channel belowQR, date in true footer, empty time/serving
fields and bottom source block omitted. Smaller paragraph gaps, repeating ingredient
header and no split within an ingredient row. All133shortened titles/681description
changes are print-only; original title/description/recipe_text remain inDB. Critical
sizes, alternatives, source discrepancies and author corrections retained; source
introductory advertising and technical transcription errors omitted.100known parser
bookkeeping placeholders with duplicated ingredients became one concise source-gap
notice; all genuine instructions and their timing/temperature/notes remain unchanged.

Every recipe first rendered at16pt prose. Only the51over-two-page recipes got
14pt-prose candidates; ingredient cells/notes remained16pt. Final: 898recipes on1–2pages,
39long exceptions, 1500pages total vs1952before; zero page regressions.
The exception CSV identifies every remaining long recipe. No clipping, arbitrary
truncation, ingredient shrinking or invented preparation was used to enforce a limit.

Publication:931existing DOCX/PDF pairs replaced with existing filenames/URLs,
If-Match and byte SHA256 readback. Six previously unlinked IDs866,865,862,858,857,856
remain LOCAL_ONLY. Remote bytes must also match the previous local edition before
PUT, so a manual remote edit predating GET cannot be overwritten as a stale baseline.
All937DB paths updated; every other canonical field, URL and processed flag unchanged.
All output paths normalized to absolute paths with unchanged file hashes; a regression
test checks opening them from another working directory. Original render input bindings
and path-normalization receipt retained rather than fabricating a new generation.

Validation: **62 tests passed**; full old/new ingredient table comparison permits only
exact source-range relocation and equivalent numeric representation (e.g.1.0→1,
float third→1/3), no ingredient/quantity/unit loss. All genuine method steps preserved.
All Word ingredient runs16pt, and actual PDF ingredient tables checked separately in
all51compact-prose files. Every PDF nonempty, minimum alphabetic font14pt; all file
hashes and final DB paths verified. All427QRdecoded from rendered PDF by OpenCV
standard/Aruco detectors; physical paper scan not performed. Pilot visual review covered
Matilda/Mozart, missing-photo/no-video cases, complex cakes and large menus. ZIP CRC passed.

Photo-count correction: full old/new inventory contains **733photo occurrences**
(728unique payloads), byte- and dimension-identical in both editions. Earlier689was not
a complete count of all photo occurrences. No photos were added or removed byR006;
photo width remains4.05in, preserving the prior25%width reduction.

Local delegation, sequential on MiledyCPU after UTC/job guard: qwen3-coder:30b319tokens,
cantSplit helper KEPT after AST/repeated-call review; non-idempotent header draft
DISCARDED and independently implemented/tested. qwen3:14b4233tokens title draft
DISCARDED wholesale (invented apple in banana recipe988, garbled/mixed language,
missing key qualifiers). Final names independently normalized from original labels
and source excerpts; rejected wording was not repaired and relabeled KEPT. Total4552
USAGE tokens, no savings percentage claimed. Stop further lexical attempts after
repeated quality failures. GPU unknown error; explicit CPU used, no unloading of
other models, service/default/schedule changes or public-AI source processing.
Markiz performed document conversion, source-preservation checks and publication.

No active recipe services or n8n workflows restarted/activated, no new shares or
notifications. Full source verification remains50written ingredient lists, with887
still open; pagination/title cleanup does not create a new factual approval.

Private artifacts: `output/compact-print-20261204-R006/` contains baseline/backups,
print overrides and display-change review, model receipts, generation/source bindings,
validation receipts, local/remote original archives, publication journal and DB readback.
`release-artifacts.json` binds delivered artifacts by filename/size/SHA256.
`Recipe-print-R006.zip`: **47527b95b124a84210b5a2a1e3fab8d4deca9d99afe625ce0bbc48bf9d417978**; `publication-and-review-status.csv` and
`over-two-pages.csv` are included. Single current pointer above; R005 retained intact.

## R007 — category books and natural ingredient wrapping

2026-12-06 Europe/Kyiv / UTC. Baseline: R006
`output/compact-print-20261204-R006/Recipe-print-R006.zip`, SHA256
`47527b95b124a84210b5a2a1e3fab8d4deca9d99afe625ce0bbc48bf9d417978`.
Fresh source snapshot contains 940 rows (three new since R006); verified pg_dump and
original local/remote archives precede writes. This is the working/published print
edition, not an independently owner-approved or completely source-verified cookbook.

Owner feedback implemented: ingredient notes follow the name in parentheses in the
same paragraph; source newlines/whitespace collapse and layout wraps only when the
column fills. Component headings stay separate. Actual recipe 1031, shown in the
owner's screenshot, now fits two pages with the acid alternative, cream fat content
and cold mascarpone flowing inline at 16 pt. All ingredient words, amounts and units
are retained exactly apart from whitespace/parentheses. Three new promotional titles
shortened for print only; all canonical title/description/ingredients/steps/raw source
fields remain unchanged. Individual DOCX/PDF paths and updated_at are the only DB changes.

Each of 8 populated categories has an A4 book, contents at the front, visible continuous
page numbering including the contents, Ukrainian alphabetical order and PDF bookmarks.
The contents gives dish name 16 pt, recorded author/channel 14 pt and first page 16 pt.
Author is unavailable for 814 imports; their label is «Не вказаний». The 126 recorded video
channels are credited as source channels, not invented personal authors. OneDrive labels,
Word metadata and heuristic title matches are not authorship evidence. Four bilingual
Korean names use their supplied Latin brands; one decorative unsupported avocado emoji
is omitted from print. The exact recorded channel remains in the source-bound manifest.
Missing font glyphs fail before export. Duplicate recipe variants remain separate.

| Category | Recipes | Contents pages | Book pages |
| --- | ---: | ---: | ---: |
| Випічка | 120 | 6 | 210 |
| Десерти | 335 | 16 | 571 |
| Другі страви | 236 | 12 | 348 |
| Закуски | 109 | 6 | 163 |
| Інше | 61 | 4 | 83 |
| Напої | 6 | 1 | 7 |
| Перші страви | 16 | 1 | 23 |
| Салати | 57 | 3 | 85 |

Final layout: 902 recipes on 1–2 pages; 38 long exceptions, listed in `over-two-pages.csv`.
All ingredients 16 pt; 893 recipes retain 16 pt prose, 47 use 14 pt prose. Recipe pages 1441;
books 1490 pages including 49 contents pages. Comparable 937 R006 recipes: 1500→
1435 pages; 0 page regressions. No ingredient, photo or genuine preparation
instruction omitted to enforce a page limit. Photo width remains 4.05 in.

Validation: 68 tests with book dependencies; standard environment 63 passed / 1 optional
module skipped, optional book module 5 passed. All 940 DOCX ingredient words, notes,
amounts and units compared against original files; all DOCX ingredient runs 16 pt.
Actual PDF ingredient regions in all 47 compact-prose files separately confirmed 16 pt.
All 940 PDFs nonempty with alphabetic text minimum 14 pt; 736 photo occurrences retain exact
bytes and dimensions. All 430 QR decoded from actual individual PDFs. Every book source
page has identical extracted text/image data after adding its number; all 940 entries
appear once in the correct category at the exact offset, all1490 page stamps verified
and clear of source text. ZIP CRC passed. Physical printing/scanning not performed.
A checker expecting a trailing newline was corrected from actual PDF extraction;
legacy range relocation in the checker was replaced by exact amount/unit comparison
for this format-only edition. Source/render hashes reverified before reusing 607
completed checks; no failed content checks treated as successful or files silently edited.

Publication: 934 existing individual DOCX/PDF pairs replaced with If-Match, preserved
filenames/URLs, remote baseline backup and SHA256 readback. Six unlinked individual
pairs remain local. Eight book PDFs, eight standalone contents PDFs and the category
ZIP added to existing owned folders with If-None-Match and SHA256 readback. No shares,
service restart/deployment, n8n activation or messages. Print each full book directly:
its contents is already included; do not prepend the separate contents a second time.

Local-model delegation: Miledy explicit CPU qwen3-coder:30b, 69 prompt + 378 completion =
447 tokens. Bounded page-offset draft DISCARDED because booleans were accepted as ints
against the contract. No rejected output applied; strict primary implementation tested.
No further lexical retry after R006 quality failures. Markiz converted, assembled,
verified and published documents. GPU NVML mismatch observed; no driver, service,
other model, default or schedule changed. No savings percentage claimed.

Source-review scope stays 50 complete written ingredient lists; 890 remain open.
Recipe 335 has a pre-existing structured quantity/source-range-note conflict and is
explicitly queued for source verification; this formatting revision does not approve
that quantity. Video evidence and full semantic review are not implied by formatting.
Root N10 IMPORT_LOG/lesson/gitlink handoff remains pending while the other session's
GBEF branch/owner PORT_REGISTRY changes occupy the root checkout. Private append drafts
preserve the handoff; Recipe PR/merge is independent.

Artifacts and exact hashes are bound by `release-artifacts.json`, `final-renders.json`
and `books/books-manifest.json`. Current individual pack `Recipe-print-R007.zip`:
**503eeb23bbd116aea6603ca36d78b9ddada243844a6f27b8b9cd9a2016810d16**. Category pack `Книги рецептів — R007.zip`:
**27c846cfeabf35cf4104aac4f7a1117c6521523a7d80b316f1104c4df8f17c5a**. Source, generation-code bindings, backups, model receipts, font/word/QR
checks, footer proof, remote publication journals and DB readback remain in the private
R007 directory. Earlier R006 delivered bytes retained unchanged.

Implementation: [Recipe PR #9](https://github.com/OleksiiSnikhovskyi/Recipe/pull/9).
