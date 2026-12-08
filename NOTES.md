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
| Готового открытого муляжа оксиметра с экраном и управлением нет; ближайшие модели и проекты | [PRIOR-ART.md](hardware/PRIOR-ART.md) |
| Пустых корпусов оксиметра на aliexpress.ru нет; целый донор стоит 99–340 ₽ | [PRIOR-ART.md](hardware/PRIOR-ART.md#корпуса-заготовки) |

## Не проверено

- Размеры платы OLED-модуля и смещение видимой области относительно панели (у продавцов разные).
- Высота деталей на SuperMini (заложено 1.2 мм) и вылет USB-C за край платы.
- Полярность отключения VCC выводом P0.13 у конкретного клона: у nice!nano v1 HIGH = выкл., по
  joric у клонов LOW = выкл.
- Ток цветного OLED SSD1331: даташит не открылся.
- Есть ли плата защиты (PCM) у аккумуляторов 502030 в выбранных лотах.
- Модуль MAX30102: размеры платы 13×14 мм в модели, на AliExpress бывают 18–22 мм.
- Ток ~5 мА у OLED и 8–12 мА на весь прибор — оценки, не замеры.
- `enclosure.scad` после добавления вариантов не прогонялся в OpenSCAD.
- Alibaba, Made-in-China, Global Sources, Thingiverse, GrabCAD: скриптам не отвечают (капча,
  Cloudflare), там не искали.

## Как искать

| Что | Как | Скрипт |
|---|---|---|
| Цены aliexpress.ru | `POST https://aliexpress.ru/aer-jsonapi/v1/search` с `{"searchText": …, "page": 1}`, cookies живой сессии Firefox, заголовки Origin/Referer. Лоты в `data.productsFeed.productsV2[].snippetContainer.itemData`. Обычный HTML-поиск товаров не содержит, WebFetch уходит в цикл редиректов. Два быстрых запроса подряд дают `FAIL_SYS_USER_VALIDATE`: открыть поиск в Firefox и выдерживать 25–45 с | [tools/aer_search.sh](tools/aer_search.sh), [tools/aer_parse.py](tools/aer_parse.py) |
| 3D-модели | Printables GraphQL `searchPrints2`, MakerWorld `search-service/select/design2`; оба отвечают без авторизации | [tools/model_search.sh](tools/model_search.sh) |
| Открытые проекты | `gh search repos "<запрос>" --json fullName,stargazersCount,license,description`; лицензию и дату проверять через `gh api repos/<owner>/<repo>` (в выдаче поиска и в пересказах дата обновления бывает неверной) | — |
| Даташиты PDF | скачать и читать текст через `pypdf` | — |

## Дальше

- Заказать 2–3 SuperMini (красные TENSTAR), OLED SSD1306 SPI 7 pin, MAX30102, LiPo 502030 с защитой;
  измерить, обновить `MEASURE` в обеих моделях, перепроверить `check`.
- Пробная печать петли и пружины.
- Посмотреть механику муляжа CEBOMED (мягкий низ из TPU) и корпус tinyPulsePPG.
- Прошивка: GATT-сервис из [ALT-NRF52840.md](hardware/ALT-NRF52840.md#как-это-устроено), по желанию
  стандартный 0x1822 рядом; пульт инструктора на Web Bluetooth.
