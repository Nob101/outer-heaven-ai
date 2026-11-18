

import time
from datetime import datetime, timedelta

class AuthMiddleware:
    def __init__(self, max_attempts: int = 3, lockout_hours: int = 4):
        self.max_attempts = max_attempts
        self.lockout_duration = timedelta(hours=lockout_hours)
        self.failed_attempts = 0
        self.locked_until = None

    def is_locked(self) -> bool:
        """Prüft, ob der Zugang aktuell wegen zu vieler Fehlversuche gesperrt ist."""
        if self.locked_until:
            if datetime.now() < self.locked_until:
                return True
            else:
                #NEW: Sperrfrist abgelaufen – Reset
                self.locked_until = None
                self.failed_attempts = 0
        return False

    def get_dynamic_challenge(self) -> str:
        """
        Generiert eine hochspezifische, nicht-triviale Challenge-Frage.
        Beispiel: Basierend auf den letzten 4 Ziffern einer Referenz/Lieferung.
        """
        # In einer echten Umgebung aus einer lokalen DB/JSON geladen:
        return "Sicherheitsprüfung: Bitte gib die letzten 4 Ziffern der letzten Lieferdienst-Bestellung ein."

    def verify_credentials(self, password_input: str, correct_password: str, challenge_input: str, correct_challenge_answer: str) -> tuple[bool, str]:
        """
        Validiert Passwort und dynamische Frage/Antwort-Challenge.
        """
        if self.is_locked():
            remaining_time = self.locked_until - datetime.now()
            hours, remainder = divmod(remaining_time.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            return False, f"Zugang gesperrt! Verbleibende Sperrzeit: {hours}h {minutes}m."

        # Prüfung von Passwort UND dynamischer Antwort
        if password_input == correct_password and challenge_input == correct_challenge_answer:
            self.failed_attempts = 0
            return True, "Authentifizierung erfolgreich."
        else:
            self.failed_attempts += 1
            remaining = self.max_attempts - self.failed_attempts
            
            if self.failed_attempts >= self.max_attempts:
                self.locked_until = datetime.now() + self.lockout_duration
                return False, f"3 Fehlversuche erreicht! System für {self.lockout_duration.seconds // 3600} Stunden gesperrt."
            
            return False, f"Zugangsdaten oder Challenge-Antwort falsch. Verbleibende Versuche: {remaining}"