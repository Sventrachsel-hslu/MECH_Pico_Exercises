# MECH - Steuerungstechnik: Raspberry Pi Pico Übungen

**Kurs:** MECH - Mechatronische Systeme, HSLU  
**Dozent:** Silvan Wegmann  
**Hardware:** Raspberry Pi Pico W (RP2040)

---

## Hardware Pin-Belegung

| Komponente         | GPIO / Interface          | Hinweis                          |
|--------------------|--------------------------|----------------------------------|
| LED 1              | GPIO0                    |                                  |
| LED 2              | GPIO1                    |                                  |
| Servo              | GPIO2                    | 50Hz, 1ms-2ms Puls               |
| Button 1           | GPIO3 (Pull-Up)          | Invertiert: 0=gedrückt           |
| Button 2           | GPIO13 (Pull-Up)         | Invertiert: 0=gedrückt           |
| Potentiometer      | GPIO26 (ADC0)            | 0-65535                          |
| Temperatur TMP37   | GPIO27 (ADC1)            | 20mV/°C, 3.3V Referenz           |
| DC-Motor IN1       | GPIO8 (PWM)              | DRV8833 Treiber                  |
| DC-Motor IN2       | GPIO9                    | 0=vorwärts, 1=rückwärts          |
| INA219 Strom       | I2C0: SDA=GP4, SCL=GP5   | Motorstrom in mA                 |
| LCD ST7735         | SPI0: SCK=GP18, MOSI=GP19, DC=GP16, CS=GP17 | 160×80px |

---

## Übungsübersicht

### Thema 1: Mikrocontroller und Kommunikation mit der Aussenwelt

| Datei | Beschreibung |
|-------|-------------|
| `01_superloop_led_blink.py` | Zwei LEDs mit 0.5s / 1.0s Takt blinken |
| `02_pwm_signals.py` | PWM-Ansteuerung: LED dimmen, Motor, Servo |
| `03_ad_conversion.py` | Analogsensoren: Temperatur (°C), Poti (%), Strom (mA) |
| `04_controller_app.py` | Poti steuert Motor oder Servo via Button-Auswahl |

### Thema 2: Echtzeitsysteme und Nebenläufigkeit

| Datei | Beschreibung |
|-------|-------------|
| `05_interrupts_motor.py` | Motor Start/Stop per Interrupt (ISR) |
| `06_timer.py` | Periodische Aufgaben mit Timer statt sleep() |
| `07_concurrency_motor_safety.py` | Threads: Motor + Strom-Safety parallel |

### Thema 3: Softwareentwicklung

| Datei | Beschreibung |
|-------|-------------|
| `08_pid_controller.py` | Diskreter PID-Regler + Simulationstest |

---

## Schlüsselkonzepte

### TMP37 Temperaturumrechnung
```python
voltage = (adc_raw / 65535) * 3.3   # 3.3V Referenz
temp_C  = voltage / 0.020            # 20mV/°C laut Datenblatt
```

### Servo PWM
```python
servo = PWM(Pin(2))
servo.freq(50)                  # 50Hz Standardfrequenz
servo.duty_ns(1_000_000)        # 1ms = linke Endlage
servo.duty_ns(1_500_000)        # 1.5ms = Mitte
servo.duty_ns(2_000_000)        # 2ms = rechte Endlage
```

### DC-Motor (DRV8833)
```python
motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
Pin(9, Pin.OUT).value(0)        # IN2=0 → Vorwärts
motor_pwm.duty_u16(0)           # 0% = Stopp
motor_pwm.duty_u16(65535)       # 100% = Vollgas
# Motor beginnt erst ab ~60% Duty zu drehen!
```

### Buttons (invertierte Logik)
```python
btn = Pin(3, Pin.IN, Pin.PULL_UP)
if btn.value() == 0:            # 0 = gedrückt!
    print("Gedrückt")
```

### ISR Grundregel
> ISRs sollen **kurz** sein: Nur ein Flag setzen, keine sleep(), kein print(), kein I2C!

### Diskrete PID-Formeln (T = 0.01s)
```
e[k]  = r - y                           # Regelabweichung
I[k]  = I[k-1] + Ki * T * e[k]         # Integration (Euler)
D     = Kd * (e[k] - e[k-1]) / T       # Differentiation
u     = Kp*e + I + D                    # Stellgrösse
```

---

## Setup

1. MicroPython auf Pico flashen (siehe `Aufsetzen der Umgebung.pdf`)
2. VS Code + Pico Extension installieren
3. `ina219.py` und `ST7735.py` aus `MECH_Startdateien_Übungen.zip` auf den Pico kopieren
4. Python-Dateien aus diesem Repository auf den Pico übertragen und ausführen
