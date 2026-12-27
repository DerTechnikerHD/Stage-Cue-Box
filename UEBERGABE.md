# Cue-Box Technik ↔ Bühne: Übergabe

Stand 27.12.2026, nach der Rückmeldung von Lucas. Diese Datei reicht zusammen mit den Dateien im Repo, um ohne den alten Chat weiterzuarbeiten.

## Worum es geht

Zwei Tischboxen für die TG Forchtenberg, eine oben bei der Technik, eine unten hinter der Bühne. Beide zeigen sich gegenseitig „bereit“ oder „nicht bereit“, schicken feste Kurztexte und können rufen. Anlass ist die Jahresfeier im Januar 2027. **Der Aufbau beginnt am Samstag, 09.01.2027.**

Die Cue-Box ist ein eigenes Gerät und hat nichts mit dem Antrieb der Vorhang-Seilwinde zu tun.

## Was Lucas festgelegt hat

- Verbindung nur per Kabel über vorhandenes 3-poliges XLR, kein WLAN. Möglichst einfach.
- Zwei ESP32 mit RS485, je Box ein Elecrow CrowPanel 5″ (DIS07050H, Platine V3.0).
- Bereit wird in beide Richtungen grün angezeigt.
- Kein Telefon und keine Sprechverbindung. Verständigt wird nur über die Boxen, notfalls per WhatsApp.
- RUF bleibt, aber nur als blinkender roter Rahmen auf der Gegenstelle.
- Gehäuse dünn, Rand ums Display so schmal wie möglich, XLR und USB-C im Ständer.
- Druckteile ohne unnötige Überhänge, weil die viel Druckzeit kosten.
- CAD-PDFs bekommen eine Titelseite mit mehrfarbiger 3D-Darstellung. Maße werden gemessen oder aus Herstellerdaten genommen, nicht geschätzt.

## Aktueller Stand

| Bereich | Stand |
|---|---|
| Display OBEN | Bespielt mit der neuen Version, fehlerfrei zurückgelesen |
| Flackern | Behoben. Lucas hat am 27.12.2026 bestätigt, dass das Bild auf OBEN ruhig ist |
| Display UNTEN | Kommt am Montag, 28.12.2026. Noch nicht bespielt. Die neue Firmware dafür liegt fertig auf dem ZBook |
| RS485 zwischen den Boxen | Nur am PC simuliert, noch nie auf echter Hardware gelaufen |
| Gehäuse | Konstruiert und gegen das 3D-Modell von Elecrow auf Kollision geprüft |
| Druck | Einen Ständer der älteren Form hat Lucas gedruckt. Der Druck der übrigen Teile ist nicht bestätigt |
| Verdrahtung | Geplant (PDF, Blatt 3), Aufbau nicht bestätigt |

## Nächste Schritte

1. Ab 28.12.: das zweite Display anstecken, MAC lesen, Originalinhalt sichern und als UNTEN bespielen.
2. Beide Displays mit den RS485-Modulen verbinden und auf dem Tisch testen: Bereit, Texte, Ruf mit rotem Rahmen, Kabel abziehen.
3. Einen Kopf zur Probe drucken und das Display einlegen, danach den Rest.

## Offene Fragen an Lucas

- Passt die Taste „Alles klar“? Sie ersetzt „Ans Telefon“ und war ein Vorschlag von Claude.

Geklärt am 27.12.2026: Ein XLR-Weg ist vorhanden. Weiterhin gilt: **Über Pult oder Stagebox geht es nicht, und Phantomspeisung auf der Leitung kann die RS485-Module zerstören.**

## Displays und Bespielen

Die Displays werden vom ZBook aus bespielt (Linux Mint, Ordner `/home/lucaskoffler/AI_Projekte/cue-box`).

