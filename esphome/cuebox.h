#pragma once
// Cue-Box: Protokoll und Logik fuer beide Boxen. Ohne ESPHome-Abhaengigkeit, daher am PC testbar.
// Oben fragt alle 100 ms, unten antwortet. So sendet nie beides gleichzeitig auf RS485.
// Uebertragen wird immer der ganze Zustand, ein verlorenes Telegramm holt das naechste nach.
#include <cstdint>
#include <cstdio>
#include <string>

namespace cuebox {

// Meldungen je Box. Muss in beiden Boxen gleich sein, denn uebertragen wird nur die Nummer.
// Platz 0 = keine Meldung. Die Tasten auf dem Display zeigen dieselben Texte.
static const uint8_t ANZAHL = 7;
static const char *const TEXTE_OBEN[ANZAHL] = {"", "Noch 5 Minuten", "Noch 1 Minute", "Vorhang AUF",
                                               "Vorhang ZU", "Bitte warten", "Alles klar"};
static const char *const TEXTE_UNTEN[ANZAHL] = {"", "Brauche 5 Minuten", "Brauche 1 Minute", "Vorhang ist auf",
                                                "Vorhang ist zu", "Problem", "Alles klar"};

static const uint32_t ABFRAGE_MS = 100, AUSFALL_MS = 1000, RUF_MS = 4000, NEU_MS = 4000;

inline uint8_t crc8(const char *d, size_t n) {
  uint8_t c = 0;
  while (n--) {
    c ^= (uint8_t) *d++;
    for (int i = 0; i < 8; i++) c = (c & 0x80) ? (c << 1) ^ 0x07 : c << 1;
  }
  return c;
}

class Box {
 public:
  explicit Box(bool oben) : oben_(oben) {}

  // Eigene Bedienung
  void bereit_umschalten() { bereit_ = !bereit_; }
  void rufen() { ruf_ = (ruf_ + 1) & 0x0F; }
  // Nochmal dieselbe Meldung = zuruecknehmen
  void melden(uint8_t nr) { meldung_ = (nr >= ANZAHL || nr == meldung_) ? 0 : nr; }

  // Empfang, Zeichen fuer Zeichen
  void zeichen(char c, uint32_t jetzt) {
    if (c == '$') { n_ = 0; aktiv_ = true; return; }
    if (!aktiv_) return;
    if (c == '\n') { aktiv_ = false; auswerten_(jetzt); return; }
    if (n_ >= sizeof(puffer_)) { aktiv_ = false; return; }
    puffer_[n_++] = c;
  }

  // Liefert ein Telegramm, wenn jetzt gesendet werden soll, sonst einen leeren Text
  std::string senden(uint32_t jetzt) {
    if (oben_) {
      if (gesendet_ && jetzt - letzte_sendung_ < ABFRAGE_MS) return "";
      gesendet_ = true;
      letzte_sendung_ = jetzt;
    } else {
      if (!antwort_) return "";
      antwort_ = false;
    }
    char t[12];
    snprintf(t, sizeof(t), "$%c%c%X%X", oben_ ? 'O' : 'U', bereit_ ? '1' : '0', ruf_, meldung_);
    char v[16];
    snprintf(v, sizeof(v), "%s%02X\n", t, crc8(t + 1, 4));
    return v;
  }

  // Anzeige
  bool verbunden(uint32_t jetzt) const { return empfangen_ && jetzt - letzter_empfang_ < AUSFALL_MS; }
  bool bereit() const { return bereit_; }
  bool gegen_bereit(uint32_t jetzt) const { return verbunden(jetzt) && gegen_bereit_; }
  bool ruf_aktiv(uint32_t jetzt) const { return gerufen_ && jetzt - ruf_start_ < RUF_MS; }
  bool meldung_neu(uint32_t jetzt) const { return neu_ && jetzt - neu_start_ < NEU_MS; }
  uint8_t meldung() const { return meldung_; }
  const char *text(uint8_t nr) const { return (oben_ ? TEXTE_OBEN : TEXTE_UNTEN)[nr < ANZAHL ? nr : 0]; }
  const char *gegen_meldung(uint32_t jetzt) const { return verbunden(jetzt) ? (oben_ ? TEXTE_UNTEN : TEXTE_OBEN)[gegen_meldung_] : ""; }

  bool blink(uint32_t jetzt) const { return (jetzt / 250) % 2 == 0; }

 private:
  static int hex_(char c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }

  void auswerten_(uint32_t jetzt) {
    if (n_ != 6) return;
    int h = hex_(puffer_[4]), l = hex_(puffer_[5]), ruf = hex_(puffer_[2]), m = hex_(puffer_[3]);
    if (h < 0 || l < 0 || ruf < 0 || m < 0 || m >= ANZAHL) return;
    if (crc8(puffer_, 4) != h * 16 + l) return;
    if (puffer_[0] != (oben_ ? 'U' : 'O')) return;  // eigenes Echo
    if (puffer_[1] != '0' && puffer_[1] != '1') return;
    if (empfangen_ && verbunden(jetzt)) {
      if (ruf != gegen_ruf_) { gerufen_ = true; ruf_start_ = jetzt; }
    }
    if (m != gegen_meldung_ && m) { neu_ = true; neu_start_ = jetzt; }
    gegen_ruf_ = ruf;  // nach Neustart oder Ausfall nur abgleichen, nicht klingeln
    gegen_meldung_ = m;
    gegen_bereit_ = puffer_[1] == '1';
    empfangen_ = true;
    letzter_empfang_ = jetzt;
    antwort_ = !oben_;
  }

  const bool oben_;
  bool bereit_ = false, gegen_bereit_ = false, gerufen_ = false, neu_ = false;
  bool empfangen_ = false, antwort_ = false, gesendet_ = false, aktiv_ = false;
  uint8_t ruf_ = 0, gegen_ruf_ = 0, meldung_ = 0, gegen_meldung_ = 0;
  uint32_t letzte_sendung_ = 0, letzter_empfang_ = 0, ruf_start_ = 0, neu_start_ = 0;
  char puffer_[6];
  size_t n_ = 0;
};

#ifdef CUE_OBEN  // kommt aus gemeinsam.yaml: true = Box oben, false = Box unten
inline Box &box() {
  static Box b(CUE_OBEN);
  return b;
}
#endif

}  // namespace cuebox
