# Рабочие заметки

Что накоплено за время работы над проектом: договорённости, решения и почему они такие, проверенные
факты со ссылками, что ещё не проверено, и как искать цены и модели. Сводки по железу лежат в
[hardware/](hardware/README.md); здесь то, что в них не помещается или нужно при продолжении работы.

## Договорённости

- **Всё со ссылками.** У каждой детали, платы, даташита, цены и утверждения в документах есть ссылка
  на источник: страница продавца, вики, даташит, лот. Непроверенные цифры помечаются как оценка.
- **Цены в рублях с [aliexpress.ru](https://aliexpress.ru)**, без доставки, с датой проверки. Цена
  в поиске — самый дешёвый вариант лота (часто 1 шт. или приветственная скидка), перед заказом
  открыть карточку.
- **Искать по чипу и типу, а не по одному производителю.** Не «XIAO», а `nrf52840 board`,
  `nrf52840 supermini`, `efr32mg24 board`, `esp32-c3 supermini` и т. д.
- **Варианты, а не перезапись.** Каждое сочетание плата × экран — вариант в `VARIANTS`
  ([model.py](hardware/model.py)) со своим рендером `renders/overview-<вариант>.png` и STL.
  Новое сочетание добавляется рядом, старое не затирается.
- **Параметры `model.py` и `enclosure.scad` держать одинаковыми.** Размеры, которые надо измерить
  на живых деталях, помечены `MEASURE`.
- **Надписей на корпусе нет.**
- **Прошивка потом**: сначала железо.
- **Git.** Коммиты от `Denis Iusupov <yusdyr@gmail.com>`. Работа в ветке, PR, слияние
  `gh pr merge --rebase --delete-branch` (при слиянии через веб автором становится noreply-адрес).

## Решения

| Дата | Что | Почему | Где |
|---|---|---|---|
| 2026-12-07 | Свой корпус-раскладушка 64×36×30, петля на x = 57, вся электроника в верхней половине | готовых открытых корпусов нет; без проводов через петлю | [9e91240](https://github.com/YusDyr/sim-pulseox/commit/9e91240) |
| 2026-12-07 | Модель на Python (manifold3d) с проверкой пересечений при раскрытии и рендером | OpenSCAD не нужен, проверка ловит упоры при раскрытии | [1f4d839](https://github.com/YusDyr/sim-pulseox/commit/1f4d839) |
| 2026-12-07 | v0.2: XIAO ESP32-S3 Plus, Wi-Fi, IPS TFT | первый вариант; 60–120 мА, 2.5–5 ч на заряде | [README v0.2](https://github.com/YusDyr/sim-pulseox/blob/306a95c/hardware/README.md) |
| 2026-12-07 | Связь по BLE на nRF52840 вместо Wi-Fi | инструктору нужно несколько байт раз в секунды; радио nRF ~5 мА против 84 мА приёма у ESP32-C3 | [ALT-NRF52840.md](hardware/ALT-NRF52840.md) |
| 2026-12-07 | Экран OLED SSD1306 вместо TFT | ~5 мА на нашей картинке против 23 мА подсветки TFT; видимая область та же, окно не меняется | [OPTIONS.md](hardware/OPTIONS.md#экран-oled-экономичнее-tft-в-4-раза) |
| 2026-12-07 | v0.3: SuperMini nRF52840 основной, XIAO nRF52840 запасной | 290 ₽ против 1262 ₽, 21 вывод, зарядка есть; влезает над аккумулятором | [PR #6](https://github.com/YusDyr/sim-pulseox/pull/6) |
| 2026-12-07 | Рендеры и STL по вариантам; обзор готовых моделей и проектов | | [PR #7](https://github.com/YusDyr/sim-pulseox/pull/7), [PRIOR-ART.md](hardware/PRIOR-ART.md) |
| 2026-12-08 | Чертежи A4 2:1 и вид сверху с экраном генерируются из `model.py` | размеры на чертеже не расходятся с моделью и STL | [drawings.py](hardware/drawings.py) |
| 2026-12-08 | Звук как у настоящих мониторов: тон на каждый удар, высота падает с SpO2 (шаг на каждый процент, логарифмическая шкала); сначала проверить громкость зуммера | обучаемые привыкают слышать падение сатурации | [README](hardware/README.md#звук), [Loeb 2016](https://pubmed.ncbi.nlm.nih.gov/27028772/) |
| 2026-12-08 | Сценарии в памяти прибора: шаги с целью, плавным переходом, таймером и ветками по событиям; вмешательства отмечает инструктор, кнопка прибора только глушит звук | один раз запустил, и «пациент» меняется сам; кнопка ведёт себя как у настоящего оксиметра | [firmware/SCENARIOS.md](firmware/SCENARIOS.md) |
| 2026-12-08 | Делитель батареи на SuperMini по желанию, D21 можно освободить | ZMK меряет батарею по VDDH | [README](hardware/README.md#распиновка-supermini-nrf52840) |

## Проверенные факты

| Факт | Источник |
|---|---|
| OLED UG-2864HSWEG01: панель 26.70×19.26×1.45, видимая область 21.744×10.864; ток 23.1 мА, когда горят 100 % пикселей (внутренний DC/DC); сон 1–5 мкА | [даташит](https://cdn-shop.adafruit.com/datasheets/UG-2864HSWEG01.pdf) |
| IPS 0.96" ST7735S: подсветка 23.4 мА при любой картинке, плата 30×24.04, видимая область 21.70×10.80 | [lcdwiki MSP0961](http://www.lcdwiki.com/0.96inch_IPS_Module) |
| nRF52840: передача 4.8 мА (0 дБм), приём 4.6 мА, System OFF 0.4 мкА | [Nordic PS](https://docs.nordicsemi.com/bundle/ps_nrf52840/page/keyfeatures_html5.html) |
| ESP32-C3: приём Wi-Fi 84 мА, deep sleep 5 мкА | [даташит, разд. 5.6](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf) |
| SuperMini nRF52840: зарядка TP4054/LTH7R 100 мА (перемычкой 300), делитель батареи не распаян, светодиоды перепутаны; ранние партии текли 700 мкА; в чёрных TENSTAR 6 брака из 18, советуют красные | [joric/nrfmicro: Alternatives](https://github.com/joric/nrfmicro/wiki/Alternatives) |
| Соответствие выводов Pro Micro D0…D21 → GPIO nRF52840 у nice!nano | [ZMK: arduino_pro_micro_pins.dtsi](https://github.com/zmkfirmware/zmk/blob/main/app/module/boards/nicekeyboards/nice_nano/arduino_pro_micro_pins.dtsi) |
| XIAO nRF52840: 11 выводов + 2 NFC, батарея на P0.31 через делитель, включаемый P0.14 (читать только при LOW) | [Seeed wiki](https://wiki.seeedstudio.com/XIAO_BLE/) |
| XIAO MG24: сон 1.95 мкА, батарея на PD4 (включается PD3); после EM4 может перестать прошиваться, лечится PC1 на GND при сбросе | [Seeed wiki](https://wiki.seeedstudio.com/xiao_mg24_getting_started/) |
| OLED UG-2864HSWEG01: шаг пикселя 0.17 × 0.17 мм | [даташит, разд. 1.2](hardware/datasheets/periph/wisechip-ug2864hsweg01-datasheet.pdf) |
| SuperMini / nice!nano v2: HIGH на P0.13 включает VCC, LOW выключает; на SuperMini подтяжка к VDDH держит VCC включённым (10 МОм с апреля 2024, у ранних 5.6 кОм, отсюда утечка 700 мкА) | [ZMK v2 overlay](https://github.com/zmkfirmware/zmk/blob/main/app/boards/nicekeyboards/nice_nano/nice_nano_nrf52840_zmk_2_0_0.overlay), [joric](https://github.com/joric/nrfmicro/wiki/Alternatives) |
| Батарею nice!nano v2 ZMK меряет внутренним АЦП по VDDH (`zmk,battery-nrf-vddh`), без делителя; при зарядке видно 5 В | [ZMK v2 overlay](https://github.com/zmkfirmware/zmk/blob/main/app/boards/nicekeyboards/nice_nano/nice_nano_nrf52840_zmk_2_0_0.overlay) |
| nRF52840: P0.02/03/09/10/28–31, P1.01–07, P1.10–15 только для низких частот (стандартный ток). У нас на них только DC и CS дисплея | [Raytac MDBT50Q, разд. 2.5](hardware/datasheets/mcu/raytac-mdbt50q.pdf) |
| `enclosure.scad` в OpenSCAD 2026.10.11 даёт те же объёмы деталей, что `model.py`, во всех вариантах | [tools/scad_remote.sh](tools/scad_remote.sh), 2026-12-08 |
| Готового открытого муляжа оксиметра с экраном и управлением нет; ближайшие модели и проекты | [PRIOR-ART.md](hardware/PRIOR-ART.md) |
| Пустых корпусов оксиметра на aliexpress.ru нет; целый донор стоит 99–340 ₽ | [PRIOR-ART.md](hardware/PRIOR-ART.md#корпуса-заготовки) |

## Не проверено

- Размеры платы OLED-модуля и смещение видимой области относительно панели (у продавцов разные;
  чертежа модуля не нашлось, есть только панель UG-2864).
- Высота деталей на SuperMini (заложено 1.2 мм) и вылет USB-C за край платы.
- Ток цветного OLED SSD1331: в [даташите](hardware/datasheets/periph/solomonsystech-ssd1331-datasheet.pdf)
  ток сегментов задаётся резистором IREF, готовой цифры потребления модуля нет.
- Есть ли плата защиты (PCM) у аккумуляторов 502030 в выбранных лотах.
- Модуль MAX30102: размеры платы 13×14 мм в модели, на AliExpress бывают 18–22 мм; даташит Analog
  скриптом не скачивается.
- Подсказки из чужих STEP-моделей (габарит по точкам файла, не замер): SuperMini 17.8×33.8×3.3
  ([KOMETA](https://github.com/inpudiy/KOMETA/blob/main/PCB/lib/step/SuperMini_FlatConnector.step)),
  модуль MAX30102 14×18 ([usini](https://github.com/usini/usini_kicad_sensors/blob/main/usini_sensors.pretty/MAX30102.step)),
  модуль OLED 0.96" 28×29 ([diogoalmeida34](https://github.com/diogoalmeida34/footprints-kicad/tree/main/Displays)).
  У нас в модели MAX30102 13×14: если модуль 14×18, выемка в пластине не подойдёт.
- Громкость магнитного зуммера ⌀9 на 400–900 Гц: резонанс у таких обычно 2.7–4 кГц, так что может быть тихо.
- Ток ~5 мА у OLED и 8–12 мА на весь прибор — оценки, не замеры.
- Alibaba, Made-in-China, Global Sources, Thingiverse, GrabCAD: скриптам не отвечают (капча,
  Cloudflare), там не искали.
- Не скачаны: Nordic nRF52840 PS (PDF), даташит Ebyte E73, схемы nice!nano и SuperMini в PDF
  (есть картинка схемы в [boards/](hardware/datasheets/boards/)).

## Как искать

| Что | Как | Скрипт |
|---|---|---|
| Цены aliexpress.ru | `POST https://aliexpress.ru/aer-jsonapi/v1/search` с `{"searchText": …, "page": 1}`, cookies живой сессии Firefox, заголовки Origin/Referer. Лоты в `data.productsFeed.productsV2[].snippetContainer.itemData`. Обычный HTML-поиск товаров не содержит, WebFetch уходит в цикл редиректов. Два быстрых запроса подряд дают `FAIL_SYS_USER_VALIDATE`: открыть поиск в Firefox и выдерживать 25–45 с | [tools/aer_search.sh](tools/aer_search.sh), [tools/aer_parse.py](tools/aer_parse.py) |
| 3D-модели | Printables GraphQL `searchPrints2`, MakerWorld `search-service/select/design2`; оба отвечают без авторизации | [tools/model_search.sh](tools/model_search.sh) |
| Открытые проекты | `gh search repos "<запрос>" --json fullName,stargazersCount,license,description`; лицензию и дату проверять через `gh api repos/<owner>/<repo>` (в выдаче поиска и в пересказах дата обновления бывает неверной) | — |
| Даташиты PDF | скачать и читать текст через `pypdf`; сохранённые лежат в [hardware/datasheets/](hardware/datasheets/) | — |
| OpenSCAD | на MBP-Anna (`dyr@MacBook-Pro-Anna.local`, ключ SSH, оболочка fish: команды через `/bin/bash -c`), установлен `openscad@snapshot` (обычный cask не проходит Gatekeeper) | [tools/scad_remote.sh](tools/scad_remote.sh) |

## Дальше

- Заказать 2–3 SuperMini (красные TENSTAR), OLED SSD1306 SPI 7 pin, MAX30102, LiPo 502030 с защитой;
  измерить, обновить `MEASURE` в обеих моделях, перепроверить `check`.
- Пробная печать петли и пружины.
- Проба громкости зуммера: 400 / 600 / 900 Гц и 2.7 кГц, 30 см, открыто и за стенкой ([README](hardware/README.md#звук)).
- Посмотреть механику муляжа CEBOMED (мягкий низ из TPU) и корпус tinyPulsePPG.
- Прошивка: проигрыватель сценариев и `scenario_upload` по [SCENARIOS.md](firmware/SCENARIOS.md); редактор сценариев на странице инструктора.
- Прошивка: GATT-сервис из [ALT-NRF52840.md](hardware/ALT-NRF52840.md#как-это-устроено), по желанию
  стандартный 0x1822 рядом; пульт инструктора на Web Bluetooth.
