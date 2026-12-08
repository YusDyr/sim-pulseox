# Какие бывают платы и экраны (проверено 2026-12-07)

Цены в рублях взяты со страниц поиска [aliexpress.ru](https://aliexpress.ru) 2026-12-07, без доставки.
Это цена самого дешёвого варианта в лоте: часто 1 шт. без гребёнки, иногда по скидке. Перед заказом
открыть карточку и проверить вариант. Все лоты собраны в [SOURCING.md](SOURCING.md#цены-на-aliexpressru-в-рублях).

## Экран: OLED экономичнее TFT в ~4 раза

У IPS TFT подсветка светит на весь экран, даже когда картинка почти чёрная. Ток OLED растёт с числом
горящих пикселей. На нашем экране горят только цифры, тонкая линия графика и столбик PI, это ~15–25 %
площади.

| Экран | Разрешение, цвет | Видимая область, мм | Ток | Цена | Источники |
|---|---|---|---|---|---|
| **0.96" IPS TFT, ST7735S** (сейчас в модели) | 80×160, 65K цветов | 21.70×10.80 | подсветка **23.4 мА** при любой картинке; при 50 % ШИМ ~12 мА | [63–111 ₽](https://aliexpress.ru/wholesale?SearchText=0.96+ips+80x160+st7735) | [lcdwiki MSP0961](http://www.lcdwiki.com/0.96inch_IPS_Module) |
| **0.96" OLED, SSD1306** | 128×64, белый / синий / жёлто-синий | **21.744×10.864**, то есть окно корпуса подходит без изменений | 23.1 мА, если горят все 100 % пикселей; **~5 мА** на нашей картинке (оценка); сон 1–5 мкА | [101–148 ₽](https://aliexpress.ru/wholesale?SearchText=0.96+oled+ssd1306) | [даташит панели UG-2864HSWEG01](https://cdn-shop.adafruit.com/datasheets/UG-2864HSWEG01.pdf) (IBAT, внутренний DC/DC) |
| 0.91" OLED, SSD1306 | 128×32, белый / синий | ~22×5.6 (не проверено) | меньше 0.96" | [95–120 ₽](https://aliexpress.ru/wholesale?SearchText=0.91+oled+128x32) | — |
| 0.95" цветной OLED, SSD1331 | 96×64, 65K цветов | ~20×13.4 | **не проверено**: даташит не открылся | [432–1029 ₽](https://aliexpress.ru/wholesale?SearchText=0.96+color+oled+ssd1331) | [лот с панелью UG-9664HDDAG01](https://aliexpress.ru/item/32884147026.html) |
| Sharp Memory LCD LS013B7DH05 | 144×168, отражающий ч/б | ~23×27 | единицы мкА | [1799 ₽](https://aliexpress.ru/item/1005011844685398.html) | [Adafruit 3502](https://www.adafruit.com/product/3502) (похожий Sharp) |

Мой выбор — **0.96" OLED SSD1306 с SPI (7 выводов)**:
- Он экономичнее всех вариантов, кроме Sharp, и стоит дешевле 150 ₽.
- Видимая область та же, поэтому окно в крышке не меняется.
- Так выглядят и многие настоящие пальцевые оксиметры.
- Я прогнал проверку `model.py check` (варианты `supermini-oled` и `xiao-oled`) с панелью 26.70×19.26×1.45 и платой модуля ~27.3×27.8 мм: пересечений нет. Размер платы взят по типичным лотам, его надо измерить.

Минусы:
- **Один цвет.** У жёлто-синего варианта цвет зашит в строки: верхние 16 строк жёлтые, остальные синие. Красить цифры в красный при тревоге не получится, тревога будет миганием и писком.
- **Выгорание.** Статичные цифры со временем выжигаются. Помогает сдвиг картинки на 1–2 пикселя раз в минуту и сон экрана, когда палец вынут.
- **Меньше пикселей:** 128×64 против 160×80. Макет экрана надо перерисовать.

Цветной SSD1331 нужен, только если важны красные цифры. Он дороже в 4–7 раз, а потребление я не проверил.
Sharp отпадает: без внешнего света его не видно, и выглядит он не как оксиметр.

Ток всего прибора на занятии с OLED: 8–12 мА против 13–25 мА с TFT, то есть ~20–30 ч на 250 мА·ч.
Это оценка, а не измерение. Как считались остальные части, описано в [ALT-NRF52840.md](ALT-NRF52840.md#питание).

## С OLED хватает и XIAO без Plus

SPI-OLED на 7 выводов не требует отдельного вывода подсветки (BLK). Нужны 10 линий:
- кнопка и зуммер;
- MAX30102: INT, SDA, SCL;
- экран: SCK, MOSI, RES, DC, CS.

У обычной XIAO 11 выводов, так что Plus больше не обязательна, и один вывод остаётся в запасе.
Если взять OLED по I²C на одной шине с MAX30102, линий будет 5. Но полный кадр по I²C на 400 кГц
идёт ~25 мс, поэтому график придётся обновлять только полосой.

## Платы с BLE

| Плата | Чип | Размер, мм | GPIO | Зарядка LiPo | Замер батареи | Сон | Цена на aliexpress.ru | Источники |
|---|---|---|---|---|---|---|---|---|
| **Seeed XIAO nRF52840** | nRF52840 | 21×17.8 | 11 (+2 NFC) | BQ25101, 50/100 мА | P0.31 через делитель, включается P0.14 | < 5 мкА | [1262 ₽](https://aliexpress.ru/item/1005013003366124.html) | [Seeed wiki](https://wiki.seeedstudio.com/XIAO_BLE/) |
| Seeed XIAO nRF52840 Plus | nRF52840 | 21×17.8 | 20 | то же | то же | < 5 мкА | [2091 ₽](https://aliexpress.ru/item/1005012995445672.html) | [Seeed wiki](https://wiki.seeedstudio.com/XIAO_BLE/) |
| **Seeed XIAO MG24** | Silicon Labs EFR32MG24 | 21×17.8 | 19 | есть, ток не указан | PD4, включается PD3 | 1.95 мкА | [1040–1430 ₽](https://aliexpress.ru/wholesale?SearchText=xiao+mg24) | [Seeed wiki](https://wiki.seeedstudio.com/xiao_mg24_getting_started/), [Arduino-ядро Silicon Labs](https://github.com/SiliconLabs/arduino) |
| Seeed XIAO nRF54L15 | nRF54L15 | 21×17.8 | — | — | — | — | [1259–2609 ₽](https://aliexpress.ru/item/1005010314087043.html) | новый чип, поддержка только в Zephyr / nRF Connect SDK; не проверял |
| **SuperMini nRF52840** (клон nice!nano v2: TENSTAR, HZWDONE, AITEWIN…) | nRF52840 | ~18×33 (формат Pro Micro) | 21 | TP4054 / LTH7R, 100 или 300 мА | делитель на плате **не распаян**; хватает внутреннего замера VDDH ([ZMK](https://github.com/zmkfirmware/zmk/blob/main/app/boards/nicekeyboards/nice_nano/nice_nano_nrf52840_zmk_2_0_0.overlay)), делитель из 2 резисторов по желанию | ~20 мкА в исправных партиях | [290–380 ₽](https://aliexpress.ru/item/1005006282506884.html) | [joric/nrfmicro: Alternatives](https://github.com/joric/nrfmicro/wiki/Alternatives), [nice!nano](https://nicekeyboards.com/docs/nice-nano/) |
| 52840nano V2 («Vebo») | nRF52840 | формат Pro Micro | больше, чем у SuperMini | LP4057; LDO AP2122, VCC выключается P0.13 (HIGH = вкл.), как у nice!nano v2 | как у SuperMini, по VDDH | не проверено | по названию на aliexpress.ru не находится, в выдаче [`52840nano`](https://aliexpress.ru/wholesale?SearchText=52840nano) клоны Pro Micro за 209–409 ₽; на .com [$3.90–9](https://aliexpress.com/item/1005006161330395.html) | [joric: 52840nano V2](https://github.com/joric/nrfmicro/wiki/Alternatives#52840nano-v2) («on par with SuperMini with even more GPIO»). Встаёт на место SuperMini без изменений корпуса |
| Super nRF52840 (Nologo) | nRF52840 | 21×17.8 (формат XIAO) | 11 + 7 снизу (P0.31, P0.15, P0.19, P1.01, P1.03, P1.07, P1.05) | есть, микросхема не указана | не указан | не проверено | ссылка в README ведёт на китайский README, лот не нашёл | [NologoTech/Super-nRF52840](https://github.com/NologoTech/Super-nRF52840): [схема](datasheets/boards/nologo-super-nrf52840-schematic.png), [STEP](https://github.com/NologoTech/Super-nRF52840/blob/main/hardware/Super-NRF52840.step). Замена XIAO с загрузчиком XIAO, для варианта `xiao-*` |
| WeAct CH582F / CH592F | WCH RISC-V, BLE 5.3/5.4 | ~ 20×40 (не проверено) | ~20 | нет | нет | — | [143–171 ₽](https://aliexpress.ru/item/1005006117859297.html) | [WeAct WCH-BLE-Core](https://github.com/WeActStudio/WeActStudio.WCH-BLE-Core) |
| ESP32-C3 SuperMini | ESP32-C3 | ~22.5×18 (не проверено) | ~13 (не проверено) | нет | нет | 5 мкА (deep sleep) | [158–282 ₽](https://aliexpress.ru/item/1005006406538478.html) | [даташит ESP32-C3](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf) |
| ESP32-C6 SuperMini | ESP32-C6 | ~22.5×18 | — | нет | нет | — | [260–409 ₽](https://aliexpress.ru/item/1005009516652135.html) | — |

Радио: у nRF52840 пиковый ток 4.8 мА на передачу (0 дБм) и 4.6 мА на приём, в System OFF 0.4 мкА
([спецификация Nordic](https://docs.nordicsemi.com/bundle/ps_nrf52840/page/keyfeatures_html5.html)). У ESP32-C3 активный приём
84 мА ([даташит](https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf), раздел 5.6, RX 802.11b/g/n;
для BLE отдельной цифры там нет). BLE на ESP32 поэтому разряжает батарею в разы быстрее.

Что из этого следует:

- **XIAO nRF52840 без Plus с OLED** — запасной вариант, если SuperMini подведёт. Корпус и компоновка не меняются. Есть
  зарядка и замер батареи. Ядро Arduino и примеры BLE-периферии от Adafruit Bluefruit. Стоит 1262 ₽,
  а Plus 2091 ₽.
- **XIAO MG24** стоит ~1040–1430 ₽, у него тот же размер и сон ещё ниже. Минусы: меньше готовых
  примеров, только Arduino-ядро Silicon Labs, ток зарядки не указан. На вики Seeed предупреждают,
  что после сна EM4 плата может перестать прошиваться; лечится PC1 на GND при сбросе. Брать вторым,
  если nRF не найдётся.
- **SuperMini nRF52840** — самый дешёвый nRF, ~300 ₽, и **с v0.3 основной вариант**. Плата 33 мм длиной
  встала над аккумулятором и MAX30102, USB-C выведен в торец за петлёй ([README](README.md#компоновка-вариант-b)).
  Партии разные: в ранних утекало 700 мкА в выключенном состоянии, в чёрных TENSTAR было 6 брака из 18.
  Автор [nrfmicro](https://github.com/joric/nrfmicro/wiki/Alternatives) советует красные TENSTAR.
  Годится для пульта инструктора или для дешёвой второй версии корпуса.
- **WCH CH582F / CH592F** очень дешёвые, ~150 ₽. Но на плате нет зарядки, а BLE пишется только
  на SDK WCH (MounRiver), без Arduino. Не стоит возни.
- **ESP32-C3 / C6 SuperMini**: нет зарядки, а радио на приёме берёт в ~18 раз больше тока (84 против 4.6 мА). Не подходят.
- Не влезают в корпус: [Adafruit Feather nRF52840](https://www.adafruit.com/product/4062) (51×23),
  [Arduino Nano 33 BLE](https://store.arduino.cc/products/arduino-nano-33-ble) (45×18). У
  [ItsyBitsy nRF52840](https://www.adafruit.com/product/4481) нет зарядки.
- На STM32WB55 и EFR32BG22 на aliexpress.ru подходящих маленьких плат с зарядкой
  ([поиск](https://aliexpress.ru/wholesale?SearchText=stm32wb55+board),
  [поиск](https://aliexpress.ru/wholesale?SearchText=efr32bg22+board)) нет, только модули и отладочные наборы.

## Стоимость одного прибора, ₽ (aliexpress.ru, без доставки)

| Позиция | XIAO nRF52840 + OLED | XIAO nRF52840 Plus + TFT | SuperMini nRF52840 + OLED |
|---|---|---|---|
| Плата | 1262 | 2091 | 290 |
| Экран | ~110–150 | ~65–110 | ~110–150 |
| [MAX30102](https://aliexpress.ru/wholesale?SearchText=max30102) | ~110 | ~110 | ~110 |
| [LiPo 502030 250 мА·ч](https://aliexpress.ru/wholesale?SearchText=lipo+502030) | ~300 | ~300 | ~300 |
| Мелочь (зуммер, транзистор, кнопка, винты, ось, пружина, провод, пластик) | ~200–300 | ~200–300 | ~250–350 (ещё делитель) |
| **Итого** | **≈ 2000–2100** | **≈ 2800–2900** | **≈ 1050–1200** |