| Display | MAC | Hinweis |
|---|---|---|
| OBEN | 94:a9:90:ec:f8:94 | 4 MB Flash, 8 MB PSRAM, Anschluss `/dev/ttyUSB0` (CH340) |
| UNTEN | noch unbekannt | muss dieselben Speichergrößen haben |
| fremdes Gerät | f4:12:fa:f8:d1:28 | 16 MB Flash, hing zeitweise am ZBook. **Nicht beschreiben** |

Vor jedem Schreiben die MAC lesen. Im Ordner `cue-box` auf dem ZBook:

```bash
# Gerät prüfen (nur lesen)
.venv/bin/esptool --port /dev/ttyUSB0 flash-id

# Original des zweiten Displays sichern
.venv/bin/esptool --port /dev/ttyUSB0 read-flash 0 0x400000 sicherung/crowpanel_original_unten.bin

# UNTEN bespielen und prüfen
.venv/bin/esptool --port /dev/ttyUSB0 write-flash 0x0 esphome/firmware/cue-unten.factory.bin
.venv/bin/esptool --port /dev/ttyUSB0 verify-flash 0x0 esphome/firmware/cue-unten.factory.bin
```

Startet der Upload nicht: BOOT halten, RESET kurz drücken, BOOT loslassen.

Auf dem ZBook liegen außerdem:
- `esphome/`: Quelltext und die dort gebaute neue Firmware für beide Boxen
- `.venv/`: esptool und ESPHome 2026.12.2
- `sicherung/crowpanel_original_94a990ecf894.bin`: Originalinhalt von Display OBEN
- `sicherung/esphome-vor-flackerfix-20261227-0115`: Stand vor der Flacker-Korrektur

`.venv/` und `sicherung/` sind nicht im Repo, sie liegen nur auf dem ZBook.

## Software

ESPHome mit LVGL, ohne WLAN und ohne Home Assistant.

| Datei | Inhalt |
|---|---|
| `oben.yaml`, `unten.yaml` | je Box: Name der Gegenstelle, Helligkeit |
| `gemeinsam.yaml` | Hardware: Display, Touch, RS485, Beleuchtung |
| `oberflaeche.yaml` | Bildschirm und Anzeige-Logik |
| `cuebox.h` | Übertragung und die Texte (`TEXTE_OBEN`, `TEXTE_UNTEN`) |
| `test/protokoll_test.cpp` | Test der Übertragung am PC |

- Oben fragt alle 100 ms ab, unten antwortet. Übertragen wird immer der ganze Zustand mit Prüfsumme. Nach 1 s ohne Antwort zeigt die Box „KEINE LEITUNG“.
- Werden Texte geändert, müssen **beide** Boxen neu bespielt werden. Übertragen wird nur die Nummer.
- RS485: Senden an IO43 (Stecker UART0), Empfangen an IO38 (Stecker GPIO_D), 19200 Baud. IO44 bleibt frei, dort hängt der USB-Chip.
- Der Touch wird über den Baustein PCA9557 (Adresse 0x18) zurückgesetzt.
- Über USB gibt es kein Log, der Sendepin gehört dem RS485-Modul.
- Eigene C++-Typen nicht über `globals:` anlegen, das kompiliert nicht. Deshalb gibt es `cuebox::box()`.
- `rpi_dpi_rgb` entfällt laut ESPHome ab Version 2027.5.0, Nachfolger ist `mipi_rgb`.

### Flackern: was geändert wurde

Die erste Version lief mit 12 MHz Pixeltakt, das sind nur 28 Bilder pro Sekunde. Das ist die wahrscheinliche, nicht bewiesene Ursache. Neu sind:

- 16 MHz, also 37 Bilder pro Sekunde
- Zeitwerte für dieses Display: horizontal 8/4/43, vertikal 8/4/12
- Programm und Daten aus dem PSRAM, 64-Byte-Cache-Zeilen

### Wenn es weiter flackert

