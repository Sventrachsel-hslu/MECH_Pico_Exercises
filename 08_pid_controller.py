# Aufgabe 8: PID-Regler Implementierung (Zeit-diskret)
# Thema: Softwareentwicklung
#
# Implementierung eines diskreten PID-Reglers für die Förderband-Regelung.
# Abtastfrequenz: 100Hz → Periodendauer T = 0.01s
#
# Kontinuierliche PID-Formeln → Diskrete Formen:
#
#   e[k]   = r[k] - y[k]                    (Regelabweichung)
#   P      = Kp * e[k]
#   I[k]   = I[k-1] + Ki * T * e[k]         (Euler-Vorwärts-Integration)
#   D      = Kd * (e[k] - e[k-1]) / T       (Rückwärts-Differenz)
#   u[k]   = P + I[k] + D
#
# Variable-Mapping (aus Aufgabenstellung):
#   self.reference_value  = Führungsgrösse r
#   actual_value          = Messgrösse y
#   self.error_linear     = e[k]
#   error_linear_old      = e[k-1]
#   self.error_integral   = I[k]
#   error_derivative      = D
#   Rückgabewert          = Stellgrösse u

class PIDController:
    """Zeit-diskreter PID-Regler mit Euler-Diskretisierung."""

    T = 0.01  # Abtastperiode in Sekunden (100Hz)

    def __init__(self, kp: float, ki: float, kd: float,
                 output_min: float = -1.0, output_max: float = 1.0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_min = output_min
        self.output_max = output_max

        self.reference_value = 0.0
        self.error_linear    = 0.0
        self.error_integral  = 0.0

    def set_reference(self, reference: float):
        self.reference_value = reference

    def calculate_controller_output(self, actual_value: float) -> float:
        error_linear_old = self.error_linear

        # Regelabweichung
        self.error_linear = self.reference_value - actual_value

        # Fehlerableitung (Rückwärts-Differenz)
        error_derivative = self.kd * (self.error_linear - error_linear_old) / self.T

        # Anteile berechnen
        p_part = self.kp * self.error_linear
        i_part = self.error_integral
        d_part = error_derivative

        output = p_part + i_part + d_part

        # Anti-Windup: Integral nur aktualisieren wenn Ausgang nicht gesättigt.
        # Verhindert, dass der Integrator während Sättigung unkontrolliert anwächst.
        saturated = output > self.output_max or output < self.output_min
        if not saturated:
            self.error_integral = self.error_integral + self.ki * self.T * self.error_linear

        # Ausgabe begrenzen
        output = max(self.output_min, min(self.output_max, output))

        return output

    def reset(self):
        self.error_linear   = 0.0
        self.error_integral = 0.0


# --- Software-Test (läuft auf dem PC, nicht zwingend auf dem Pico) ---
def test_step_response():
    """
    Testet den PID-Regler mit einer Sprung-Antwort.
    Einfaches PT1-Streckenmodell: y[k] = y[k-1] + T/tau * (u[k-1] - y[k-1])
    """
    kp, ki, kd = 2.0, 10.0, 0.05  # Ki=10: aggressiver I-Anteil für schnelle Konvergenz
    controller = PIDController(kp, ki, kd, output_min=-1.0, output_max=1.0)
    controller.set_reference(1.0)   # Sprung auf Sollwert 1.0

    # PT1-Strecke Parameter
    tau = 0.5   # Zeitkonstante
    T   = PIDController.T

    y = 0.0     # Ausgangsgrösse
    u = 0.0     # Stellgrösse

    print(f"{'Zeit [s]':>10} {'Soll':>8} {'Ist':>8} {'Stell.':>8} {'Fehler':>8}")
    print("-" * 46)

    for k in range(500):
        t = k * T

        # Regler berechnen
        u = controller.calculate_controller_output(y)

        # Strecke simulieren (PT1)
        y = y + T / tau * (u - y)

        if k % 10 == 0:
            print(f"{t:>10.2f} {controller.reference_value:>8.3f} {y:>8.3f} {u:>8.3f} {controller.error_linear:>8.3f}")

    print("\nTest abgeschlossen.")
    final_error = abs(controller.reference_value - y)
    assert final_error < 0.01, f"Regler konvergiert nicht! Fehler: {final_error:.4f}"
    print("OK: Regler konvergiert auf Sollwert.")

if __name__ == "__main__":
    test_step_response()
