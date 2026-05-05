# Aufgabe 1: Superloop - LED Blinken
# Thema: Mikrocontroller und Kommunikation mit der Aussenwelt
#
# Zwei LEDs blinken mit verschiedenen Taktraten:
#   LED 1 (GPIO0): 0.5s Takt (1 Hz)
#   LED 2 (GPIO1): 1.0s Takt (0.5 Hz)
#
# Konzept: Superloop - einfache Endlosschleife ohne Betriebssystem.
# Anstatt time.sleep() mehrfach zu verschachteln, berechnen wir die
# Zeitbasis als kleinsten gemeinsamen Nenner (hier 0.5s) und zählen Zyklen.

from machine import Pin
import time

led1 = Pin(0, Pin.OUT)
led2 = Pin(1, Pin.OUT)

cycle = 0
while True:
    led1.toggle()           # Jede 0.5s toggled LED1  → 0.5s Takt
    if cycle % 2 == 0:
        led2.toggle()       # Jede 1.0s toggled LED2  → 1.0s Takt
    cycle += 1
    time.sleep(0.5)
