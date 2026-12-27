# Cue-Box: Displays bespielen

Zwei Elecrow CrowPanel 5" (DIS07050H, V3.0) per USB-C. Kein WLAN, kein Home Assistant noetig.

**Gehaeuse V4:** Bespielt wird ueber die kleine Oeffnung seitlich am Kopf, nicht ueber die USB-C-Buchse im Staender (nur Strom). Vorher das Netzteil am Staender abziehen, nie beide gleichzeitig.
Getestet mit ESPHome 2026.12.2 (Display OBEN läuft damit ruhig, RS485 zwischen den Boxen bisher nur am PC simuliert).

    pip install esphome==2026.12.2
    esphome run oben.yaml      # Display fuer die Technik, danach umstecken
    esphome run unten.yaml     # Display fuer die Buehne

- Beim Start nach dem Anschluss fragen lassen und den COM-Port des CH340 waehlen.
  Erscheint keiner, fehlt unter Windows der CH340-Treiber.
- Immer nur ein Display anstecken und gleich beschriften, sonst sind oben und unten vertauscht.
- Startet der Upload nicht: BOOT halten, RESET kurz druecken, BOOT loslassen.
- Kein Log ueber USB: der Sendepin gehoert dem RS485-Modul.
- Fertige Firmware ohne Kompilieren: `firmware/cue-oben.factory.bin` und `cue-unten.factory.bin`,
  z. B. `esptool --chip esp32s3 write-flash 0x0 firmware/cue-oben.factory.bin`

Texte aendern: `cuebox.h`, Listen TEXTE_OBEN und TEXTE_UNTEN. Danach beide Displays neu bespielen.
Ruf: auf der Gegenstelle blinkt 4 s lang ein roter Rahmen.
Bild: 16 MHz Pixeltakt, 37 Bilder/s (`gemeinsam.yaml`), gegen das Flackern der ersten Version.
Helligkeit: `helligkeit` in oben.yaml und unten.yaml.
Protokolltest am PC: `g++ -o t test/protokoll_test.cpp && ./t`
