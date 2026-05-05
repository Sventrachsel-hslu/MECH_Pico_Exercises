# Aufgabe 5: Interrupts - Motor Start/Stop
# Thema: Echtzeitsysteme und Nebenläufigkeit
#
# Motor-Steuerung mit Interrupt-Service-Routine (ISR):
#   - Potentiometer bestimmt Geschwindigkeit
#   - Button 1 (GPIO3): Toggelt Motor EIN/AUS
#
# Zustandsmaschine:
#   RUNNING ──[Button drücken]──→ STOPPED
#   STOPPED ──[Button drücken]──→ RUNNING
#
# Wichtig bei ISRs auf MicroPython:
#   - ISRs sollen kurz sein (keine sleep, kein I2C, kein print)
#   - Gemeinsam genutzte Variablen via Flag (volatile-ähnlich)
#   - Debouncing: Kurze Pause nach Interrupt (oder Zeitstempel prüfen)

from machine import Pin, PWM, ADC
import time

adc_poti = ADC(Pin(26))
btn1     = Pin(3, Pin.IN, Pin.PULL_UP)

motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
motor_in2 = Pin(9, Pin.OUT)
motor_in2.value(0)

# Zustand des Motors
motor_running = True
toggle_flag   = False           # Gesetzt von der ISR, verarbeitet in der Hauptschleife

def button_isr(pin):
    """ISR: wird beim Drücken von Button 1 aufgerufen (fallende Flanke = 0)."""
    global toggle_flag
    toggle_flag = True          # Nur ein Flag setzen - keine langen Operationen in ISR!

# Interrupt auf fallende Flanke (Button drücken = Signal 1→0)
btn1.irq(trigger=Pin.IRQ_FALLING, handler=button_isr)

print("Motor-Steuerung mit Interrupt")
print("  Button 1: Motor EIN/AUS toggeln")
print("  Poti:     Geschwindigkeit (nur wenn EIN)")

DEBOUNCE_MS = 200
last_toggle_ms = 0

while True:
    now_ms = time.ticks_ms()

    # Flag aus ISR verarbeiten (mit Debounce)
    if toggle_flag and time.ticks_diff(now_ms, last_toggle_ms) > DEBOUNCE_MS:
        toggle_flag = False
        motor_running = not motor_running
        last_toggle_ms = now_ms
        print(f"Motor: {'EIN' if motor_running else 'AUS'}")

    if motor_running:
        poti_raw = adc_poti.read_u16()
        duty = poti_raw
        motor_pwm.duty_u16(duty)
    else:
        motor_pwm.duty_u16(0)

    time.sleep_ms(50)
