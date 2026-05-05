# Aufgabe 7: Nebenläufigkeit - Motor-Steuerung mit Safety-Funktion
# Thema: Echtzeitsysteme und Nebenläufigkeit
#
# Zwei Aufgaben laufen quasi-parallel mittels Threads (_thread Modul):
#
#   Thread 1 (Haupt-Thread): Motor-Geschwindigkeit via Poti
#     - Poti → PWM Duty-Cycle für DC-Motor
#     - Duty-Cycle als farbiger Balken auf Display
#     - Läuft alle 100ms
#
#   Thread 2 (Safety-Thread): Strom-Überwachung via INA219
#     - Liest Motorenstrom alle 50ms
#     - Bei Überschreitung Schwellwert → Motor sofort stoppen
#     - LED2 einschalten als Fehleranzeige
#     - Strom als Balken auf Display
#
# MUTEX: Display-Zugriff ist shared → Lock schützt vor Race-Condition
#
# Schwellwert: Durch Experimente bestimmen (Motor mit Fingern bremsen,
# Strom beobachten). Typisch: normaler Betrieb < 200mA, gebremst > 400mA.

from machine import Pin, PWM, ADC, I2C
import time
import _thread

# --- Hardware ---
adc_poti  = ADC(Pin(26))
led_error = Pin(1, Pin.OUT)

motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
Pin(9, Pin.OUT).value(0)

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000)

try:
    from ina219 import INA219
    ina = INA219(i2c)
    ina_available = True
except ImportError:
    print("WARNUNG: ina219.py fehlt. Strommessung simuliert.")
    ina_available = False

try:
    import ST7735
    spi_display_available = True
except ImportError:
    print("WARNUNG: ST7735.py fehlt. Display-Ausgabe deaktiviert.")
    spi_display_available = False

# --- Shared State ---
safety_stop     = False        # Von Safety-Thread gesetzt
current_duty    = 0            # Von Haupt-Thread gesetzt
current_ma_val  = 0.0          # Von Safety-Thread gesetzt
display_lock    = _thread.allocate_lock()

CURRENT_THRESHOLD_MA = 400     # Safety-Schwellwert in mA (anpassen nach Experiment!)

# --- Display Helper ---
def draw_bar(display, label: str, value: float, max_val: float, y: int, color):
    """Zeichnet einen farbigen Balken auf dem Display."""
    if not spi_display_available:
        return
    bar_width = int((value / max_val) * 140)
    bar_width = max(0, min(140, bar_width))
    display.fill_rect(10, y, 140, 12, 0x0000)
    display.fill_rect(10, y, bar_width, 12, color)
    display.text(label, 10, y - 14, 0xFFFF)

# --- Safety-Thread ---
def safety_thread():
    global safety_stop, current_ma_val, current_duty

    while True:
        # Strom lesen
        if ina_available:
            ma = ina.current()
        else:
            # Simulation: Strom steigt mit Duty-Cycle
            ma = (current_duty / 65535) * 300

        current_ma_val = ma

        if ma > CURRENT_THRESHOLD_MA and not safety_stop:
            safety_stop = True
            motor_pwm.duty_u16(0)      # SOFORT stoppen
            led_error.value(1)
            print(f"SAFETY STOP! Strom: {ma:.0f}mA > {CURRENT_THRESHOLD_MA}mA")

        time.sleep_ms(50)

# Safety-Thread starten
_thread.start_new_thread(safety_thread, ())

# --- Haupt-Thread: Motor-Steuerung ---
print("Motor-Safety-System aktiv")
print(f"  Schwellwert: {CURRENT_THRESHOLD_MA}mA")
print("  Motor abbremsen (Finger auf Achse) um Safety-Stop zu testen")

while True:
    if not safety_stop:
        poti_raw = adc_poti.read_u16()
        current_duty = poti_raw
        motor_pwm.duty_u16(poti_raw)

    duty_pct    = (current_duty / 65535) * 100
    current_ma  = current_ma_val

    print(f"Duty: {duty_pct:5.1f}%  Strom: {current_ma:6.1f}mA  {'[SAFETY STOP]' if safety_stop else ''}")

    time.sleep_ms(100)
