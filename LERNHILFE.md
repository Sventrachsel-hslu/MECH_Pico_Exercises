# MECH Steuerungstechnik — Prüfungsvorbereitung

> Zusammenfassung aller drei Foliensätze mit Codebeispielen und Prüfungsfragen.
> Hardware: Raspberry Pi Pico W (RP2040) | Sprache: MicroPython

---

## Inhaltsverzeichnis

1. [Thema 1: Mikrocontroller & Kommunikation](#thema-1)
2. [Thema 2: Echtzeitsysteme & Nebenläufigkeit](#thema-2)
3. [Thema 3: Softwareentwicklung](#thema-3)
4. [Kurzreferenz: Pin-Belegung & Formeln](#kurzreferenz)

---

## Thema 1: Mikrocontroller & Kommunikation mit der Aussenwelt {#thema-1}

### 1.1 Was ist ein Mikrocontroller?

Ein **Mikrocontroller (µC / MCU)** ist ein Halbleiterchip, der auf einem einzigen Chip enthält:
- CPU (Recheneinheit)
- Programmspeicher (Flash)
- Datenspeicher (RAM)
- Peripherien (GPIO, ADC, SPI, I2C, UART, PWM, Timer, ...)

**Unterschied zu Desktop-Prozessoren:**

| Merkmal | Mikrocontroller | Desktop-CPU |
|---|---|---|
| Peripherie | integriert | extern (Mainboard) |
| Betriebssystem | keines / RTOS | Linux/Windows |
| Einsatz | dedizierte Aufgabe | allgemein |
| Leistung | wenige MHz–GHz | GHz |
| Kosten | Cent bis Franken | Fr. 100+ |

**Prüfungsfrage:** *Warum eignen sich Mikrocontroller besser als Desktop-CPUs für Sensor-Aktor-Systeme?*
> Weil alle benötigten Peripherien (ADC, GPIO, Timer) integriert sind, was Kosten, Platz und Energie spart. Desktop-CPUs brauchen externes Mainboard und Betriebssystem.

---

### 1.2 Grundstruktur: Superloop (Embedded Applikation)

Embedded-Programme laufen **einmal gestartet, nie gestoppt** → Endlosschlaufe.

```python
# Grundstruktur jeder Embedded Applikation
from machine import Pin
import time

# 1. Hardware initialisieren (einmalig)
led = Pin(0, Pin.OUT)

# 2. Endlosschlaufe (Superloop)
while True:
    led.toggle()
    time.sleep(0.5)
```

**Gedrosselte Verarbeitung** (spart Energie, verhindert Überlast):
```python
while True:
    # Aufgaben ausführen
    do_work()
    time.sleep_ms(100)   # nur 10x pro Sekunde statt 100'000x
```

**Reglersoftware** hat immer 3 Schritte in der Schleife:
1. **Sensoren einlesen** → physikalische Werte digitalisieren
2. **Stellwerte berechnen** → Regelalgorithmus
3. **Aktoren ansteuern** → berechnete Werte ausgeben

---

### 1.3 GPIO — General Purpose Input/Output

Einfachste Schnittstelle zur Aussenwelt: digitales EIN/AUS.

```python
from machine import Pin

# Ausgang (LED, Relais, ...)
led = Pin(0, Pin.OUT)
led.value(1)      # EIN
led.value(0)      # AUS
led.toggle()      # wechseln

# Eingang ohne Pull-Up (floating!)
btn_raw = Pin(3, Pin.IN)

# Eingang mit Pull-Up (empfohlen für Buttons)
btn = Pin(3, Pin.IN, Pin.PULL_UP)
# WICHTIG: Buttons auf dieser Hardware sind invertiert!
# btn.value() == 0 → gedrückt
# btn.value() == 1 → losgelassen
if btn.value() == 0:
    print("Button gedrückt!")
```

---

### 1.4 Serielle Kommunikation: I2C, SPI, UART

#### I2C (Inter-Integrated Circuit)

- **2 Leitungen:** SDA (Daten), SCL (Takt) + GND
- **Controller/Target-Prinzip:** Controller initiiert immer, Targets antworten
- **Adressierung:** Jedes Target hat 7-Bit-Adresse (fest einprogrammiert oder einstellbar)
- **Open-Drain:** Leitungen brauchen Pull-Up-Widerstände
- **Taktraten:** Standard 100kHz, Fast 400kHz, Fast+ 1MHz
- **Typisch für:** Sensoren (INA219, IMU), kleine Displays, EEPROM

```python
from machine import I2C, Pin

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000)

# Verfügbare Adressen scannen
devices = i2c.scan()
print([hex(d) for d in devices])

# Daten lesen (z.B. von Register 0x00, 2 Bytes)
data = i2c.readfrom_mem(0x40, 0x00, 2)

# Daten schreiben
i2c.writeto_mem(0x40, 0x05, bytes([0x1F]))
```

**Übertragungsprotokoll:**
```
START → [7-bit Adresse + R/W-Bit] → ACK → [Daten] → ACK → STOP
```

#### SPI (Serial Peripheral Interface)

- **4 Leitungen:** SCK (Takt), MOSI (Daten raus), MISO (Daten rein), CS (Chip-Select)
- **Main/Sub-Prinzip:** Main gibt Takt vor, steuert CS
- **Vollduplex:** Senden und Empfangen gleichzeitig möglich
- **Kein Adressierungsprotokoll:** Auswahl via CS-Leitung
- **Sehr schnell:** Dutzende bis hunderte MHz
- **Typisch für:** Displays (ST7735), SD-Karten, schnelle ADC/DAC

```python
from machine import SPI, Pin

spi = SPI(0, baudrate=20_000_000, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
cs  = Pin(17, Pin.OUT)

cs.value(0)                    # CS = 0 → Übertragung starten
spi.write(bytes([0x01, 0xFF])) # Daten senden
cs.value(1)                    # CS = 1 → Übertragung beenden
```

#### UART (Universal Asynchronous Receiver Transmitter)

- **2 Leitungen:** TX (senden), RX (empfangen) — gekreuzt verbinden!
- **Asynchron:** Kein gemeinsames Taktsignal → beide Seiten müssen gleiche Baudrate kennen
- **Frame:** 1 Start-Bit + 5–9 Datenbits + optionales Parity-Bit + 1–2 Stop-Bits
- **Parity:** Fehlerkennung; odd/even — Summe der 1-Bits muss gerade/ungerade sein
- **Typisch für:** PC-Verbindung, GPS, Bluetooth-Module

```python
from machine import UART, Pin

uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))
uart.write("Hallo!\n")
if uart.any():
    data = uart.read()
```

#### Vergleich I2C vs SPI

| Merkmal | I2C | SPI |
|---|---|---|
| Leitungen | 2 (+ GND) | 4 (+ GND) |
| Geschwindigkeit | bis 5 MHz | bis hunderte MHz |
| Treiber | Open-Drain | Push-Pull |
| Adressierung | Adresse im Protokoll | CS-Leitung |
| Duplex | Halbduplex | Vollduplex |
| Kabellänge | kürzer | bis ~2m |
| Einsatz | viele Slaves | schnelle Slaves |

**Prüfungsfrage:** *Warum würdest du für einen IMU-Sensor I2C oder SPI wählen?*
> SPI für höheren Datendurchsatz (schnelle Sensordaten), I2C wenn viele Sensoren auf wenigen Leitungen. Wenn Leistungsmerkmale identisch → SPI wegen höherer Geschwindigkeit und Push-Pull-Signalqualität.

---

### 1.5 Sensoren

**Passive Sensoren:** Benötigen externe Stromversorgung (TMP37, Potentiometer)
**Aktive Sensoren:** Erzeugen selbst Energie (Thermoelement)

**Analoge Sensoren:** Geben Spannung/Strom aus → ADC nötig (TMP37)
**Digitale Sensoren:** Integrierter ADC + digitale Schnittstelle (INA219 via I2C, SHT4x)

---

### 1.6 AD-Wandler (ADC)

Tastet analoges Signal ab und weist Zahl zu.

**Quantisierung:** Einteilung des Spannungsbereichs in 2ⁿ Stufen.
- 8-Bit → 256 Stufen
- 12-Bit → 4096 Stufen
- 16-Bit → 65536 Stufen (RP2040 intern: 12-bit, aber Pico-API gibt 16-bit zurück)

**Auflösung (LSB):**
```
LSB = Referenzspannung / 2ⁿ
RP2040: LSB = 3.3V / 65536 ≈ 0.0000503 V = 50.3 µV
```

**TMP37 Temperaturmessung:**
```
TMP37: 20 mV/°C, Bereich 5–85°C
ADC-Rohwert → Spannung → Temperatur:

voltage = (raw / 65535) * 3.3      [V]
temp_C  = voltage / 0.020           [°C]
```

**Maximale Genauigkeit TMP37 + RP2040:**
```
1 LSB = 3.3V / 65535 = 50.3 µV
Temperatur pro LSB = 50.3 µV / 20 mV/°C = 0.00252 °C ≈ 2.5 mK

→ Theoretisch unterscheidbar: Temperaturunterschiede ab ~2.5 mK
```

**Benötigte Auflösung für 0.1°C:**
```
0.1°C × 20 mV/°C = 2 mV pro Schritt
Bits = log₂(3.3V / 2mV) = log₂(1650) ≈ 10.7 Bit → mindestens 11 Bit
RP2040 hat 12-Bit ADC → reicht aus!
```

```python
from machine import ADC, Pin

adc = ADC(Pin(27))           # TMP37 auf GPIO27/ADC1
raw = adc.read_u16()         # 0–65535
voltage = (raw / 65535) * 3.3
temp_c  = voltage / 0.020
print(f"{temp_c:.1f} °C")

# Potentiometer auf ADC0
poti = ADC(Pin(26))
poti_raw = poti.read_u16()
poti_pct = (poti_raw / 65535) * 100
print(f"Poti: {poti_pct:.1f}%")
```

**Sample Rate:** Wie oft pro Sekunde abgetastet wird.
**Nyquist-Shannon:** Sample Rate muss ≥ 2× Signalfrequenz sein, sonst Aliasing!

---

### 1.7 DA-Wandler (DAC)

Weist digitalem Wert eine analoge Spannung zu.

**Verfahren:**
- **R2R-Netzwerk:** n Widerstände, schnell, präzise
- **PWM:** Einfachstes Verfahren — Mittelwert durch Tiefpassfilter
- **Sigma-Delta:** Überabtastung + 1-Bit-Wandler, sehr hochauflösend

**PWM als DAC:** Bei genügend hoher Frequenz und kapazitiver Last → DC-Spannung proportional zum Duty-Cycle.

---

### 1.8 Signal-Rausch-Verhältnis (SNR)

```
SNR = Nutzsignal-Leistung / Rausch-Leistung  [dB]
```

- Sensoren und Verstärker erzeugen immer Rauschen
- **Filter** begrenzen die Bandbreite → entfernen Rauschen ausserhalb Nutzband
- ADC-Wandlung verschlechtert SNR wegen Quantisierungsrauschen
- **Antialiasing-Filter** vor dem ADC verhindert Aliasing

---

### 1.9 PWM (Pulsweitenmodulation)

Bei **konstanter Frequenz** wird die Breite der Impulse verändert.

```
Duty-Cycle = t_on / (t_on + t_off) × 100%
```

**Anwendungen:**
- **Ohmsche Last (LED, Heizung):** Leistungsregelung, wirkt als Dimmer
- **Kapazitive Last:** Tiefpassfilter → quasi-analoge Spannung (DAC-Funktion)
- **Induktive Last (Motor):** Stromregelung, Freilaufdiode nötig!
- **Servo:** 50Hz, Pulsbreite 1–2ms bestimmt Position

```python
from machine import PWM, Pin

# LED dimmen (1kHz)
led = PWM(Pin(0))
led.freq(1000)
led.duty_u16(32768)    # 50% Helligkeit (0=aus, 65535=voll)

# Servo (50Hz, 1–2ms Puls)
servo = PWM(Pin(2))
servo.freq(50)
servo.duty_ns(1_000_000)   # 1ms = links
servo.duty_ns(1_500_000)   # 1.5ms = Mitte
servo.duty_ns(2_000_000)   # 2ms = rechts

# DC-Motor (DRV8833)
motor = PWM(Pin(8))
motor.freq(1000)
Pin(9, Pin.OUT).value(0)      # IN2=0 → Vorwärts
motor.duty_u16(45000)          # ~69% → Motor dreht
# Stopp: beide 0
motor.duty_u16(0)
```

---

### 1.10 Servo

- **3 Anschlüsse:** Masse, Speisung (5V), Positionssignal
- **Signal:** PWM mit 50Hz (ca. alle 20ms ein Puls)
- **Pulsbreite → Position:** 1ms = links, 1.5ms = Mitte, 2ms = rechts
- Intern: Elektronik wertet Puls aus, regelt Motor auf Position

**Motorvergleich:**

| Motor | Anschlüsse | Besonderheit |
|---|---|---|
| DC Motor | 2 | Einfach, Geschwindigkeit via PWM |
| Servo | 3 | Positionsregelung intern, 50Hz PWM |
| Schrittmotor | 4–8 | Hohes Haltemoment, präzise Schritte |
| Brushless DC | 2 | Hoher Wirkungsgrad, braucht ESC |

---

## Thema 2: Echtzeitsysteme und Nebenläufigkeit {#thema-2}

### 2.1 Grundstruktur einer Embedded Applikation

```
Init → Superloop: [Sensoren lesen → Berechnen → Aktoren setzen → Warten]
```

**Interrupt-basiert** (Alternative):
```
Init → Warte-/Schlafzustand ← Interrupts wecken auf und führen Aktionen aus
```

---

### 2.2 Interrupts

Ein **Interrupt (IRQ)** ist eine hardware-ausgelöste Unterbrechung des laufenden Programms, um zeitkritische Ereignisse sofort zu behandeln.

**Ablauf:**
1. Ereignis tritt auf (Tastendruck, Timer-Ablauf, ...)
2. CPU unterbricht aktuellen Code
3. **ISR (Interrupt Service Routine)** wird ausgeführt
4. Programm läuft von unterbrochener Stelle weiter

**Latenz** = Zeit zwischen Ereignis und ISR-Start (wichtig für Echtzeit!)

```python
from machine import Pin
import time

led = Pin(0, Pin.OUT)
btn = Pin(3, Pin.IN, Pin.PULL_UP)

# Shared state zwischen ISR und Hauptschleife
toggle_flag   = False
last_press_ms = 0

def button_isr(pin):
    """ISR: NUR Flag setzen — kurz halten!"""
    global toggle_flag
    toggle_flag = True          # Kein print, kein sleep, kein I2C hier!

# IRQ auf fallende Flanke (Button drücken = 1→0)
btn.irq(trigger=Pin.IRQ_FALLING, handler=button_isr)

state = False
while True:
    if toggle_flag:
        toggle_flag = False
        # Debounce prüfen
        now = time.ticks_ms()
        if time.ticks_diff(now, last_press_ms) > 200:
            state = not state
            led.value(state)
            last_press_ms = now
    time.sleep_ms(10)
```

**ISR-Regeln (SEHR WICHTIG für Prüfung):**
1. ISRs müssen **kurz** sein
2. **Kein** `print()`, **kein** `time.sleep()`, **kein** I2C/SPI in ISR
3. Nur **Flag setzen** → Hauptschleife verarbeitet
4. Gemeinsame Variablen vorsichtig benutzen

**Was passiert während ISR-Ausführung?**
> Der reguläre Code wird **pausiert** (nicht neugestartet), die ISR läuft, dann geht der reguläre Code weiter. Lange ISRs blockieren das gesamte Programm!

---

### 2.3 Interrupts vs. Polling

| | Polling | Interrupts |
|---|---|---|
| Prinzip | Regelmässige Abfrage in Schleife | Prozessor wird bei Ereignis unterbrochen |
| Vorteile | Vorhersehbares Verhalten, kein Kontextwechsel | Sofortige Reaktion, CPU kann schlafen |
| Nachteile | Verpasst schnelle Ereignisse, CPU immer busy | Komplexer Code, schwer zu debuggen |
| Wann? | Langsame Ereignisse, einfache Systeme | Zeitkritische Ereignisse, Energiesparen |

**Prüfungsfrage:** *Welche Fälle kann Polling nicht lösen?*
> Ereignisse, die kürzer dauern als ein Polling-Zyklus (z.B. kurze Spikes). Wenn das Ereignis zwischen zwei Abfragen auftritt, wird es verpasst.

---

### 2.4 Timer Subsystem

Timer nutzen den Prozessortakt für periodische Ereignisse **ohne aktive Wartezeiten**.

**Funktionen:**
- **Zählen:** externe Ereignisse zählen (Encoder-Pulse)
- **Zeit messen:** zwischen zwei Ereignissen
- **Wake-Up:** nach N Taktzyklen Interrupt auslösen → periodische Aufgaben
- **PWM erzeugen:** Impulsfolgen generieren

```python
from machine import Timer, Pin, PWM, ADC

led1 = Pin(0, Pin.OUT)
led2 = Pin(1, Pin.OUT)

def cb_led1(t):    led1.toggle()    # alle 500ms
def cb_led2(t):    led2.toggle()    # alle 1000ms

t0 = Timer()
t1 = Timer()
t0.init(period=500,  mode=Timer.PERIODIC, callback=cb_led1)
t1.init(period=1000, mode=Timer.PERIODIC, callback=cb_led2)

# Hauptschleife ist jetzt FREI für andere Aufgaben!
while True:
    pass   # oder: andere Arbeit / Schlafen
```

**Vorteil gegenüber sleep():** CPU kann zwischen Timer-Ereignissen schlafen → Energiesparen.

---

### 2.5 Nebenläufigkeit mit Threads

Mehrere Aufgaben "gleichzeitig" ausführen (tatsächlich abwechselnd durch Scheduling).

```python
import _thread
import time

# Shared state
shared_value = 0
lock = _thread.allocate_lock()    # Mutex für shared state

def thread_function(name):
    global shared_value
    for i in range(5):
        with lock:                 # Lock holen → atomarer Zugriff
            shared_value += 1
            print(f"{name}: shared_value = {shared_value}")
        time.sleep(0.1)

# Nebenläufigen Thread starten
_thread.start_new_thread(thread_function, ("Thread-2",))

# Haupt-Thread
thread_function("Haupt-Thread")
```

**Scheduling:** Das OS (oder MicroPython) teilt die CPU-Zeit unter allen Threads auf.

---

### 2.6 Mutex (Sperrsynchronisation)

Problem: Gleichzeitiger Zugriff zweier Threads auf dieselbe Variable → **Race Condition** → falsches Ergebnis!

```python
lock = _thread.allocate_lock()

# Thread 1:
lock.acquire()
# ... kritischer Abschnitt (shared resource) ...
lock.release()

# Oder eleganter mit with:
with lock:
    # kritischer Abschnitt
    pass
```

**Regeln für Locks:**
1. Nur **kritische Abschnitte** schützen (nicht zu viel!)
2. Lock **immer wieder freigeben** (kein Vergessen)
3. **Deadlock vermeiden:** Thread wartet auf Lock, den er selbst hält

**Prüfungsfrage:** *Welche Probleme können beim Display-Zugriff auftreten?*
> Zwei Threads schreiben gleichzeitig ans Display → zerrissene/falsche Anzeige. Lösung: Mutex für Display-Zugriff (langsam aber korrekt) oder Queue-basierte Display-Updates.

---

### 2.7 Queues (Entkopplung)

Threads kommunizieren über eine Thread-sichere Warteschlange, ohne sich zu blockieren.

```python
# MicroPython: kein queue-Modul, aber uqueue oder eigene Implementierung
# Konzept:
# Producer-Thread → [Queue] → Consumer-Thread

# Producer:
queue.put(message)     # blockiert wenn Queue voll

# Consumer:
msg = queue.get()      # blockiert wenn Queue leer
```

**Vorteil:** Producer und Consumer laufen unabhängig → weniger Blockierung als Mutex allein.

---

### 2.8 Clock Subsystem

- Alle Peripherien sind auf ein **gemeinsames Taktsignal** synchronisiert
- RP2040: bis 133 MHz Systemtakt
- **Quellen:** interne Oszillatoren (günstig, ungenau), externer Quarz (genau, teurer), externer Takt

**Clock-Jitter:** Schwankung des Taktsignals — wichtig für zeitkritische Kommunikation.

---

### 2.9 DMA (Direct Memory Access)

DMA-Controller transferieren Daten **ohne CPU-Beteiligung** zwischen Speicher und Peripherien.

```
Normal:  CPU liest ADC → CPU schreibt RAM → CPU liest RAM → CPU schreibt SPI
DMA:     CPU konfiguriert DMA → DMA macht alles selbst → IRQ wenn fertig
```

**Vorteile:** CPU ist frei für Berechnungen, höherer Datendurchsatz.
**Einsatz:** Audio-Streaming, Display-Update, schnelle Datenerfassung.

---

## Thema 3: Softwareentwicklung {#thema-3}

### 3.1 Softwareentwicklungsprozess (V-Modell)

```
Anforderungen → Systemdesign → Modularisierung → Implementierung
      ↕               ↕               ↕                ↕
Systemtest ←  Integrationstest ← Komponententest ← Unit Test
```

**Schritte:**
1. **Anforderungen** (User Stories): Was soll die Software tun?
2. **Systemkontext**: Welche Akteure/Umsysteme gibt es?
3. **Modularisierung**: Welche Klassen/Module brauchen wir?
4. **Dynamik**: Wie arbeiten die Module zusammen?
5. **Implementierung**: Code schreiben
6. **Testen**: Unit Tests → Integrationstests → Systemtests

---

### 3.2 Modularisierung

Aufteilung in **eigenständige, wiederverwendbare Module** mit klaren Verantwortlichkeiten.

```
Förderband-Software:
├── encoder.py      → Position aus Encoder-Signalen berechnen
├── motor.py        → Motorsignale setzen (DAC + Richtung)
├── controller.py   → PID-Regelung berechnen
└── logger.py       → Messdaten speichern und visualisieren
```

**Warum Modularisierung?**
- Änderungen in einem Modul beeinflussen andere nicht
- Module können einzeln getestet werden
- Code leichter zu verstehen und zu warten
- Wiederverwendung in anderen Projekten

**Prüfungsfrage:** *Was ist das Besondere an Regelungs-Applikationen vs. Desktop-Applikationen?*
> Regelungs-Apps laufen **endlos**, müssen **Echtzeitanforderungen** einhalten, haben direkten Hardwarezugriff, und ein Fehler kann physische Schäden verursachen. Desktop-Apps können pausieren/beendet werden und haben OS-Schutzschichten.

---

### 3.3 Graphische Darstellungen

**Flowchart (Programmablaufplan):**
```
[Start] → [Initialisierung] → <Bedingung?> → [Ja: Aktion A]
                                   ↓
                               [Nein: Aktion B]
                                   ↓
                              [Nächster Schritt]
```

**Sequenzdiagramm:** Zeigt Interaktionen zwischen Objekten/Modulen über die Zeit:
```
Main        Controller    Motor       Encoder
  |--start-->|             |           |
  |          |--readPos--->|           |
  |          |<------------|           |
  |          |--calcPID----|           |
  |          |--setSpeed-->|           |
```

**Zustandsmaschine (State Machine):**
```
         [Button drücken]
RUNNING ─────────────────→ STOPPED
STOPPED ─────────────────→ RUNNING
         [Button drücken]
```

---

### 3.4 Software-Testing

**Unit Tests:** Testen einzelne Funktionen/Klassen isoliert.

```python
import unittest

class TestPIDController(unittest.TestCase):

    def test_proportional_only(self):
        """Mit Ki=0, Kd=0 soll Ausgabe = Kp * Fehler sein."""
        ctrl = PIDController(kp=2.0, ki=0.0, kd=0.0)
        ctrl.set_reference(1.0)
        output = ctrl.calculate_controller_output(0.5)
        self.assertAlmostEqual(output, 1.0, places=3)   # 2.0 * (1.0 - 0.5)

    def test_integral_accumulates(self):
        """Integral soll über mehrere Schritte anwachsen."""
        ctrl = PIDController(kp=0.0, ki=1.0, kd=0.0)
        ctrl.set_reference(1.0)
        ctrl.calculate_controller_output(0.0)   # Schritt 1: I += Ki*T*1.0
        ctrl.calculate_controller_output(0.0)   # Schritt 2: I += Ki*T*1.0
        output = ctrl.calculate_controller_output(0.0)
        # Nach 3 Schritten: I = 3 * 1.0 * 0.01 = 0.03
        self.assertAlmostEqual(output, 0.03, places=4)

    def test_output_clamped(self):
        """Ausgabe soll Grenzen nicht überschreiten."""
        ctrl = PIDController(kp=100.0, ki=0.0, kd=0.0,
                             output_min=-1.0, output_max=1.0)
        ctrl.set_reference(1.0)
        output = ctrl.calculate_controller_output(0.0)   # P = 100 → geklemmt
        self.assertEqual(output, 1.0)

if __name__ == "__main__":
    unittest.main()
```

**Warum Testen wichtig ist:**
- Fehler früh finden (billiger als später)
- Regressionstests: sicherstellen, dass alte Features nach Änderungen noch funktionieren
- Dokumentation des erwarteten Verhaltens

---

### 3.5 Diskreter PID-Regler (Schlüsselthema!)

**Kontinuierliche PID-Formeln:**
```
e(t)  = r(t) - y(t)                           # Regelabweichung
u(t)  = Kp·e(t) + Ki·∫e(t)dt + Kd·de(t)/dt   # Stellgrösse
```

**Diskrete PID-Formeln (T = Abtastperiode = 0.01s bei 100Hz):**

| Formel | Code-Variable | Berechnung |
|---|---|---|
| e[k] = r - y | `self.error_linear` | `= self.reference_value - actual_value` |
| I[k] = I[k-1] + Ki·T·e[k] | `self.error_integral` | `+= self.ki * self.T * self.error_linear` |
| D = Kd·(e[k]-e[k-1])/T | `error_derivative` | `= self.kd * (e[k]-e[k-1]) / self.T` |
| u[k] = Kp·e + I + D | Rückgabewert | `= p_part + i_part + d_part` |

```python
class PIDController:
    T = 0.01  # 100 Hz

    def __init__(self, kp, ki, kd, output_min=-1.0, output_max=1.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.output_min, self.output_max = output_min, output_max
        self.reference_value = 0.0
        self.error_linear    = 0.0
        self.error_integral  = 0.0

    def calculate_controller_output(self, actual_value):
        error_linear_old  = self.error_linear
        self.error_linear = self.reference_value - actual_value

        p_part = self.kp * self.error_linear
        i_part = self.error_integral
        error_derivative = self.kd * (self.error_linear - error_linear_old) / self.T
        d_part = error_derivative

        output = p_part + i_part + d_part

        # Anti-Windup: Integral nur bei nicht-gesättigtem Ausgang
        saturated = output > self.output_max or output < self.output_min
        if not saturated:
            self.error_integral += self.ki * self.T * self.error_linear

        return max(self.output_min, min(self.output_max, output))
```

**Anti-Windup:** Verhindert, dass der Integrator während Ausgangssättigung weiter anwächst.
Ohne Anti-Windup: Regler braucht sehr lange um Integral "abzubauen" → träge Reaktion.

**Prüfungsfrage:** *Was ist Integrator-Windup und wie verhindert man es?*
> Wenn der Ausgang saturiert (z.B. u=1.0), läuft das Integral weiter hoch, obwohl es keine Auswirkung hat. Beim Lösen der Sättigung ist das Integral riesig → Überschwingen. **Anti-Windup:** Integral nur akkumulieren wenn Ausgang nicht saturiert ist.

---

## Kurzreferenz: Pin-Belegung & Formeln {#kurzreferenz}

### Pin-Belegung Hardware-Box

```
GPIO0   → LED 1
GPIO1   → LED 2
GPIO2   → Servo (PWM, 50Hz, 1–2ms)
GPIO3   → Button 1 (Pull-Up, invertiert: 0=gedrückt)
GPIO8   → DC-Motor IN1 (PWM)
GPIO9   → DC-Motor IN2 (0=vorwärts, 1=rückwärts)
GPIO13  → Button 2 (Pull-Up, invertiert: 0=gedrückt)
GPIO26  → Potentiometer (ADC0)
GPIO27  → TMP37 Temperatur (ADC1)
I2C0    → INA219 Strom: SDA=GP4, SCL=GP5
SPI0    → LCD ST7735: SCK=GP18, MOSI=GP19, DC=GP16, CS=GP17
```

### Wichtige Formeln

```
# ADC → Spannung
voltage = (raw_u16 / 65535) * 3.3

# TMP37 → Temperatur
temp_C = voltage / 0.020

# Potentiometer → Prozent
pct = (raw_u16 / 65535) * 100

# PWM Duty-Cycle
duty_u16 = int(percent / 100 * 65535)

# Servo Pulsbreite
servo.duty_ns(1_000_000)   # links  (1ms)
servo.duty_ns(1_500_000)   # mitte  (1.5ms)
servo.duty_ns(2_000_000)   # rechts (2ms)

# ADC Auflösung
LSB = Vref / 2^n              # kleinste unterscheidbare Spannung
min_temp_diff = LSB / 0.020   # kleinster unterscheidbarer Temperaturunterschied

# Benötigte Bits für gewünschte Auflösung
n_bits = ceil(log2(Vref / (gewünschte_auflösung_V)))

# Diskreter PID (T=0.01s, 100Hz)
e[k]  = r - y
I[k]  = I[k-1] + Ki * T * e[k]    (nur wenn nicht saturiert!)
D     = Kd * (e[k] - e[k-1]) / T
u[k]  = Kp*e + I + D
u     = clamp(u, u_min, u_max)
```

### Schnell-Checkliste Code-Patterns

```python
# Button lesen (invertiert!)
if Pin(3, Pin.IN, Pin.PULL_UP).value() == 0: ...   # gedrückt

# ISR sicher implementieren
flag = False
def isr(pin): global flag; flag = True             # NUR flag setzen
pin.irq(trigger=Pin.IRQ_FALLING, handler=isr)

# Timer periodisch
t = Timer()
t.init(period=200, mode=Timer.PERIODIC, callback=lambda t: ...)

# Thread + Lock
lock = _thread.allocate_lock()
_thread.start_new_thread(fn, (args,))
with lock: shared_var += 1

# Motor vorwärts mit PWM
PWM(Pin(8)).duty_u16(duty); Pin(9, Pin.OUT).value(0)

# Motor stopp
PWM(Pin(8)).duty_u16(0); Pin(9, Pin.OUT).value(0)
```

---

*Viel Erfolg bei der Prüfung!*
