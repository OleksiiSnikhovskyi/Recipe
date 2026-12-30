# TASKS.md - Recipe Automation Project

## Де зупинились

2026-12-30 UTC, Codex: сповіщення перевірено дозволеним одиничним повтором.
Miledy відповідає; рецепт1050, DOCX/PDF і Telegram-крок пройшли за66.2с.
Далі — перевірити наступний штатний нічний запуск і окремо виправити зайві
фрази, які чинний парсер включив до інгредієнтів контрольного рецепта.

## Сповіщення Recipe — діагностика 2026-12-30

- [x] Recipe main синхронний, паралельних PR немає; «Від вас» порожньо.
- [x] До інциденту958рецептів; останній успіх16грудня22:03UTC. У video_log
      5свіжих failed без рецепта та1історичний failed. WF-02 мав15помилкових
      збережених виконань за23–29грудня; монітор продовжував спроби.
- [x] Усі4сервіси5010–5013 здорові; у recipe-parse20помилок Ollama після16грудня:
      connect/read timeout180с. Timeout extract-вузла900000мс, отже він довший
      за очікування моделі; Telegram-крок для цих нових рецептів не досягався.
- [x] Поточна Miledy/API200; один послідовний qwen3:14b probe успішний:
      46prompt+15completion=61tokens,KEPT трьохпунктовий список перевірок.
      Початковий coder-batch BLOCKED_RESOURCE через gpu.lock; PID313056 уже
      відсутній, Ollama ps порожній, активних model-services немає. Після цієї
      перевірки виконано лише один probe; чужий lock/моделі/розклади не змінено.
- [x] Для video_log6454 отримано один публічний опис YouTube без API-ключа;
      рецепт «Листкове печиво на смальці»,1114символів. Створено pg_dump890740bytes.
      Backup та приватні receipts: output/notifications-20261230/.
- [x] Власник явно дозволив один повтор і Telegram саме йому. Після backup
      pg_restore--list та перевірки відсутності дубля викликано recipe-extract ОДИН раз.
      HTTP200,ok=true,recipe_id1050,telegram_notified=true;66.2с. Нових записів рівно1,
      processed=true; video_log6454 completed=true. Інші failed не повторювалися.
- [x] Незалежно перевірені PDF/DOCX:обидваHTTP200 та сигнатури%PDF/PK.
      Live graph:Send Telegram Notification → Respond After Completion;
      continueOnFail/onError відсутні, тому відповідь200 досягнута після успіху
      Telegram-вузла. Прочитання повідомлення людиною не перевірене.
- [ ] Метадані execution170620 після відповіді залишались running; термінальний
      статус n8n окремо не підтверджено. Це не скасовує перевірені side effects.
- [ ] Наступний штатний нічний запуск22:00UTC; стійкість Miledy у майбутньому
      не доведена. Не активували/перезапускали workflow чи сервіси й не міняли timeout.
- [ ] ОКРЕМО:у нового1050 парсер додав12інгредієнтних рядків замість4, включив
      вступ/метод; числа450г/200г/200г та пудра з джерела збережені. Це чинний
      дефект виділення інгредієнтів, не причина відсутності повідомлень. Потрібна
      окрема цільова правка парсера/1050 з backup та перевипуском файлів, без
      повторного Telegram чи масової зміни решти рецептів.
- [ ] Root N10 IMPORT_LOG/gitlink: чужа docs/ims-progress-answer зайнята й має
      незбережені зміни; handoff збережено приватно, чужий checkout не змінювати.

## E-mail-код для www.csc.ua/recipe — R003, 2026-12-06

- [x] Власник обрав відкриту безкоштовну реєстрацію: будь-який підтверджений e-mail.
      Попередні обмеження для друзів і парольний R002 замінені; R002 не розгортався.
- [x] Форма e-mail → лист → шість цифр → каталог; акаунт UUID лише після коду.
      Термін10хв,5спроб,одноразовість,повторне надсилання скасовує старий код.
- [x] HMAC кодів, непрозорі хешовані сесії, rate limits, CSRF/CSP/secure cookies;
      JSON/фото закриті без входу. SMTP через наявний CSC з перевіркою TLS/AUTH.
- [x] 85 Python passed/1 optional skipped; 22 auth/installer/SMTP checks;
      Chrome mobile390px: неправильний код,940 рецептів,пошук,вихід;
      реальні локальні Caddy/Gunicorn,6граничних URL; TLS peer/auth/mail перевірені
      на fake SMTP, жодного реального листа агент не надсилав.
