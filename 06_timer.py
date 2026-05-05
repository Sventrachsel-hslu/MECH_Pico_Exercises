# Aufgabe 6: Timer - Periodische Aufgaben ohne sleep()
# Thema: Echtzeitsysteme und Nebenläufigkeit
#
# Anstatt time.sleep() verwenden wir Timer-Interrupts um regelmässige
# Aufgaben auszuführen. Dadurch kann der Prozessor zwischen den Ausführungen
# andere Arbeiten erledigen oder in den Schlafmodus gehen.
#
# Timer 0: alle 500ms  → LED1 toggeln
# Timer 1: alle 1000ms → LED2 toggeln
# Timer 2: alle 200ms  → Poti lesen und Motor ansteuern
#
# WICHTIG: Timer-Callbacks sind ISRs - selbe Einschränkungen wie bei
# Interrupts (kein print, kein I2C, keine langen Operationen).
# Shared state via einfache Variablen + volatile-Muster mit Flags.

from machine import Pin, PWM, ADC, Timer
import time

led1 = Pin(0, Pin.OUT)
led2 = Pin(1, Pin.OUT)

adc_poti  = ADC(Pin(26))
motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
Pin(9, Pin.OUT).value(0)

# Shared state (von Timer-Callbacks gesetzt, in Hauptschleife gelesen)
poti_duty = 0

def timer0_cb(t):
    led1.toggle()

def timer1_cb(t):
    led2.toggle()

def timer2_cb(t):
    global poti_duty
    poti_duty = adc_poti.read_u16()
    motor_pwm.duty_u16(poti_duty)

# Timer starten
timer0 = Timer()
timer1 = Timer()
timer2 = Timer()

timer0.init(period=500,  mode=Timer.PERIODIC, callback=timer0_cb)
timer1.init(period=1000, mode=Timer.PERIODIC, callback=timer1_cb)
timer2.init(period=200,  mode=Timer.PERIODIC, callback=timer2_cb)

print("Timer-Demo aktiv:")
print("  LED1: 500ms Takt")
print("  LED2: 1000ms Takt")
print("  Motor: Poti-Stellung alle 200ms")
print("  Hauptschleife kann andere Aufgaben erledigen...")

# Hauptschleife ist jetzt FREI für andere Aufgaben.
# Hier nur Status-Ausgabe zur Demonstration.
while True:
    duty_percent = (poti_duty / 65535) * 100
    print(f"Poti-Duty: {duty_percent:.1f}%")
    time.sleep(1)  # sleep hier ist OK - Timer laufen unabhängig weiter
