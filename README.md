![Zwei Cue-Boxen, verbunden mit einem Kabel: Bühne und Technik melden sich bereit, die Technik schickt „Vorhang AUF“, die Bühne bestätigt, dann ruft die Technik](bilder/cue-box.gif)

# Stage Cue-Box

Zwei Tischboxen für Veranstaltungen: eine steht bei der Technik, eine hinter der Bühne. Auf dem Touchscreen sieht jede Seite sofort, ob die andere bereit ist. Verbunden sind sie über ein einziges XLR-Kabel, ohne WLAN und ohne Handy.

| Funktion | So geht es |
|---|---|
| **Bereit** | Einmal antippen, und beide Boxen zeigen deinen Stand: Grün für bereit, Rot für nicht bereit |
| **Kurztexte** | Feste Meldungen wie „Vorhang AUF“ oder „Noch 5 Minuten“ erscheinen groß auf der anderen Box |
| **Ruf** | Auf der anderen Box blinkt ein roter Rahmen |
| **Kabel ab** | Beide Boxen melden nach einer Sekunde „KEINE LEITUNG“ |

Das Licht im Kabel ist in der Animation verlangsamt, damit man den Weg der Meldung sieht.

## 3D-Druckdateien

Jedes Teil wird **zweimal** gedruckt, einmal je Box. Ein Klick auf den Dateinamen öffnet das Teil drehbar in 3D.

| | |
|:---:|:---:|
| ![Kopf vorn](bilder/druck_1.png)<br>**[1_kopf_front.stl](gehaeuse/1_kopf_front.stl)**<br>Front nach unten | ![Kopfdeckel](bilder/druck_2.png)<br>**[2_kopf_deckel.stl](gehaeuse/2_kopf_deckel.stl)**<br>Rückseite nach unten |
| ![Ständer](bilder/druck_3.png)<br>**[3_staender_v4.1.stl](gehaeuse/3_staender_v4.1.stl)**<br>Dach nach unten, ohne Stützen | ![Bodenplatte](bilder/druck_4.png)<br>**[4_bodenplatte.stl](gehaeuse/4_bodenplatte.stl)**<br>flach |

PETG oder PLA, 0,2 mm Schicht, 4 Wandlinien. Teileliste, Maße, Schaltplan und Zusammenbau stehen in der [Zeichnung (PDF)](gehaeuse/cue-box_v4.2_zeichnung.pdf). Zum Ändern gibt es das [STEP-Modell](gehaeuse/cue-box_v4.1.step).

## Technik

- 2 × Elecrow CrowPanel 5″ (ESP32-S3, 800 × 480, Touch)
- RS485 über 3-poliges XLR-Kabel, direkt von Box zu Box. **Nicht über Pult oder Stagebox und nie mit Phantomspeisung**, das kann die Module zerstören.
- Je Box ein eigenes 5-V-Netzteil mit 2 A
- Software mit ESPHome und LVGL, fertige Firmware liegt bei: [Anleitung zum Bespielen](esphome/README.md)

## Stand

Das erste Display läuft. Das zweite kommt am 28.12.2026, danach wird die Verbindung zum ersten Mal auf echter Hardware getestet. Das Gehäuse ist konstruiert, der Probedruck steht noch aus. Einzelheiten und nächste Schritte: [UEBERGABE.md](UEBERGABE.md)

## Ordner

| Ordner | Inhalt |
|---|---|
| [gehaeuse/](gehaeuse/) | Druckdateien, Zeichnung, STEP, Modell-Quelltext |
| [esphome/](esphome/) | Software, fertige Firmware, Übertragungstest |
| [bilder/](bilder/) | Animation und Vorschaubilder, Skripte dazu in `bilder/quelle/` |
| [quelle_pdf/](quelle_pdf/) | Skripte für die Zeichnung |
| [elecrow/](elecrow/) | Herstellerunterlagen zum Display, Rechte bei Elecrow |
