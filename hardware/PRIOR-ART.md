# Что уже есть: 3D-модели, корпуса-заготовки, открытые проекты (проверено 2026-12-07)

Лицензия указана по странице проекта. «Нет лицензии» значит, что по умолчанию код брать нельзя:
только читать и делать своё по мотивам.

## 3D-модели

Готовой модели пальцевого оксиметра с экраном и местом под электронику не нашлось. Ближе всего
муляжи для симуляционного обучения, но у них нет ни экрана, ни электроники.

| Модель | Лицензия | Что это | Чем полезна |
|---|---|---|---|
| [SpO2 sensor prop for healthcare simulation](https://www.printables.com/model/457396-spo2-sensor-prop-for-healthcare-simulation) (Aleksandrs Oborins) | CC BY-NC | муляж пальцевого датчика: 2 половинки и ось, STL | та же задача (муляж для учений), но без экрана и пружины. Посмотреть форму и ось |
| [то же, вторая версия](https://www.printables.com/model/532505) | CC BY-NC | | |
| [Pulse Oximeter Simulation Device](https://www.printables.com/model/1643029-pulse-oximeter-simulation-device) (Call155IfYouNeed) | CC BY | корпус настольного «монитора» под кабель и датчик выше; цифры предлагается рисовать маркером | идея для пульта инструктора, нам не подходит |
| [Illuminated Pulse Oximeter Sensor – USB-Powered Training Dummy](https://www.printables.com/model/1908320-illuminated-pulse-oximeter-sensor-usb-powered-trai) (CEBOMED ÚVN, автор Rostislav Orlík) | CC BY-NC-SA | клипса-датчик для обучения: жёсткий верх, нижняя часть из TPU, пружина, красный светодиод от USB; 3MF | ближайший аналог по механике: мягкая нижняя половина из TPU и подсветка «как у настоящего». Стоит посмотреть, как сделана пружина |
| [tinyPulsePPG case3d](https://github.com/jeffmer/tinyPulsePPG/tree/master/case3d) | Unlicense | OpenSCAD-корпус и STL под ATtiny85 + MAX30102 + OLED 128×32 | единственный найденный открытый корпус «палец + OLED»; .scad можно брать целиком |
| [open-watch mechanical](https://github.com/SMotlaq/open-watch/tree/master/open-watch-mechanical) | MIT | корпус часов с MAX30102 и OLED (SolidWorks + STL) | к форме оксиметра не относится; пример размещения MAX30102 под окном |
| [Hinge Repair for Multilaser Pulse Oximeter](https://www.printables.com/model/442157-hinge-repair-for-multilaser-pulse-oximeter) | CC0 | сменная петля для бытового оксиметра, .scad | пример петли реального оксиметра, пригодится для пути A (донор) |
| [Pulse Oximetry MAX30102 & ESP32 Bracelet](https://makerworld.com/en/models/2275999) | CC BY-NC-SA | браслет под MAX30102, ESP32 и LiPo 500 мА·ч | не по форме |
| [MAX30102 clip (PROTOTYPE系列)](https://makerworld.com/en/models/1574682) | Standard Digital File License | держатель модуля MAX30102 | мелочь, можно не брать |

Ещё модели, полезные по частям (лицензии проверены 2026-12-08):

| Модель | Лицензия | Чем полезна |
|---|---|---|
| [ESP32 SuperMini Enclosure with 0.96" OLED](https://www.printables.com/model/1253667-esp32-supermini-enclosure-with-096-oled-display) (Joe Craft) | CC BY-SA | плата формата SuperMini и OLED 0.96" в одном корпусе: как закреплён модуль экрана |
| [Pro-micro nicenano nrf52840 dongle case](https://www.printables.com/model/1285346-pro-micro-nicenano-nrf52840-dongle-case) | CC0 | посадка платы Pro Micro / nice!nano и вырез USB-C |
| [OpenPuck Case (Pro Micro NRF52840)](https://www.printables.com/model/1830063-openpuck-case-pro-micro-nrf52840) | CC0 | то же, второй пример |
| [Spring hinge](https://www.printables.com/model/759250-spring-hinge) | CC0 | петля с пружиной, печатается целиком |
| [Torsion Spring](https://www.printables.com/model/380701-torsion-spring) | CC BY-NC-SA | печатная пружина кручения вместо проволочной |
| [Clamshell Parts Box](https://makerworld.com/en/models/786443) (Nick Johnson) | CC BY-SA | раскладушка на петле: геометрия петли и защёлки |
| [ESP32-C6 Touch LCD1.47 with 502030 battery case](https://makerworld.com/en/models/3093258) | MakerWorld Exclusive | укладка аккумулятора 502030, только смотреть |
| [SSD1306/SH1107 OLED Display Case](https://makerworld.com/en/models/1227573) | Standard Digital File | крепление модуля OLED на защёлках, только смотреть |
| [openoximeter/springfingerclip](https://gitlab.com/openoximeter/springfingerclip) | CERN-OHL-S v2 | клипса оксиметра на пружине от прищепки: дешёвая пружина под нашу петлю |

Thingiverse и GrabCAD закрыты Cloudflare от скриптов. Там надо искать руками:
[Thingiverse](https://www.thingiverse.com/search?q=pulse+oximeter&type=things),
[GrabCAD](https://grabcad.com/library?query=pulse%20oximeter). На Printables и MakerWorld я искал по
`pulse oximeter`, `oximeter`, `spo2`, `max30102`, `finger clip`, `pulsoximeter`.

## Корпуса-заготовки

Пустых корпусов оксиметра «без платы» на aliexpress.ru нет. Поиск
([pulse oximeter shell](https://aliexpress.ru/wholesale?SearchText=pulse+oximeter+shell),
[корпус пульсоксиметра](https://aliexpress.ru/wholesale?SearchText=корпус+пульсоксиметра),
[oximeter housing](https://aliexpress.ru/wholesale?SearchText=oximeter+housing)) выдаёт готовые
приборы, чехлы и сумки. Alibaba, Made-in-China и Global Sources отдают скриптам капчу или 403, так что
туда проверить не удалось; там корпуса обычно продают партиями от 1000 шт. по запросу.

Зато целый оксиметр стоит дешевле, чем стоил бы пустой корпус, поэтому заготовкой служит донор
(путь A в [README](README.md#два-пути)):

| Лот | Цена | Замечание |
|---|---|---|
| [LINGKUN](https://aliexpress.ru/item/1005008879341888.html) | 99 ₽ | возможно, цена по приветственной скидке |
| [AiQUE, 4-цветный экран](https://aliexpress.ru/item/1005008878720992.html) | 167 ₽ | |
| [Пальцевой оксиметр с OLED](https://aliexpress.ru/item/1005001817178843.html) | 242 ₽ | OLED, как у нас |
| [Justlang, с аккумулятором](https://aliexpress.ru/item/1005010625093924.html) | 340 ₽ | перезаряжаемый: внутри уже место под LiPo и разъём |

Перед покупкой смотреть фото разборки или отзывы: корпус на защёлках, а не на клею, и окно экрана
не меньше 22×11 мм. Что ещё смотреть в доноре, описано в [README](README.md#два-пути).
Обычные коробки ABS 60×36×25 мм тоже бывают, но без петли и окна, проще напечатать свой корпус.

## Открытые проекты

Готового открытого «муляжа оксиметра с управлением от инструктора» не нашлось. Есть симуляторы
мониторов на экране и куски, которые можно взять.

### Симуляторы для обучения

| Проект | Лицензия | Что это | Чем полезен |
|---|---|---|---|
| [Infirmary Integrated](https://github.com/tanjera/infirmary-integrated) ([сайт](http://www.infirmary-integrated.com/)) | Apache-2.0, ★81, обновлялся 2026-11 | симулятор монитора пациента, дефибриллятора и т. п. для обучения, с управлением сценарием | ближе всего к нашей задаче по смыслу: модели ритмов, формы волн SpO2, логика сценариев. Можно взять кривые и параметры |
| [Pulse Physiology Engine](https://pulse.kitware.com/) (Kitware) | Apache-2.0 | физиологическая модель: SpO2, ЧСС, давление в ответ на гипоксию, кровопотерю, лекарства | если инструктору нужен «живой» пациент, а не заданные руками цифры. Тяжёлый, считать на ноутбуке и слать значения по BLE |
| [MPSimulator](https://github.com/hankersyan/MPSimulator) | Apache-2.0, ★16, 2019 | симулятор мониторов Philips IntelliVue | пример раскладки экрана монитора |
| [signove/vital-sign-simulator](https://github.com/signove/vital-sign-simulator) | MIT, ★6, 2020 | Raspberry Pi генерирует ЭКГ для настоящих мониторов, управление из веба | схема «веб-страница → железо», но только ЭКГ |
| [Shishir3D/CPR-Feedback](https://github.com/Shishir3D/CPR-Feedback) | Unlicense, 2023 | тренажёр СЛР с обратной связью по BLE | пример учебного устройства на BLE |

### Самодельные оксиметры

| Проект | Лицензия | Железо | Чем полезен |
|---|---|---|---|
| [jeffmer/tinyPulsePPG](https://github.com/jeffmer/tinyPulsePPG) | Unlicense, ★144 | ATtiny85, MAX30102, OLED SSD1306 128×32, корпус в OpenSCAD | бегущая плетизмограмма на маленьком OLED, драйверы SSD1306 и MAX30102 без библиотек, корпус. Лицензия позволяет брать всё |
| [SMotlaq/open-watch](https://github.com/SMotlaq/open-watch) | MIT, ★271 | STM32F030, MAX30102, OLED 1.3", HC-05, TP4056, плата и корпус | полный открытый проект с платой: пример для нашей v2 |
| [coniferconifer/ESP32_MAX30102_simple-SpO2_plotter](https://github.com/coniferconifer/ESP32_MAX30102_simple-SpO2_plotter) | Apache-2.0, ★66 | ESP32, MAX30102 | простое определение пальца и SpO2 по сырым RED/IR, если захотим показывать настоящий пульс |
| [nabdh-vital-signs-prototype](https://github.com/Abdulaziz-kh-Hatem/nabdh-vital-signs-prototype) | нет лицензии, 2026-09 | AD8232 (ЭКГ), MAX30102, печатный корпус | только посмотреть корпус под MAX30102 |
| [kmakise/Oximeter](https://github.com/kmakise/Oximeter) | нет лицензии, ★236 | STM32, MAX30100/30102, экран | только посмотреть |

### Куски прошивки и софта

| Проект | Лицензия | Что берём |
|---|---|---|
| [Elgendi/PPG-Synthesis](https://github.com/Elgendi/PPG-Synthesis) | GPL-3.0 | генератор правильных и неправильных плетизмограмм (MATLAB). Код в прошивку не тащить из-за GPL; сгенерировать таблицы форм волны или взять формулы из статей, на которые он ссылается |
| [KpG782/colmi-ring-webapp](https://github.com/KpG782/colmi-ring-webapp) | MIT | пример страницы на Web Bluetooth (Next.js), которая показывает SpO2 и пульс в реальном времени: основа для пульта инструктора |
| [Adafruit_SSD1306](https://github.com/adafruit/Adafruit_SSD1306) + [Adafruit nRF52 core](https://github.com/adafruit/Adafruit_nRF52_Arduino) | BSD / смешанная (в основном LGPL) | драйвер экрана и BLE на Arduino для nRF52840 |

### Протоколы BLE-оксиметров

Нужны, если захотим, чтобы наш муляж показывался и в приложениях для настоящих оксиметров.

| Проект | Лицензия | Что описано |
|---|---|---|
| Bluetooth SIG [Pulse Oximeter Service](https://www.bluetooth.com/specifications/specs/pulse-oximeter-service-1-0-1/) | спецификация | стандартный сервис 0x1822, измерения 0x2A5E / 0x2A5F в IEEE-11073 SFLOAT. Только чтение: команды инструктора всё равно идут в нашем собственном сервисе |
| [nglessner/o2ring-s-protocol](https://github.com/nglessner/o2ring-s-protocol) | MIT | разобранный протокол Wellue O2Ring-S, с реализацией на Python |
| [farolone/wellue-o2ring-protocol](https://github.com/farolone/wellue-o2ring-protocol) | MIT | протокол старого O2Ring |
| [zh2x/BCI_Protocol](https://github.com/zh2x/BCI_Protocol) | нет лицензии | PDF протокола BerryMed (BLE и USB) от производителя |

## Что из этого следует

- Корпус остаётся своим. По механике полезно посмотреть
  [муляж CEBOMED](https://www.printables.com/model/1908320-illuminated-pulse-oximeter-sensor-usb-powered-trai)
  (мягкий низ из TPU) и [tinyPulsePPG](https://github.com/jeffmer/tinyPulsePPG/tree/master/case3d).
- Для 1–2 штук дешевле взять донора за 100–250 ₽, чем искать пустой корпус.
- В прошивке пригодятся отрисовка плетизмограммы из tinyPulsePPG, формы волн из Infirmary Integrated
  и, по желанию, стандартный сервис 0x1822 рядом с нашим сервисом управления.
- Пульт инструктора можно начать с примера Web Bluetooth из colmi-ring-webapp.
