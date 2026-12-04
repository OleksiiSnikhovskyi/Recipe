# TASKS.md - Recipe Automation Project

## Де зупинились

2026-12-04, Codex: після дозволу власника оновлено931комплект PDF/DOCX
у Nextcloud та937шляхів у базі;6раніше не пов’язаних рецептів залишено локальними.
Застосовано цільові підтверджені виправлення10рецептів, готовий архів R004
із16ptтекстом, фото менші на25%, «Тісто»/«Начинка» окремими підзаголовками.
Далі — перевірка решти змісту після відновлення GPU Miledy або приватного
Hermes; новий парсер/підтримка діапазонів у коді готові, сервісів не перезапускали.

## Друк і перевірка бібліотеки — 2026-12-01

- [x] Read-only snapshot усіх 935 рецептів, починаючи з найновіших.
- [x] Перевірена резервна копія recipe_db та початкових DOCX/PDF.
- [x] Виправлено втрату повторних кількостей інгредієнтів під час deduplication.
- [x] Додано optional `ingredients[].component`, окремі підзаголовки та формат 16 pt.
- [x] Прибрано перезапис перекладеної назви оригінальним східноазійським /
      Latin-only заголовком; оригінал зберігається в `source.original_title`.
- [x] Інгредієнти рецептів 1026–1022 звірено з оригінальними описами авторів;
      підготовлено виправлення, включно з окремим цукром для начинок/крему.
- [x] Прибрано непідтверджені час і температуру в підготовленій версії 1022;
      замість вигаданого способу приготування — посилання на оригінал.
- [x] Попередній автоматичний аудит 935 записів: 5 без інгредієнтів,
      41 без кроків, 112 з ознаками неповних кроків, 506 з невказаними
      кількостями; групи перетинаються, це не підтверджені помилки.
- [x] Завершено й перевірено локальні PDF усіх 935 рецептів; фінальні
      хеші та статус — `docs/PRINT_LIBRARY_CHANGELOG.md`; 31 тест пройшов.
- [x] Збережено всі 687 фото; 5 відновлено з оригінальних DOCX.
- [x] Підготовлено `Recipe-print-R001.zip` (935 PDF + аудит) і
      `Recipe-newest-five-R001.zip` (5 найновіших PDF), CRC перевірені.
- [x] [ВЛАСНИК] Дозвіл04.12отримано на заміну існуючих PDF/DOCX у Nextcloud та
      виправлення інгредієнтів і шляхів файлів у recipe_db. Зберегти
      наявні назви/посилання збережено, резервні копії й readback перевірено.
- [x] Застосовано попередні6підтверджених виправлень і4нові1020–1017:
      ваги макарон, діапазони рогаликів, оздоблення запіканки, українські назви.
- [x] Опубліковано931існуючий комплект;937локальних пар і шляхів перевірено.
      IDs866,865,862,858,857,856без старих links залишено локально, shares не створено.
- [x] R004:937PDF,689фото збережені при4.05in,мінімум14pt, ZIP CRC;42тест пройшов.
- [x] У коді усунено довільне«1шт.», злиття рядків і потрапляння випікання
      до інгредієнтів; підтримано точні діапазони, збереження повторних порцій.
- [ ] [ВЛАСНИК] Відновити GPU Miledy (`nvidia-smi`: device unknown error)
      або доступність погодженого приватного m5-hermes; не змінювати маршрути/
      defaults і не перезапускати чужі jobs без окремого рішення.
- [x] Miledy відновився: пілот qwen3:14b виконано (1805tokens), DISCARDED;
      дроби/мова некоректні, модельний вивід не застосовано.
- [x] Незалежно підтверджено петрушку 1→0.25склянки для1021;
      підготовлено R002 (935PDF, один змінений), ZIP CRC і font check пройшли.
- [ ] Послідовно обробити решту черги з `audit.json`,
      від найновіших; модельні кандидати звіряти з оригіналом перед змінами.
      14джерел і промптів підготовлено в `output/source-review-20261201-R002/`;
      Повний розбір13джерел не виконаний; вузька класифікація рядків1018/1017
      використана лише як покажчик. Повна перевірка інгредієнтів відкрита для928,
      з них927без цільових виправлень і1021лише з перевіркою петрушки. Не запускати в резерв n8n22:00–01:00UTC,
      перевіряти живий UTC перед ПЕРШИМ викликом і між запитами; не запускати
      worker автоматично й не змінювати чужих сервісів/моделей.
      Окремо перевірити записи 1000, 999, 997, 995 (східноазійські назви),
      987, 861, 857, 849, 10 (немає інгредієнтів).
- [ ] [ВЛАСНИК] Окремо погодити застосування нового парсера й друку діапазонів
      до `recipe-parse.service` / `recipe-docx.service`;42тест пройшов,
      production-сервіси й n8n під час цієї роботи не перезапускалися.
Супровід репозиторіїв: після злиття Recipe оновити gitlink окремим PR N10;
фактичний результат записується в IMPORT_LOG. N10 зараз на main, але сторонні
зміни PORT_REGISTRY / IMPORT_LOG потрібно зберегти й не включати до нашого коміту.

Історія першого етапу01.12 (поточні receipts у R003/R004):
Приватні резервні копії, джерела, виправлення та PDF:
`output/readability-20261201/`. Локальна делегація: `BLOCKED_RESOURCE` —
Miledy HTTP недоступний у двох read-only probes, coordinator failed,
legacy GBEF inactive; inference не запускався, usage не повертався.
Обробка документів — Markiz CPU / python-docx / LibreOffice, без cloud AI.

## Current Session: 2026-07-09 - Safe Backfill After YouTube Blocking

### Current State

