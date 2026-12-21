# HA Heating Manager

Die **Heizungszentrale** bündelt Thermostate, Fensterkontakte und Temperaturfühler je Raum in Home Assistant. Im deutschsprachigen Administrationspanel kannst du Wochenpläne erstellen, Abwesenheit und Urlaub berücksichtigen und prüfen, wann ein Raum seine Zieltemperatur erreicht.

## Installation über den Marketplace oder HACS

1. Erstelle vor einem Update ein Home-Assistant-Backup.
2. Öffne ab Home Assistant 2026.11 **Einstellungen → Marketplace** oder bei älteren Installationen HACS. Nutze das Menü für benutzerdefinierte Repositories. Füge `https://github.com/HA-Heating-Manager/ha-heating-manager` als **Integration** hinzu.
3. Lade **HA Heating Manager** herunter und starte Home Assistant neu.
4. Wähle **Einstellungen → Geräte & Dienste → Integration hinzufügen → HA Heating Manager**. Öffne als Administrator die **Heizungszentrale** in der Seitenleiste.

Alternativ kopierst du den gesamten Ordner `custom_components/ha_heating_manager` nach `/config/custom_components/` und startest Home Assistant neu. Das mitgelieferte Icon benötigt Home Assistant ab 2026.3.

## Den ersten Raum einrichten

Für den eigenständigen Betrieb brauchst du weder eine bestehende Automation noch einen externen Zeitplan.

Lege einen Raum an, ordne seine Heizkörperthermostate zu und ergänze bei Bedarf einen externen Fühler und Fensterkontakte. Hinterlege die Heizzeiten. Prüfe im Testbetrieb die berechneten Sollwerte bei geöffnetem Fenster und beim nächsten Zeitwechsel.

**Im aktiven Betrieb kann die Integration reale Thermostate steuern.** Speichere mindestens einen Raum und wähle in der Übersicht **Steuerung aktivieren**. Lass das Eingabefeld für den eigenständigen Betrieb leer. Stelle sicher, dass keine andere Regel dieselben Geräte steuert.

Optional kannst du bisherige Heizregeln als kommagetrennte IDs angeben (z. B. `automation.heizung_bad, switch.schedule_buero`). Nur diese Regeln werden ausgeschaltet und laufende Automationsaktionen gestoppt. **Steuerung beenden** stellt deren vorherigen Ein/Aus-Zustand wieder her. Ohne Altregeln bleiben die zuletzt gesetzten Thermostatwerte bestehen. Prüfe nach einem Update den Betriebsmodus und die tatsächlichen Gerätezustände.

## Einen Zeitraum auswerten

Öffne **Analyse & Export**, wähle Zeitraum und Profil und entpacke die heruntergeladene ZIP-Datei.

- **Für Menschen** enthält den offline lesbaren `Analysebericht.html` und Messwerte als CSV. Vergleiche zuerst die auswertbaren Stunden. Ein Raum mit zwei Stunden Messdauer ist nur eingeschränkt mit einem ganzen Tag vergleichbar.
- **Für KI** enthält eine Analyseanleitung, die aktuelle Konfiguration, Datenqualität, Messwerte und das Ereignisprotokoll.
- **Für Menschen und KI** kombiniert beide Ordner.

Die Auswertung nutzt den Home-Assistant-Recorder. Fehlen Werte, prüfe die Aufbewahrungsdauer und ob der Raumthermostat aufgezeichnet wird. Der Bericht schreibt Messwerte bis zur nächsten Meldung fort. Heizzeiten erlauben keine Verbrauchsberechnung.

Der Export überträgt keine Daten automatisch an einen KI-Dienst. Prüfe Dateien vor der Weitergabe. Auch pseudonymisierte Zeitpläne können Rückschlüsse auf Anwesenheit zulassen.

## Entwicklung und Fehlerberichte

`python3 -m unittest discover -s tests` prüft die Logik. Ein Test mit realen Geräten bleibt erforderlich. Bitte gib bei [Fehlerberichten](https://github.com/HA-Heating-Manager/ha-heating-manager/issues) die Versionen von Home Assistant und Heating Manager, den Betriebsmodus und Schritte zur Reproduktion an. Veröffentliche keine privaten Exporte.

[MIT-Lizenz](LICENSE)
