# Recipe print library — cumulative change log

Document family: `RECIPE-PRINT-LIBRARY`. Current revision: **R002**, 2026-12-01
(Europe/Kyiv), **internal review, not published**. Working DOCX and matching
PDF per recipe: `output/readability-20261201/rendered/<recipe_id>/`.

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