- [x] Офлайн R003:11 hash-locked wheels,767файлів,маніфест/архів перевірені;
      чисте встановлення у тимчасовий venv і вхід із пакованим каталогом пройшли.
      Receipts: output/email-code-20261206/; старий wrapper тепер веде лише на R003.
- [x] Miledy qwen3:14b CPU:208tokens,KEPT підпис «Електронна пошта»;
      решту UI-кандидатів перевірено. Безпека/розгортання моделям не делегувалися.
- [ ] [ВЛАСНИК] На Markiz виконати:
      sudo bash /mnt/raid0/NA10/Recipe/output/domain-entry-20261206/install.sh
      Потрібні наявна SMTP-скринька CSC і її пароль тільки в локальному терміналі;
      потім адреса для тесту та отриманий код. У агента sudo вимагає пароль.
- [ ] Після встановлення підтвердити живі HTTPS/код/каталог/вихід; фактична
      доставка зовнішнього листа ще не перевірена. Nextcloud-доступ окремий.
- [ ] Root N10 IMPORT_LOG/port8138/gitlink: після звільнення checkout іншої сесії;
      додати приватний handoff з output/email-code-20261206/, чужі зміни не чіпати.

## Власний www.csc.ua/recipe — R002, 2026-12-06 (архів, замінено R003)

- [x] Власник дозволив розміщення й обрав незмінну адресу в браузері;
      варіант перенаправлення на Sites відхилено. Новий дозвіл не потрібен.
- [x] Приватний сервер: повторно використані Argon2-примітиви IMS, хешовані
      сесії з idle/absolute expiry, блокування підбору, вхід/вихід, local account CLI.
      Зміни облікових записів спочатку резервуються; вимкнення відкликає всі сесії.
- [x] JSON/фото/JS/CSS не доступні анонімно; захищені cookies/CSRF/CSP,
      loopback8138, окремий сервіс/venv/SQLite; жодних recipe_db або billing змін.
- [x] Офлайн-пакет 940 рецептів, 12 hash-locked wheels, SHA-перевірки,
      root-встановлювач із backup/validation/rollback і захистом від паралельних змін.
- [x] 82 Python passed/1 optional skipped; 19 auth/installer tests; реальний
      браузер через тестовий TLS і реальний Caddy→Gunicorn; 6 граничних маршрутів.
- [x] Miledy CPU qwen3-coder:30b: 177 tokens, 6 тестових шляхів KEPT.
      Безпека й розгортання моделям не делегувалися.
- [x] Скасовано на користь R003: запуск парольного R002. У агента немає
      безпарольного sudo. Паролі вводити локально; у чат вони не потрібні.
- [ ] Після root-команди перевірити live HTTPS, вхід/вихід/закриті дані та
      незмінність інших сайтів; тільки тоді позначити R002 опублікованою.
- [ ] Супровід N10 IMPORT_LOG / порт8138 / gitlink після звільнення чужого checkout.

## Приватний сайт рецептів — 2026-12-06

- [x] Sites R001 опубліковано з приватною політикою доступу; сторонніх не запрошували.
- [x] 940 рецептів, 8 категорій, 731 WebP-файл для 736 фото; лише потрібні поля,
      без сирих джерел, транскриптів, шляхів БД або облікових даних у клієнті.
- [x] Пошук за назвою/інгредієнтом/каналом, фільтри, обране, великий шрифт,
      модальне читання, посилання YouTube/PDF, друк сторінки й папки книг Nextcloud.
- [x] Перевірки desktop/mobile390px, великих шрифтів, збереження обраного,
      пошуку/пагінації, діалогу/Escape, deep links під /recipe/; помилок JS немає.
      Статичний контроль усіх 940 записів/фото/URL; 8 тестів нормалізатора;
      63 Python тести пройшли, 1 optional module skipped.
- [x] Miledy qwen3-coder:30b CPU, 364 tokens: нормалізатор KEPT після перевірки;
      дві помилкові модельні тестові очікувані відповіді DISCARDED.
- [x] Код: web/recipe-site/, scripts/export_recipe_site.py;
      журнал і receipts: docs/SITE_CHANGELOG.md, output/sites/.
- [ ] [ВЛАСНИК] Надати вибраним друзям доступ у налаштуваннях Sites, якщо потрібно;
      доступ до приватних папок Nextcloud керується окремо.