- Phase: `Stable recovery / safe backfill`
- n8n: `WF-08` is disabled and must stay disabled.
- YouTube: Markiz IP was blocked/rate-limited during aggressive backfill.
- Database: `173/173` recipes are processed and uploaded to Nextcloud.
- `video_log`: normalized to `173 completed`, `278 skipped`, `0 failed`, `0 processing`.
- Python services: must be manually checked on ports `5010`-`5013`.
- Telegram search and Nextcloud upload remain part of the target production chain.

## Completed

- [x] Create PostgreSQL schema and migrations.
- [x] Implement Python services:
  - [x] `parse_recipe.py`
  - [x] `generate_docx.py`
  - [x] `pdf_converter.py`
  - [x] `nextcloud_uploader.py`
- [x] Implement sequential WF-01 monitor for newest 50 playlist items.
- [x] Implement WF-02 extraction/document/upload chain.
- [x] Implement WF-03 DOCX generation.
- [x] Implement WF-04 PDF conversion.
- [x] Implement WF-05 Nextcloud upload.
- [x] Implement WF-07 Telegram recipe search.
- [x] Add WF-08 full playlist backfill attempt.
- [x] Stop WF-08 after execution storm.
- [x] Restart `parse_recipe.py` on `5010`.
- [x] Restart `generate_docx.py` on `5011`.
- [x] Restart `pdf_converter.py` on `5012`.
- [x] Test extraction for `recipe_id=18`: extraction and DOCX succeeded.
- [x] Add local hotfix so `pdf_converter.py` can resolve `docx_path` by `recipe_id`.
- [x] Fix WF-05 Nextcloud path normalization and deploy it.
- [x] Upload all 173 existing recipes to Nextcloud.
- [x] Normalize `video_log` stale incident records.
- [x] Add `scripts/safe_playlist_backfill.py` for controlled playlist backfill/reprocessing.
- [x] Validate `safe_playlist_backfill.py --dry-run --scan-limit 10`.

## In Progress

- [ ] Commit and push WF-05 path normalization and safe backfill script.
- [ ] Pull latest code on Markiz.
- [ ] Run safe dry-run on Markiz before real backfill:
  - [ ] `python scripts/safe_playlist_backfill.py --dry-run --scan-limit 20 --delay-seconds 60`
- [ ] Reprocess bad transcription recipes in very small batches:
  - [ ] `--reprocess-bad-transcripts --limit 3 --delay-seconds 600`

## Recovery Queue

- [ ] Confirm all four services are reachable from n8n container before any real processing:
  - [ ] `172.18.0.1:5010`
  - [ ] `172.18.0.1:5011`
  - [ ] `172.18.0.1:5012`
  - [ ] `172.18.0.1:5013`
- [ ] Decide whether to temporarily disable `WF-01` while services are not managed by systemd/Docker.
- [x] Create SQL report for:
  - [ ] stale `video_log.status = 'processing'`;
  - [ ] `video_log.status = 'failed'`;
  - [ ] `recipes.transcript_source = 'description_only'`;
  - [ ] `recipes.transcription_warning IS NOT NULL`;
  - [ ] missing Nextcloud URLs.
- [x] Normalize stale `video_log` records.
- [x] Create reprocess script for bad records.

## Do Not Do Yet

- [ ] Do not run `WF-08`.
- [ ] Do not run mass YouTube backfill from Markiz.
- [ ] Do not retry all failed records at once.
- [ ] Do not query YouTube aggressively while IP reputation is cooling down.

## Safe Manual Test Commands

Generate DOCX for an already extracted recipe:

```bash
curl -X POST https://n8n.csc-ua.tech/webhook/recipe-docx \
  -H "Content-Type: application/json" \
  -d '{"recipe_id": 18}'
```

Generate PDF after the `pdf_converter.py` hotfix is deployed:

```bash
curl -X POST https://n8n.csc-ua.tech/webhook/recipe-pdf \
  -H "Content-Type: application/json" \
  -d '{"recipe_id": 18}'
```

Upload to Nextcloud after DOCX and PDF exist:

```bash
curl -X POST https://n8n.csc-ua.tech/webhook/recipe-nextcloud \
  -H "Content-Type: application/json" \
  -d '{"recipe_id": 18}'
```

## Monitoring Commands

```bash
cd /opt/recipe-automation
tail -f logs/parse_recipe.log logs/generate_docx.log logs/pdf_converter.log logs/nextcloud_uploader.log
```

```bash
psql -h 127.0.0.1 -U recipe_user -d recipe_db -P pager=off -c "
SELECT
  COUNT(*) AS recipes,
  COUNT(*) FILTER (WHERE processed = true) AS processed,
  COUNT(*) FILTER (WHERE nextcloud_pdf_url IS NOT NULL) AS uploaded_pdf,
  COUNT(*) FILTER (WHERE transcript_source = 'description_only') AS description_only,
  COUNT(*) FILTER (WHERE transcription_warning IS NOT NULL) AS transcription_warning
FROM recipes;
"
```

```bash
psql -h 127.0.0.1 -U recipe_user -d recipe_db -P pager=off -c "
SELECT status, COUNT(*)
FROM video_log
GROUP BY status
ORDER BY status;
"
```

## Later Improvements

- [ ] Convert Python services to systemd units or Docker services.
- [ ] Add health-check workflow before WF-01 processes videos.
- [ ] Add global rate limiter for YouTube work.
- [ ] Add reprocess queue table with `next_attempt_at`.
- [ ] Add support for Miledy/VPN/cookies transcript extraction.
- [ ] Add Telegram admin commands:
  - [ ] `/latest`
  - [ ] `/categories`
  - [ ] `/recipe <id>`
  - [ ] `/failed`
- [ ] Rotate exposed secrets after stabilization.

## Last Updated

2026-07-09 by Codex
