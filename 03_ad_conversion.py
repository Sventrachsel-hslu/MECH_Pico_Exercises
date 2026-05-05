# Aufgabe 3: AD-Wandlung
# Thema: Mikrocontroller und Kommunikation mit der Aussenwelt
#
# Liest alle 200ms die drei analogen Sensoren und gibt Werte in sinnvollen
# Einheiten aus:
#   - TMP37 (GPIO27/ADC1): Temperatur in °C
#   - Potentiometer (GPIO26/ADC0): Position in %
#   - INA219 (I2C): Motorenstrom in mA
#
# TMP37 Umrechnung (Datenblatt):
#   Ausgangsspannung: 20mV/°C
#   ADC Referenz: 3.3V, 16-bit (0-65535)
#   voltage = (raw / 65535) * 3.3
#   temp_C  = voltage / 0.020
#
# Poti: 0-65535 → 0-100%
#
# INA219: I2C-Modul, liefert Strom direkt in mA
# Dazu wird das mitgelieferte ina219.py Modul benötigt.
# I2C: SDA=GP4, SCL=GP5 (Standard Pico I2C0)

from machine import ADC, Pin, I2C, PWM
import time

# --- Sensoren initialisieren ---
adc_temp = ADC(Pin(27))   # TMP37 auf ADC1
adc_poti = ADC(Pin(26))   # Potentiometer auf ADC0

# I2C für INA219
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=400_000)

# INA219 Modul laden (muss auf dem Pico vorhanden sein)
try:
    from ina219 import INA219
    ina = INA219(i2c)
    ina_available = True
except ImportError:
    print("WARNUNG: ina219.py nicht gefunden. Strommessung deaktiviert.")
    ina_available = False

# --- Motor mit Poti-Stellung ansteuern ---
motor_pwm = PWM(Pin(8))
motor_pwm.freq(1000)
motor_in2 = Pin(9, Pin.OUT)
motor_in2.value(0)

def read_temperature() -> float:
    raw = adc_temp.read_u16()
    voltage = (raw / 65535) * 3.3
    return voltage / 0.020   # TMP37: 20mV/°C

def read_poti_percent() -> float:
    raw = adc_poti.read_u16()
    return (raw / 65535) * 100.0

def read_motor_current_ma() -> float:
    if ina_available:
        return ina.current()
    return 0.0

print("Sensor-Messung (alle 200ms) - Strg+C zum Beenden")
print(f"{'Temperatur':>14} {'Poti':>10} {'Motorstrom':>12}")
print("-" * 40)

while True:
    poti_percent = read_poti_percent()

    # Poti steuert Motor-Duty-Cycle (0-100% → 0-65535)
    duty = int((poti_percent / 100) * 65535)
    motor_pwm.duty_u16(duty)

    temp_c      = read_temperature()
    current_ma  = read_motor_current_ma()

    print(f"{temp_c:>12.1f} °C  {poti_percent:>7.1f} %  {current_ma:>9.1f} mA")
    time.sleep_ms(200)