- [x] Власник обрав і дозволив власний HTTPS/auth-маршрут www.csc.ua/recipe;
      підготовку завершено в R002 вище, очікується локальне root-встановлення.
- [ ] Автоматичне оновлення каталогу не налаштовували; нові рецепти потребують
      наступного експорту/публікації, якщо власник замовить такий механізм.

## Книги за категоріями та природні переноси — R007, 2026-12-06

- [x] Інгредієнт та уточнення в одному абзаці; тільки природне перенесення,
      усі складники 16 pt, підзаголовки компонентів окремі. Приклад 1031 перевірено.
- [x] 940 DOCX/PDF: слова, примітки, кількості/одиниці та кроки збережені;
      736 фото ідентичні, 430 QR прочитано з PDF; усі інгредієнти 16 pt,
      включно з фактичними PDF 47 рецептів із 14 pt прозою. 68 тестів.
- [x] 8 книг та 8 окремих змістів: назва / автор або канал / сторінка,
      український алфавіт, PDF-закладки, усі 1490 сторінок пронумеровано;
      офсети й незмінність тексту/зображень перевірені, номери текст не перекривають.
- [x] 814 авторів не встановлено — «Не вказаний»; 126 записаних каналів джерела.
      Імпорт OneDrive й евристичні збіги заголовків не перетворюються на авторів.
- [x] Перевірені резервні копії, 934 наявні remote пари замінено з If-Match
      і SHA256 readback; додано 16 PDF книг/змістів та ZIP з If-None-Match/readback.
      Нових shares чи активації сервісів немає. Зміст уже включений у повну книгу.
- [x] Miledy CPU qwen3-coder:30b: допоміжна функція офсетів, 447 tokens,
      DISCARDED (bool як int); жоден відхилений вивід не застосовано.
- [ ] Повна джерельна звірка ще 890 списків, починаючи з найновіших 1031–1029;
      також перевірити 335 через конфлікт структурованої кількості з приміткою
      про діапазон. R007 лише форматування.
- [ ] Супровід N10 IMPORT_LOG, lesson та gitlink після звільнення checkout
      іншої сесії; приватні append drafts збережені. Чужу GBEF гілку не змінювати.

## Компактний друк — R006, 2026-12-04

- [x] Погоджений макет: назви18pt, усі інгредієнти/кількості/їхні примітки16pt;
      опис і кроки14ptлише після перевищення2сторінок у16ptпробі.
- [x] Фото/QRпоруч угорі, блок без рамок, колонтитул із датою, порожні поля
      приховано, відступи ущільнено, ingredient headers повторюються на новій
      сторінці, рядок інгредієнта не розривається між сторінками.
- [x] 133друковані назви та681опис змінені лише для подання.100технічних
      вставок про LLMзамінено короткою приміткою про потребу звірки методу.
      Усі справжні кроки, інгредієнти, кількості, дієтичні/часові/температурні
      уточнення та канонічні поля DBзбережені. Оригінали й R005архів незмінні.
- [x] 62тести, незалежна звірка937PDF/DOCX, усі інгредієнти16ptуWord;
      окремо фактичні PDFтаблиці всіх51рецептів із14ptпрозою підтверджено16pt.
      Усі427QRдекодовано з PDF(OpenCVstandard/Aruco); фізичний відбиток не перевіряли.
- [x] Уточнений повний підрахунок:733наявні фотовставки,728унікальних payloads;
      у старих/нових файлах ідентичні bytes/розміри4.05in. Раніше689не було
      повним підрахунком усіх вставок. Нових фото не додано, старих не втрачено.
- [x] 931remote пара — If-Match іSHA256readback;6без старих links залишено
      локальними. Ручна remote редакція, що відрізняється від localbaseline,
      зупиняє заміну. Нові DBpaths абсолютні; перевірено читання з іншого cwd.
- [x] Свіжі verifiedpg_dump, localoriginals і remoteoriginals перед записами;
      усі937кінцевих хешів/шляхів і незмінність решти DBполів підтверджені.
- [x] Повний ZIPR006і CSVреєстр39винятків: output/compact-print-20261204-R006/;
      release-summary.json / release-artifacts.json / source-review-index.json.
      До2сторінок898, довгих39; жоден рецепт не став довшим заR005.
