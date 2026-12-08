# MCU и модули для v2: спецификации и обвязка

**Дата сбора:** 2026-12-08

## Список файлов

| Файл | Компонент | Документ | Источник | Дата |
|------|-----------|----------|----------|------|
| `raytac-mdbt50q.pdf` | Raytac MDBT50Q-1MV2 / MDBT50Q-P1MV2 | Datasheet v.L (May 2023) | https://www.raytac.com | 2026-12-08 |
| `seeed-xiao-nrf52840-sense-v1.1-schematic.pdf` | Seeed XIAO nRF52840 Sense | Schematic v1.1 | https://files.seeedstudio.com | 2026-12-08 |
| `espressif-esp32-c3-datasheet.pdf` | ESP32-C3 | Datasheet | https://www.espressif.com | 2026-12-08 |
| `nordic-nrf52840-qiaa-config1-schematic.pdf` | nRF52840 QIAA | Reference schematic Config1 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config2-schematic.pdf` | nRF52840 QIAA | Reference schematic Config2 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config3-schematic.pdf` | nRF52840 QIAA | Reference schematic Config3 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config4-schematic.pdf` | nRF52840 QIAA | Reference schematic Config4 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config5-schematic.pdf` | nRF52840 QIAA | Reference schematic Config5 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config6-schematic.pdf` | nRF52840 QIAA | Reference schematic Config6 | Nordic reference layout v1.3 | 2026-12-08 |
| `nordic-nrf52840-qiaa-config7-schematic.pdf` | nRF52840 QIAA | Reference schematic Config7 | Nordic reference layout v1.3 | 2026-12-08 |

## Не удалось загрузить

- **Nordic nRF52840 Product Specification** — основная спецификация чипа. Попытки через docs.nordicsemi.com, GitHub (LFS), архивы форумов, SparkFun CDN — везде 403/404 или HTML-заглушки. Информация доступна в Raytac MDBT50Q datasheet (выдержки из PS v1.7) и в онлайн-версии на сайте Nordic.
- **nice!nano v2 schematic** — ссылка на https://nicekeyboards.com/docs/nice-nano/ ведёт на PNG, PDF не опубликован
- **SuperMini nRF52840 schematic** — в репозиториях joric/nrfmicro и GitHub файлы в LFS, все попытки скачивания дали HTML-ошибки
- **Adafruit nRF52840 Feather schematic** — файлы в GitHub LFS, доступ заблокирован
- **EFR32MG24, nRF54L15, WCH CH582 datasheets** — все прямые ссылки на производителей возвращали HTML-заглушки
- **Holyiot 18010, Minew MS88SF2** — сайты производителей заблокировали скачивание

---

## Обвязка: nRF52840 (на базе Raytac MDBT50Q и Nordic reference schematics)

**Источники:** `raytac-mdbt50q.pdf` (стр. 35-46 Chapter 8: Reference Circuit), `nordic-nrf52840-qiaa-config*-schematic.pdf`

### Питание

1. **VDDH (High-voltage supply, pin 30):**
   - Диапазон: **2.5-5.5V** (PS v1.7, Operating Conditions)
   - Режим для LiPo: **VDDH = 3.7V** прямо с аккумулятора (High-Voltage Mode)
   - Если Vin < 3.6V: подключать на **VDD**, а VDDH не использовать (Reg0 disabled mode, стр. 40)

2. **VDD (Core supply, pin 28):**
   - Диапазон: **1.7-3.6V**, **номинал 3.0V**
   - Выходной фильтр: **10 µF** керамический конденсатор на VDD рядом с чипом

3. **DCDC (Reg0 DC/DC converter output, pin 31):**
   - Режим DC/DC: индуктор **10 µH** (0603, IDC,min = 80mA, ±20%) между DCCH и GND
   - Конденсатор **10 µF** на DCCH (стр. 36: C11 10µF)
   - Режим LDO: индуктор не нужен, DCCH оставить **NC** (стр. 38)

4. **VBUS (USB 5V input, pin 32):**
   - Если USB используется: **VBUS = 5V**, резистор ~100-500Ω (стр. 42: R32 open/0Ω)
   - Если USB не используется: **оставить NC**, пины D+/D- тоже NC (стр. 46)

5. **DEC4, DEC1-DEC6:**
   - **DEC4 (pin 61)**: 100 nF (для build code ниже Fxx был нужен конденсатор, сейчас Nordic says "Not required for build code Fxx and later" per reference layout v1.3)
   - Раньше требовались decoupling caps на VDD. Сейчас в reference schematics config1-7 нет отдельных DEC-конденсаторов, только общая развязка VDD.

6. **Decoupling:**
   - Общее правило: **100 nF + 10 µF** как можно ближе к каждому VDD/VDDH пину чипа (стр. 36-46)
   - Raytac: C11=10µF, C24=10µF, C25=10µF (на VDDH), C29=10µF (REG0 output)

### DC/DC включен (Reg0 DC/DC mode, стр. 36-37)

- Используется когда **VDDH ≥ 3.6V** (с LiPo ~3.7V)
- Индуктор L4: **10µH, 0603, IDC,min = 80mA, ±20%** (между DCCH и GND)
- Конденсаторы: 10µF на DCCH (C11), 10µF на VDDH (C24), decoupling на VDD (C25=10µF)
- Преимущество: эффективнее по энергии, меньше ток покоя

### Reg0 LDO mode (стр. 38-39)

- Если нужна простота или нет места под индуктор
- **Индуктор НЕ нужен**, DCCH оставить NC
- Только конденсаторы: 10µF на VDDH, decoupling на VDD
- Менее эффективен по энергии

### Reg0 disabled (стр. 40-41)

- Когда **VDDH < 3.6V**
- Питание **напрямую на VDD**, VDDH подключить к той же шине
- **Индуктор не нужен**, decoupling caps остаются

### Кварцы

1. **32 MHz (XC1, pins XC1/XC2):**
   - **Встроен в модуль MDBT50Q** — внешний не нужен
   - Если делать на чистом nRF52840 QIAA: 32 MHz кварц + load capacitors (обычно 8-12 pF каждый)

2. **32.768 kHz (XL1/XL2, pins P0.00/P0.01, pins 17-18):**
   - **Опционально** — можно использовать внутренний RC (±500 ppm)
   - Если нужна высокая точность (Bluetooth timing, low-power RTC): внешний 32.768 kHz + load caps (~6-12 pF)
   - Raytac schematic: X2 = 32.768 kHz, C12 = 12pF, C13 = 12pF (стр. 36-46)
   - **Если не используется**: удалить X2, C12, C13 (note на стр. 35)

### NFC (опционально)

- Пины: **P0.09 (NFC1, pin 52), P0.10 (NFC2, pin 54)**
- Raytac reference circuit (стр. 36): NFC1 (antenna connector) + C19, C21 (tuning caps)
- **Если NFC не используется**: удалить NFC1, C19, C21; пины оставить NC или использовать как GPIO (**но осторожно:** это low-frequency I/O only, см. раздел GPIO ниже)

### USB

- Пины: **D+ (pin 35), D- (pin 34), VBUS (pin 32)**
- **Если USB используется** (стр. 42-43):
  - VBUS подключить к USB 5V через резистор (R32=0Ω или open)
  - D+/D- напрямую на USB линии (возможно с ESD protection)
- **Если USB не используется** (стр. 46):
  - D+, D-, VBUS оставить **NC** (not connected)

### GPIO low-frequency only (standard drive, near radio)

Nordic размещает некоторые GPIO близко к радиотракту, и использовать их можно **только для низкочастотных сигналов (≤ 10 kHz)**.  
SPI, I2C, UART, PWM — **НЕ низкочастотные** (Raytac DS стр. 17, раздел 2.6).

**Список low-frequency-only GPIO** (из pin assignment, стр. 14-17):
- **P1.10, P1.11, P1.12, P1.13, P1.14, P1.15** (pins 3-8)
- **P0.03, P0.29, P0.02, P0.31, P0.28, P0.30** (pins 9-14, также ADC)
- **P1.02** (pin 50)
- **P0.09 (NFC1), P0.10 (NFC2)** (pins 52, 54)
- **P1.04, P1.06, P1.07, P1.05, P1.03, P1.01** (pins 56-61)

Для SPI/I2C/UART/PWM использовать другие пины.

### NFC-пины (P0.09, P0.10)

- По умолчанию сконфигурированы **для NFC**.
- Если NFC не используется, их **можно** сконфигурировать как GPIO **программно**, но они остаются **low-frequency I/O only**.
- Режим GPIO настраивается в firmware (register UICR.NFCPINS).

### Антенна и согласование

- **MDBT50Q-1MV2:** встроенная **chip antenna** (Raytac datasheet, Chapter 7, peak gain ~ -1 dBi @ 2450 MHz, efficiency ~26-29%)
- **MDBT50Q-P1MV2:** встроенная **PCB antenna** (peak gain ~0 dBi, efficiency ~31-37%)
- **Внешнее согласование не требуется** — модуль уже содержит matching network
- **Keep-out area:** под антенной **NO ground plane** на ВСЕХ слоях (стр. 11-12), минимум 10.5 × 3.8 mm
- **Via holes** в ground-зоне вокруг модуля: как можно больше, особенно по углам (стр. 12)

### Reset

- **nRESET (pin 40, совмещён с P0.18):**
  - Можно использовать как **system RESET** (active low)
  - Pull-up резистор **внутренний** (обычно внешний не нужен, но можно добавить ~10-47 kΩ)
  - Кнопка reset: между nRESET и GND через switch
- Режим configurable — можно отключить функцию reset и использовать P0.18 как GPIO

### SWD (отладка и программирование)

- **SWDIO (pin 51), SWDCLK (pin 53)**
- Нужны для прошивки и отладки (J-Link, nRF52 DK и т.п.)
- **Pull-up на SWDIO** обычно внутренний; внешний ~10-47 kΩ опционально
- 10-pin Cortex Debug connector (или Tag-Connect)

### Опционально: QSPI (для внешней flash)

Пины (стр. 16):
- **P0.19 (SCK), P0.20, P0.21, P0.22, P0.23, P1.00** — recommended for QSPI
- **P0.18 (CSN, nRESET)** — если reset функция не используется

Если не нужен внешний flash, пины использовать как GPIO.

### Список обязательных внешних компонентов (для nRF52840 на нашей плате v2)

1. **Питание от LiPo 3.7V (Reg0 DC/DC enabled):**
   - 1× индуктор 10µH, 0603, 80mA+ (L4)
   - 4× конденсатор 10µF (C11, C24, C25, C29) — на VDDH, VDD, DCCH
   - Дополнительные decoupling caps 100 nF возле каждого VDD пина (опционально, но рекомендуется)

2. **Кварц 32.768 kHz** (X2, C12, C13) — **опционально**, если нужна высокая точность; иначе можно использовать внутренний RC

3. **USB:** если не используется — ничего; если используется — ESD protection диоды (опционально), резисторы на D+/D- (опционально)

4. **NFC:** если не используется — ничего (удалить NFC1, C19, C21)

5. **Reset button** (опционально): switch между nRESET (pin 40) и GND

6. **SWD connector** (обязательно для прошивки): 10-pin Cortex Debug или Tag-Connect

7. **Antenna keep-out area:** обеспечить NO ground на всех слоях в зоне антенны

---

## Ebyte E73-2G4M08S1C (модуль на nRF52840)

Даташит модуля не скачан: по ссылке с cdebyte.com лежал PDF антенны 4G, я его удалил. Нужен PDF с [страницы модуля](https://www.cdebyte.com/products/E73-2G4M08S1C).

Эталонные разводки Nordic (архив Altium, 15 МБ) в репозиторий не кладу: [nRF52840 reference layout](https://www.nordicsemi.com/Products/nRF52840/Download).

## Обвязка: Raytac MDBT50Q (готовый модуль)

**Источник:** `raytac-mdbt50q.pdf` Chapter 8 Reference Circuit (стр. 35-46)

Модуль **уже содержит**:
- nRF52840 чип (aQFN73 package)
- 32 MHz кварц
- RF DC/DC inductor (Reg1, для радио)
- Antenna (chip или PCB)
- Matching network

**Внешние компоненты:**
- Всё то же, что для голого nRF52840 выше (Reg0 DC/DC inductor, decoupling caps, 32.768 kHz кварц опционально, USB/NFC опционально, reset, SWD)

**7 reference configurations** (config1-7, стр. 36-46):
1. **Config1:** Reg0 DC/DC enabled, USB powered, 32.768k external
2. **Config2:** Reg0 LDO mode, USB powered
3. **Config3:** Reg0 DC/DC and LDO disabled (VDD < 3.6V), USB disabled
4. **Config4-5:** USB powered варианты
5. **Config6-7:** Alternative topologies

**Footprint и layout guidelines:**
- Recommended solder pad layout (стр. 9-10)
- NO ground pad в зоне антенны (стр. 11-12)
- Via holes вокруг модуля в ground-зоне (стр. 12)
- Module towards the edge of PCB для лучшего RF performance

---

## Обвязка: Seeed XIAO nRF52840 Sense (для справки)

**Источник:** `seeed-xiao-nrf52840-sense-v1.1-schematic.pdf`

**Содержит:**
- nRF52840 в WLCSP package (не aQFN, а CSP)
- 32 MHz кварц: внешний
- 32.768 kHz кварц: **да, есть** (Y2)
- DC/DC inductor (L1 для Reg0)
- USB-C connector (прямое подключение D+/D-)
- LiPo charge circuit (возможно, BQ25100 или аналог)
- 6-axis IMU (LSM6DS3TR-C)
- PDM microphone (MSM261D3526H1CPM)
- Qwiic/STEMMA QT connector (I2C)
- RGB LED (WS2812B-Mini)
- User button, reset button

**Обвязка питания:**
- LiPo вход → charge IC → 3.3V LDO → VDD
- VDDH подключен к LiPo (3.7V)
- Reg0 DC/DC: inductor L1 (точное значение нужно читать из BOM)

**GPIO assignment:**
- SWD pads на обратной стороне
- NFC пины не выведены (используются как GPIO или вообще не используются)

**Выводы для нашего проекта:**
- Показывает типичную compact интеграцию nRF52840 на малом форм-факторе
- Подтверждает необходимость Reg0 inductor + decoupling caps
- 32.768k используется (high accuracy RTC/BLE timing)

---

## Обвязка: ESP32-C3 (для сравнения)

**Источник:** `espressif-esp32-c3-datasheet.pdf`

**Основные характеристики:**
- RISC-V 32-bit, single-core, 160 MHz
- Wi-Fi 802.11 b/g/n (2.4 GHz), BLE 5.0
- Flash: внешняя (via SPI/QSPI)
- RAM: 400 KB SRAM
- Питание: 3.0-3.6V

**Внешние компоненты:**
- 40 MHz кварц (обязательно для Wi-Fi)
- Flash chip (обычно 4+ MB)
- Decoupling caps: много (~10× 100nF + 10µF по питанию)
- Antenna matching network (или готовый RF модуль)
- USB: может работать на встроенном USB Serial/JTAG (нативно, не через переходник)
- ESD diodes на USB линиях (рекомендуется)
- Antenna: chip, PCB trace или IPEX connector с PI-network (стр. 23-24 datasheet, layout guide)

**Не рекомендуется** для нашего проекта: нет hardware криптографии, Wi-Fi избыточен для BLE-only устройства, больше потребляет.

---

## Недостающие критически важные документы

1. **Nordic nRF52840 Product Specification** (PS v1.0-v1.11) — основная спецификация чипа с полными electrical characteristics, timing, DC/DC formulas, GPIO capabilities. Нужна для финального выбора inductor/cap values и timing constraints.
   
2. **Ebyte E73-2G4M08S1C datasheet** — правильный datasheet модуля (не антенны). Нужен для pinout, рекомендуемой обвязки, footprint.

3. **nice!nano v2, SuperMini nRF52840 schematics** — для сравнения с текущей платой и проверки того, что мы ничего не забыли в обвязке.

## Выводы: 5 самых важных фактов для v2 платы

1. **DC/DC inductor обязателен при питании от LiPo 3.7V:** 10 µH, 0603, IDC,min ≥ 80 mA, ±20% между DCCH (pin 31) и GND. Без него эффективность падает в LDO режиме.

2. **10 µF decoupling caps на VDDH, VDD, DCCH:** минимум 4 штуки (C11, C24, C25, C29 в Raytac reference), плюс дополнительные 100 nF caps у каждого VDD пина для RF noise filtering.

3. **Low-frequency GPIO restriction:** пины P1.10-P1.15, P0.02-P0.03, P0.28-P0.31, P1.01-P1.07, NFC (P0.09, P0.10) — ТОЛЬКО для сигналов ≤10 kHz. Не использовать для SPI/I2C/UART/PWM. Это ограничение аппаратное (размещение рядом с радио).

4. **NFC pins (P0.09, P0.10):** по умолчанию NFC, можно сконфигурировать как GPIO программно (UICR.NFCPINS), но остаются low-frequency only. Если NFC не используется — удалить внешние NFC компоненты (antenna matching caps).

5. **Antenna keep-out area:** под антенной модуля (chip или PCB) NO ground plane на ВСЕХ слоях PCB. Via holes вокруг модуля в ground-зоне для RF return path. Модуль размещать ближе к краю платы для лучшего RF performance.
