// Prove sul computer: g++ -std=c++17 -I../src -I<NMEA2000>/src prova.cpp <NMEA2000>/src/N2k{Msg,Messages,Stream,Timer}.cpp -o prova && ./prova
#include "messaggi.h"
extern "C" uint32_t millis() { return 0; }
extern "C" void delay(uint32_t) {}
static int err = 0, tot = 0;
static void dico(bool k, const char *n) { tot++; err += !k; printf("%s %s\n", k ? "OK " : "ERR", n); }
static bool vic(double a, double b, double t) { return fabs(a - b) <= t; }
int main() {
  Config k; Misure m; Allarmi a; std::string o;
  m.bat = 24 / 11. / 3.3 * 4096; m.vp = 3800;
  for (int i = 0; i < 6; i++) { m.s[i] = 3800; m.a[i] = m.bat; }
  auto ohm = [&](int i, float r) { m.s[i] = roundf(m.vp * r / (270 + r)); };
  auto c = [&](const char *r) { return comando(k, m, r, o); };
  unsigned char ist, sid, ds; double g, x, y, p, t, w, v, f, h, cp, fp; int8_t tr, ld, tq; tN2kEngineDiscreteStatus1 s1; tN2kEngineDiscreteStatus2 s2; tN2kMsg M; tN2kTransmissionGear tg; tN2kFluidType ft;
  auto motore = [&] { msgMotore(M, 1, k, m, a, 7200); return ParseN2kPGN127489(M, ist, p, t, w, v, f, h, cp, fp, ld, tq, s1, s2); };

  dico(motore() && N2kIsNA(p) && N2kIsNA(w) && vic(v, 24, .05) && h == 7200 && ist == 1, "appena programmata: dati motore 'non disponibili', solo batteria e ore");
  msgRapido(M, 0, k, m); dico(ParseN2kPGN127488(M, ist, g, x, tr) && N2kIsNA(g), "contagiri non tarato: 'non disponibile'");
  dico(c("sensore 1 olio D") && c("vdo 1") && c("sensore 2 acqua D") && c("vdo 2"), "configura olio e acqua con curva VDO");
  ohm(0, 82); ohm(1, 69); dico(motore() && vic(p, 4e5, 4e3) && vic(w, 353.15, .5), "82 ohm = 4 bar, 69 ohm = 80 C nel messaggio 127489");
  m.s[0] = m.vp; motore(); dico(N2kIsNA(p) && !N2kIsNA(w), "filo olio staccato: 'non disponibile', non 0 bar");
  m.s[0] = 0; motore(); dico(N2kIsNA(p), "filo olio a massa: 'non disponibile'");
  ohm(1, 600); motore(); dico(vic(w, 313.15, .1), "motore freddo: resta al minimo della curva, 40 C");
  // taratura per confronto con lo strumento
  dico(c("sensore 3 gasolio S"), "gasolio con strumento di bordo collegato");
  m.s[2] = .1 * m.bat; bool q = c("punto 3 0"); m.s[2] = .5 * m.bat; q &= c("punto 3 100"); m.s[2] = .3 * m.bat; dico(q && vic(valore(k, m, GASOLIO), 50, .1), "due punti di taratura, a meta' = 50 %");
  { Misure n = m; n.bat *= 1.15; n.s[2] *= 1.15; dico(vic(valore(k, n, GASOLIO), 50, .1), "la lettura non cambia con la tensione di batteria"); }
  msgGasolio(M, 0, k, m); dico(ParseN2kPGN127505(M, ist, ft, x, y) && ft == N2kft_Fuel && vic(x, 50, .1), "messaggio 127505");
  dico(c("punto 3 90") && c("punto 3 40") && k.c[2].n == 3 && vic(valore(k, m, GASOLIO), 40, .1), "ripetere un punto lo sostituisce");
  dico(!c("sensore 4 olio D") && !c("sensore 9 olio D") && !c("sensore 4 pippo D") && !c("punto 4 3") && !c("punto 3 abc") && !c("vdo 3") && !c("") && !c("boh"), "comandi sbagliati rifiutati");
  for (int i = 0; i < 12; i++) { char r[40]; snprintf(r, 40, "curva 3 %d %d", 12 - i, i); c(r); }
  { bool ord = k.c[2].n == MAXP; for (int i = 1; i < k.c[2].n; i++) ord &= k.c[2].x[i] > k.c[2].x[i - 1]; dico(ord, "curva sempre ordinata, massimo 10 punti"); }
  dico(c("sensore 1 olio S") && k.c[0].n == 0, "cambiando modo la vecchia curva si cancella");
  dico(!c("giri 1500"), "taratura giri rifiutata senza segnale");
  m.hz = 300; dico(c("giri 1500") && vic(k.impulsi, 12, .001), "300 Hz a 1500 giri = 12 impulsi per giro");
  m.hz = 520; msgRapido(M, 0, k, m); dico(ParseN2kPGN127488(M, ist, g, x, tr) && vic(g, 2600, .3), "520 Hz = 2600 giri nel messaggio 127488");
  // allarmi
  for (int i = 1; i < 10; i++) a.aggiorna(m, i * 100);   // come la scheda vera: letture a riposo ogni 100 ms
  m.a[0] = m.a[3] = 0; a.aggiorna(m, 1000); a.aggiorna(m, 1500); dico(!a.attivo[0], "allarme di mezzo secondo ignorato");
  a.aggiorna(m, 2600); motore(); dico(s1.Bits.LowOilPressure && !s1.Bits.OverTemperature && !s1.Bits.ChargeIndicator, "contatto olio: 'bassa pressione olio' nel 127489");
  msgInvertitore(M, 0, k, m, a); dico(ParseN2kPGN127493(M, ist, tg, x, y, ds) && ds == 4, "contatto invertitore: 'bassa pressione' nel 127493");
  m.a[0] = m.bat; a.aggiorna(m, 3000); a.aggiorna(m, 4100); motore(); dico(!s1.Bits.LowOilPressure, "rientro dell'allarme");
  for (int i : {1, 2, 4, 5}) m.a[i] = 0; a.aggiorna(m, 5000); a.aggiorna(m, 6100); motore();
  dico(s1.Bits.OverTemperature && s1.Bits.ChargeIndicator && s1.Bits.LowCoolantLevel && s1.Bits.WaterInFuel, "temperatura, ricarica, liquido, acqua nel gasolio");
  msgBatteria(M, 0, m); dico(ParseN2kPGN127508(M, ist, x, y, t, sid) && vic(x, 24, .05), "messaggio 127508");
  c("stato"); printf("\n%s\n%d prove: %s\n", o.c_str(), tot, err ? "ERRORI" : "TUTTO OK"); return err;
}
