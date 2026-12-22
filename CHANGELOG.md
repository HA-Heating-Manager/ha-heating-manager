## 0.3.5 – Raumtemperatur und Wochenpläne

- Begrenzte Nachregelung bei anhaltender Abweichung zwischen Raum und Heizkörper. Veraltete externe Messwerte lösen einen Wechsel auf die interne Messung aus.
- Die Übersicht trennt Raumsoll, gemeldetes und geplantes Gerätesoll und erläutert Bereitschaft.
- Wochenpläne lassen sich beim Einrichten vollständig oder unter Heizzeiten einzeln kopieren.

Nach manueller Installation Home Assistant neu starten und Raum- sowie Gerätesoll kontrollieren.

## 0.3.4 – Thermostate ohne Schrittweite

Bei fehlender Schrittweite übernimmt die Geräteintegration die Genauigkeit. Ungültige Angaben blockieren nur das betroffene Gerät. Das Panel erklärt Einschränkungen auf Deutsch. Raumthermostate verwenden die neue Temperatur-API.

## 0.3.3 – Umzug in die GitHub-Organisation HA-Heating-Manager

Repository-Links und Veröffentlichungsworkflow verwenden die neue Adresse. Wegen der bereinigten Commit-Historie sollten Entwickler das Repository neu klonen. Keine Änderung der Heizungsregelung.

## 0.3.2 – Marketplace-Vorbereitung

HACS und Hassfest prüfen die Integration vor der Veröffentlichung. Die Heizungsregelung bleibt gegenüber 0.3.1 unverändert.

## 0.3.1 – Eigenständiger Betrieb

Die Steuerung lässt sich in der Übersicht ohne bestehende Automationen oder Zeitpläne aktivieren. Vorhandene Übernahmen bleiben beim Neustart erhalten. Das Manifest ist für Hassfest sortiert.

## 0.3.0 – Erste Veröffentlichung

- Heizungszentrale mit Raumverwaltung, Zeitplänen, Fensterregeln und Testbetrieb.
- Offline-Bericht mit Raumvergleich, Stunden oberhalb und unterhalb des Zielbereichs und erkennbaren Datenlücken bei nicht verfügbaren Zuständen.
- Getrennte Exportprofile für Menschen und KI sowie lokales Integrationsicon ab Home Assistant 2026.3.

Vor dem Update ein Backup erstellen und danach Home Assistant neu starten. Der aktive Betrieb kann Thermostate steuern und ausgewählte bisherige Heizregeln deaktivieren. Bitte Betriebsmodus und Sollwerte prüfen.