- [x] Локальні моделі4552usage tokens: coder319(лишеcantSplitKEPT, headerDISCARDED),
      qwen3:14b4233titlesDISCARDEDцілком — вигаданий інгредієнт/змішана мова.
      Остаточні назви незалежно звірені; публічних AIмаршрутів/defaultsне змінювали.
- [ ] Джерельна звірка887списків / методів лишається окремою відкритою роботою;
      R006не збільшує50повних письмових перевірок інгредієнтів.
- [ ] [ВЛАСНИК] Окреме рішення про активацію recipe-parse/recipe-docx runtime;
      жодних restart/deploy/n8n/sharesуR006не виконували.
- [ ] Супровід N10gitlink після злиття RecipePR; не чіпати гілку/зміни іншої сесії.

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
- [ ] [ВЛАСНИК] За можливості відновити GPU Miledy (`nvidia-smi`: device unknown error)
      або доступність погодженого приватного m5-hermes для швидшої обробки.
      CPU Miledy працює; це не зупиняє незалежну звірку письмових джерел.
      Не змінювати маршрути/defaults і чужі jobs.
- [x] Miledy відновився: пілот qwen3:14b виконано (1805tokens), DISCARDED;
      дроби/мова некоректні, модельний вивід не застосовано.
- [x] Незалежно підтверджено петрушку 1→0.25склянки для1021;
      підготовлено R002 (935PDF, один змінений), ZIP CRC і font check пройшли.
- [x] R005: незмінний source bundle для всіх 937, 932 непорожні джерела;
      новий read-only `scripts/source_quantity_audit.py`, дроби/діапазони/одиниці
      та прив'язка назви до кількості, без автоматичного схвалення рецепта.
- [x] Перевірено всі 64 початкові пропозиції: метод/КБЖВ не стають продуктами,
      «2 упаковки по 180 г» не перетворюються на одну порцію 180 г.
- [x] 60 цільових виправлень R005, з них 41 повний письмовий список;
      усі 14 джерел пілоту R002 тепер звірені щодо списків інгредієнтів.
      Загалом 69 рецептів із цільовими змінами та 50 повних списків (не повних відеоперевірок).
- [x] Перероблено 1000,999,997,995: українські назви, правильні какао/вершки/
      сода, окремі порції та два авторські варіанти «Матильди»; 996 — явні
      виправлення автора для просочення. 1005/1006 — усі 8/6 страв меню.
- [x] Збережено вихідний raw OneDrive-текст; 60 remote пар прочитано назад
      з SHA256. Для 6 точкових змін збережено попередження про неповні кроки;
      перша опублікована редакція R005 також збережена. 55 тестів пройшли.
- [x] R005: 937 PDF, 689 фото, 16 pt основний текст / мінімум 14 pt,
      фото 4.05 in, ZIP CRC та всі актуальні шляхи/хеші перевірені.
      Поточні receipts: `output/full-audit-20261204-R005/`; джерело статусу —
      `source-review-index.json`, `release-summary.json` та cumulative change log.
- [ ] Продовжити повну звірку решти 887 списків, від найновіших;
      109 кандидатів із `sugar-portion-candidates.json` без уже опублікованих
      IDs — пріоритетна черга, а не 109 доведених помилок (можливі переклади/повтори).
      Не позначати машинний скринінг чи точкову правку повною перевіркою рецепта.
- [ ] Відновити зміст джерел 1002,987,861,857,849,845,844,10:
      5 порожніх описів і 3 тексти лише з назвою/службовими даними.
      Не вигадувати інгредієнтів; окремо перевірити можливість отримання
      оригінального медіа/документа через погоджений локальний маршрут.
- [ ] Уточнити суперечності джерел 393 (стегна/грудинка) та 487
      (борошно посипки 150 / 100–150 г, цукор тіста 70 / 50–70 г).
      У PDF обидва формулювання позначено явно; не приховувати вибором навмання.
- [ ] Повні способи приготування / відеозвірка залишаються окремою роботою;
      там, де опис не містить кроків, прибрано вигадані температуру/час/дії.
      Перевіряти live UTC і jobs перед ПЕРШИМ та кожним model call,
      не запускати в резерв n8n 22:00–01:00 UTC, не вивантажувати чужі моделі.
- [ ] [ВЛАСНИК] Окремо погодити застосування нового парсера й друку діапазонів
      до `recipe-parse.service` / `recipe-docx.service`; 55 тестів пройшли,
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
