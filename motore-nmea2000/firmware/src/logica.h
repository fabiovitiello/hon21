// Conversioni, taratura e comandi. Nessuna dipendenza da Arduino: si prova anche sul computer (prova/prova.cpp).
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

enum Funzione : uint8_t { SPENTO, OLIO, ACQUA, INV_PRESS, INV_TEMP, GASOLIO, OLIO_TEMP, N_FUNZ };
static const char *const NOMI[N_FUNZ] = {"spento", "olio", "acqua", "inv-press", "inv-temp", "gasolio", "olio-temp"};
static const char *const UNITA[N_FUNZ] = {"", "bar", "C", "bar", "C", "%", "C"};
constexpr int MAXP = 10;

struct Canale {              // una curva: x = ohm (modo D) oppure V sensore / V batteria (modo S)
  uint8_t funz = SPENTO;
  char modo = 'D';
  uint8_t n = 0;
  float x[MAXP] = {}, y[MAXP] = {};
};
struct Config {
  uint32_t versione = 1;
  Canale c[6];
  float impulsi = 0;         // impulsi per giro motore; 0 = contagiri non tarato
};
struct Misure {              // medie grezze dei convertitori, 0-4095
  float s[6] = {}, vp = 0, bat = 0, a[6] = {};
  float hz = 0;
};

inline float vBatt(const Misure &m) { return m.bat / 4096.f * 3.3f * 11.f; }

// Valore elettrico del sensore; NAN se il filo e' interrotto o in corto
inline float leggiX(const Canale &c, const Misure &m, int i) {
  if (c.modo == 'S') {
    if (m.bat < 1000) return NAN;                       // batteria sotto 9 V: lettura inutile
    float r = m.s[i] / m.bat;
    return (r < 0.004f || r > 0.95f) ? NAN : r;
  }
  if (m.vp < 2500) return NAN;
  float r = m.s[i] / m.vp;
  if (r > 0.90f || r < 0.007f) return NAN;              // oltre 2400 ohm o sotto 2 ohm
  return 270.f * r / (1 - r);
}
// Interpolazione; fuori dalla curva resta all'estremo
inline float curva(const Canale &c, float x) {
  if (std::isnan(x) || c.n < 2) return NAN;
  if (x <= c.x[0]) return c.y[0];
  for (int i = 1; i < c.n; i++)
    if (x <= c.x[i]) return c.y[i - 1] + (c.y[i] - c.y[i - 1]) * (x - c.x[i - 1]) / (c.x[i] - c.x[i - 1]);
  return c.y[c.n - 1];
}
inline float valore(const Config &k, const Misure &m, uint8_t f) {
  for (int i = 0; i < 6; i++) if (k.c[i].funz == f) return curva(k.c[i], leggiX(k.c[i], m, i));
  return NAN;
}
inline float giri(const Config &k, const Misure &m) { return k.impulsi > 0 ? m.hz * 60.f / k.impulsi : NAN; }

struct Allarmi {             // contatto verso massa = allarme; deve durare 1 s
  bool attivo[6] = {}; uint32_t da[6] = {};
  void aggiorna(const Misure &m, uint32_t ms) {
    if (m.bat < 1000) return;
    for (int i = 0; i < 6; i++) {
      float r = m.a[i] / m.bat;
      bool nuovo = attivo[i] ? r < 0.5f : r < 0.3f;
      if (nuovo == attivo[i]) da[i] = ms;
      else if (ms - da[i] >= 1000) { attivo[i] = nuovo; da[i] = ms; }
    }
  }
};

inline bool aggiungi(Canale &c, float x, float y) {     // inserisce in ordine di x; stesso x = sostituisce
  int i = 0;
  while (i < c.n && c.x[i] < x - fabsf(x) * 0.005f) i++;
  if (i < c.n && fabsf(c.x[i] - x) <= fabsf(x) * 0.005f) { c.x[i] = x; c.y[i] = y; return true; }
  if (c.n == MAXP) return false;
  for (int j = c.n; j > i; j--) { c.x[j] = c.x[j - 1]; c.y[j] = c.y[j - 1]; }
  c.x[i] = x; c.y[i] = y; c.n++; return true;
}

static const char AIUTO[] =
  "stato                      valori letti e trasmessi\n"
  "sensore N FUNZIONE MODO    N 1-6; spento olio acqua inv-press inv-temp gasolio olio-temp; MODO D o S come il ponticello\n"
  "vdo N                      curva VDO tipica, solo in modo D (olio 0-10 bar 10-184 ohm, acqua 40-120 C)\n"
  "punto N VALORE             registra la lettura di adesso come VALORE (bar, C, %)\n"
  "curva N X VALORE           aggiunge un punto a mano\n"
  "cancella N                 cancella la curva\n"
  "giri VALORE                motore acceso: tara il contagiri\n"
  "impulsi VALORE             impulsi per giro, se gia' noti\n";

