# Aufgabe 4: Abschlussaufgabe - Potentiometer-Regler für Servo & Motor
# Thema: Mikrocontroller und Kommunikation mit der Aussenwelt
#
# Das Potentiometer steuert entweder die Geschwindigkeit des DC-Motors
# oder die Stellung des Servo-Motors.
#
# Button-Steuerung (Buttons sind invertiert: 0=gedrückt, 1=losgelassen):
#   Button 1 (GPIO3):  Poti → Servo-Position
#   Button 2 (GPIO13): Poti → Motor-Geschwindigkeit
#
# Zustand der nicht aktiven Komponente:
#   Motor:  bleibt bei letzter Geschwindigkeit (sanfteres Verhalten)
#   Servo:  bleibt bei letzter Position (kein Ruckeln)
#
# Keine Interrupts nötig - Buttons werden in der Hauptschleife abgefragt.

from machine import Pin, PWM, ADC
import time

# --- Hardware-Setup ---
adc_poti = ADC(Pin(26))
btn1 = Pin(3,  Pin.IN, Pin.PULL_UP)   # Servo-Modus
btn2 = Pin(13, Pin.IN, Pin.PULL_UP)   # Motor-Modus

servo = PWM(Pin(2))
servo.freq(50)

motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
motor_in2 = Pin(9, Pin.OUT)
motor_in2.value(0)

# Servo-Konstanten
SERVO_MIN_NS = 1_000_000
SERVO_MAX_NS = 2_000_000

def poti_to_servo_ns(poti_raw: int) -> int:
    """Wandelt ADC-Rohwert (0-65535) in Servo-Pulsbreite (1ms-2ms) um."""
    return int(SERVO_MIN_NS + (poti_raw / 65535) * (SERVO_MAX_NS - SERVO_MIN_NS))

def poti_to_motor_duty(poti_raw: int) -> int:
    """Wandelt ADC-Rohwert in Motor-Duty-Cycle um (0-65535)."""
    return poti_raw  # 1:1 mapping

# Startposition
servo.duty_ns(SERVO_MIN_NS + (SERVO_MAX_NS - SERVO_MIN_NS) // 2)
motor_pwm.duty_u16(0)

MODE_SERVO = "SERVO"
MODE_MOTOR = "MOTOR"
mode = MODE_MOTOR  # Standardmodus

print("Regler-App gestartet")
print("  Button 1 (GPIO3):  Servo-Modus")
print("  Button 2 (GPIO13): Motor-Modus")

while True:
    poti_raw = adc_poti.read_u16()

    # Modus durch Button-Abfrage wählen
    if btn1.value() == 0:
        mode = MODE_SERVO
    elif btn2.value() == 0:
        mode = MODE_MOTOR

    if mode == MODE_SERVO:
        ns = poti_to_servo_ns(poti_raw)
        servo.duty_ns(ns)
        percent = (poti_raw / 65535) * 100
        print(f"[SERVO]  Poti: {percent:5.1f}%  → Pulsbreite: {ns/1e6:.2f}ms")
    else:
        duty = poti_to_motor_duty(poti_raw)
        motor_pwm.duty_u16(duty)
        percent = (poti_raw / 65535) * 100
        print(f"[MOTOR]  Poti: {percent:5.1f}%  → Duty-Cycle: {percent:.1f}%")

    time.sleep_ms(100)
