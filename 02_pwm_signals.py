# Aufgabe 2: PWM-Signale
# Thema: Mikrocontroller und Kommunikation mit der Aussenwelt
#
# Demonstriert PWM-Ansteuerung von drei verschiedenen Komponenten:
#   - LED dimmen (GPIO0, ~1kHz)
#   - DC-Motor Geschwindigkeit (GPIO8/9, ~1kHz)
#   - Servo Position (GPIO2, 50Hz, 1ms-2ms Pulsbreite)
#
# PWM duty_u16: 0 = 0%, 65535 = 100%
# Servo: 50Hz → Periode = 20ms
#   1ms Puls = 1_000_000 ns → duty_ns=1000000  → ganz links
#   2ms Puls = 2_000_000 ns → duty_ns=2000000  → ganz rechts

from machine import Pin, PWM
import time

# --- LED dimmen ---
led_pwm = PWM(Pin(0))
led_pwm.freq(1000)

print("LED: Helligkeit von 0% auf 100% und zurück")
for brightness in range(0, 65536, 1000):
    led_pwm.duty_u16(brightness)
    time.sleep_ms(20)
for brightness in range(65535, -1, -1000):
    led_pwm.duty_u16(brightness)
    time.sleep_ms(20)
led_pwm.duty_u16(0)
time.sleep(1)

# --- DC-Motor Geschwindigkeit ---
# IN1=GPIO8 (PWM), IN2=GPIO9 (LOW) → vorwärts mit variabler Geschwindigkeit
motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
motor_in2 = Pin(9, Pin.OUT)
motor_in2.value(0)

print("DC-Motor: Geschwindigkeit von 60% auf 100% und stopp")
# Motor beginnt erst ab ~60% Duty-Cycle zu drehen
for duty_percent in range(60, 101, 5):
    duty = int(duty_percent / 100 * 65535)
    motor_pwm.duty_u16(duty)
    print(f"  Motor Duty: {duty_percent}%")
    time.sleep(0.5)

# Stopp: beide GPIOs auf 0
motor_pwm.duty_u16(0)
motor_in2.value(0)
time.sleep(1)

# --- Servo Position ---
# 50Hz Signal, 1ms-2ms Pulsbreite für vollen Bereich
servo = PWM(Pin(2))
servo.freq(50)

SERVO_LEFT_NS  = 1_000_000   # 1ms → linke Endlage
SERVO_MID_NS   = 1_500_000   # 1.5ms → Mittelstellung
SERVO_RIGHT_NS = 2_000_000   # 2ms → rechte Endlage

print("Servo: Links → Mitte → Rechts → Mitte")
for pos_ns in [SERVO_LEFT_NS, SERVO_MID_NS, SERVO_RIGHT_NS, SERVO_MID_NS]:
    servo.duty_ns(pos_ns)
    time.sleep(1)

servo.duty_ns(SERVO_MID_NS)
print("Fertig.")