// Esegue un comando. Ritorna true se la configurazione va salvata.
inline bool comando(Config &k, const Misure &m, const char *riga, std::string &out) {
  char cmd[16] = "", p1[16] = "", p2[16] = "", p3[16] = "", b[160];
  int np = sscanf(riga, "%15s %15s %15s %15s", cmd, p1, p2, p3);
  auto num = [](const char *s, float &v) { char *e; v = strtof(s, &e); return *s && !*e && std::isfinite(v); };
  out.clear();
  if (np < 1) return false;
  auto e = [&](const char *c) { return !strcmp(cmd, c); };
  if (e("stato")) {
    snprintf(b, sizeof b, "batteria %.1f V  contagiri %.1f Hz", vBatt(m), m.hz); out += b;
    if (k.impulsi > 0) { snprintf(b, sizeof b, " = %.0f giri/min (%.3f impulsi/giro)\n", giri(k, m), k.impulsi); out += b; } else out += " (da tarare)\n";
    for (int i = 0; i < 6; i++) {
      const Canale &c = k.c[i]; float x = leggiX(c, m, i), y = curva(c, x);
      snprintf(b, sizeof b, "S%d %-9s %c  ", i + 1, NOMI[c.funz], c.modo); out += b;
      if (std::isnan(x)) out += "filo interrotto o in corto"; else { snprintf(b, sizeof b, c.modo == 'S' ? "%.4f" : "%.1f ohm", x); out += b; }
      if (c.funz != SPENTO) { if (std::isnan(y)) out += "  non trasmesso"; else { snprintf(b, sizeof b, "  -> %.1f %s", y, UNITA[c.funz]); out += b; } }
      snprintf(b, sizeof b, "  (%d punti)\n", c.n); out += b;
    }
    return false;
  }
  float v, w;
  if (e("giri") || e("impulsi")) {
    if (!num(p1, v) || v <= 0) { out = "valore non valido\n"; return false; }
    if (e("giri")) { if (m.hz < 5) { out = "nessun segnale dal contagiri\n"; return false; } v = m.hz * 60.f / v; }
    k.impulsi = v; snprintf(b, sizeof b, "impulsi per giro: %.3f\n", v); out = b; return true;
  }
  bool ch = e("sensore") || e("vdo") || e("punto") || e("curva") || e("cancella");
  if (!ch) { out = AIUTO; return false; }
  int i = atoi(p1) - 1;
  if (i < 0 || i > 5) { out = "sensore da 1 a 6\n"; return false; }
  Canale &c = k.c[i];
  if (e("sensore")) {
    int f = 0; while (f < N_FUNZ && strcmp(p2, NOMI[f])) f++;
    if (f == N_FUNZ || (f && strcmp(p3, "D") && strcmp(p3, "S"))) { out = "uso: sensore N FUNZIONE D|S\n"; return false; }
    for (int j = 0; f && j < 6; j++) if (j != i && k.c[j].funz == f) { out = "funzione gia' usata da un altro sensore\n"; return false; }
    char mo = f ? p3[0] : c.modo;
    if (f != c.funz || mo != c.modo) c.n = 0;           // la vecchia curva non vale piu'
    c.funz = f; c.modo = mo; out = "fatto\n"; return true;
  }
  if (e("cancella")) { c.n = 0; out = "fatto\n"; return true; }
  if (c.funz == SPENTO) { out = "prima: sensore N FUNZIONE D|S\n"; return false; }
  if (e("vdo")) {
    static const float px[] = {10, 48, 82, 116, 151, 184}, py[] = {0, 2, 4, 6, 8, 10};
    static const float tx[] = {22, 29, 38, 51, 69, 95, 134, 193, 287}, ty[] = {120, 110, 100, 90, 80, 70, 60, 50, 40};
    bool pr = c.funz == OLIO, te = c.funz == ACQUA || c.funz == INV_TEMP || c.funz == OLIO_TEMP;
    if (c.modo != 'D' || !(pr || te)) { out = "solo olio, acqua, inv-temp, olio-temp in modo D\n"; return false; }
    c.n = pr ? 6 : 9;
    for (int j = 0; j < c.n; j++) { c.x[j] = pr ? px[j] : tx[j]; c.y[j] = pr ? py[j] : ty[j]; }
    out = "curva VDO caricata: confrontarla con uno strumento sicuro\n"; return true;
  }
  if (e("punto")) { if (!num(p2, w)) { out = "valore non valido\n"; return false; } v = leggiX(c, m, i); if (std::isnan(v)) { out = "filo interrotto o in corto\n"; return false; } }
  else if (!num(p2, v) || !num(p3, w) || v <= 0) { out = "uso: curva N X VALORE\n"; return false; }
  if (!aggiungi(c, v, w)) { out = "troppi punti (massimo 10)\n"; return false; }
  snprintf(b, sizeof b, "punto %.4g = %.4g %s, in tutto %d\n", v, w, UNITA[c.funz], c.n); out = b; return true;
}