Immer nur eine Sache ändern:
1. Ständig unruhig: Pixeltakt auf 20 MHz.
2. Nur die Helligkeit pulsiert: Beleuchtung (GPIO2) auf 100 % stellen und ein anderes Netzteil probieren.
3. Nur beim Antippen: Dann wird beim Neuzeichnen sichtbar übermalt. Dagegen hilft ein zweiter Bildspeicher, den ESPHome hier nicht anbietet.

Das Skill-Paket `esp32-hmi-display` von Lucas hilft bei der Diagnose. Seine Code-Vorlage gilt für ein Guition-Display mit Arduino und passt nicht zu ESPHome.

## Gehäuse

Kopf 141,2 × 83,9 × 15,4 mm, 65° Neigung, Gesamthöhe 88 mm, Tiefe 86 mm. Die Platine ist 137,2 mm breit, schmaler geht es mit diesem Display nicht.

| Datei in `gehaeuse/` | Stück | Drucklage |
|---|---|---|
| `1_kopf_front.stl` | 2 | Front nach unten |
| `2_kopf_deckel.stl` | 2 | Rückseite nach unten |
| `3_staender_v4.1.stl` | 2 | Dach nach unten, ohne Stützen |
| `4_bodenplatte.stl` | 2 | flach |

PETG oder PLA, 0,2 mm Schicht, 4 Wandlinien. Teileliste, Löt- und Schaltplan, Maße und Zusammenbau stehen im PDF `cue-box_v4.2_zeichnung.pdf`.

Wichtig beim Aufbau:
- Neben dem Display ist kein Platz für Stecker. Je Box werden sechs Drähte direkt angelötet, 5 V an die Diode D3. Den Punkt vorher durchmessen.
- USB-C im Ständer liefert nur Strom. Bespielt wird über die Öffnung seitlich am Kopf. **Nie beide USB-Anschlüsse gleichzeitig anstecken.**
- Jede Box braucht ein eigenes 5-V-Netzteil mit 2 A.
- Angenommen und nicht gemessen: XLR und USB-C höchstens 35 mm tief, USB-Stecker zum Bespielen höchstens 12,5 × 8 mm.
- Leer kippt die Box ab etwa 2,4 N Druck auf das Bereit-Feld (gerechnet). Mit 200 g Unterlegscheiben hinten sind es etwa 2,8 N.

## Konstruktion und PDF neu erzeugen

`gehaeuse/cue-box_v4.1_gehaeuse.py` ist das Modell (Python, CadQuery 2.8). Die Skripte in `quelle_pdf/` erwarten feste Pfade:

1. Alles aus `quelle_pdf/` nach `/tmp/w` kopieren.
2. `elecrow/3D_File_CrowPanel_5.0-ESP32_HMI-3.0.zip` nach `/tmp/dl/a/` entpacken.
3. In `/tmp/w`: `python cad41.py out41` (STL, STEP, Kollisionsprüfung), `python titel41.py` (3D-Bilder), `python pdf42.py` (schreibt `v42.html`).
4. `google-chrome --headless --no-pdf-header-footer --print-to-pdf=v42.pdf v42.html`

## Inhalt des Repos

- `UEBERGABE.md`: diese Datei
- `gehaeuse/`: PDF, 4 STL, STEP, Modell-Quelltext
- `esphome/`: Quelltext, Test, fertige Firmware für beide Boxen
- `quelle_pdf/`: Skripte für Zeichnung und PDF
- `bilder/`: Animation und Vorschaubilder für die Startseite. In `quelle/` zuerst `modelle.py`, dann `animation.py` und `druckteile.py` (Python mit cadquery, pyvista, pillow, imageio-ffmpeg; Schrift Roboto aus `esphome/.esphome/font`)
- `elecrow/`: 3D-Modell, Maßzeichnung und Schaltplan des Displays vom Hersteller

Die älteren Gehäuse (V1 bis V3) fehlen absichtlich, sie sind überholt.
