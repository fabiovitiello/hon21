// Convertitore motore -> NMEA 2000, scheda motore rev. 1, ESP32-DevKitC V4. Solo lettura: non comanda nulla sul motore.
#include <Arduino.h>
#include <Preferences.h>
#include <SPI.h>
#include <esp_task_wdt.h>
#include <NMEA2000_esp32.h>
#include "messaggi.h"

constexpr int CS1 = 5, CS2 = 17, PIN_GIRI = 34, PIN_LATO = 32, PIN_LED = 25;
tNMEA2000_esp32 N2k(GPIO_NUM_22, GPIO_NUM_21);
Preferences nvs;
Config cfg; Misure mis; Allarmi all;
double ore; uint8_t ist;

portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
volatile uint32_t nImp = 0, tImp = 0;
void IRAM_ATTR impulso() {
  uint32_t t = micros();
  portENTER_CRITICAL_ISR(&mux);
  if (t - tImp > 80) { nImp++; tImp = t; }        // sopra 12 kHz e' disturbo
  portEXIT_CRITICAL_ISR(&mux);
}
void leggiHz() {
  static uint32_t n0 = 0, t0 = 0; uint32_t n, t;
  portENTER_CRITICAL(&mux); n = nImp; t = tImp; portEXIT_CRITICAL(&mux);
  if (n != n0) {
    float f = (n - n0) * 1e6f / (t - t0);
    if (t - t0 < 2000000) mis.hz = mis.hz > 0 ? mis.hz + 0.4f * (f - mis.hz) : f;
    n0 = n; t0 = t;
  } else if (micros() - t0 > 500000) mis.hz = 0;
}
uint16_t adc(int cs, int ch) {
  digitalWrite(cs, LOW);
  SPI.transfer(0x06 | (ch >> 2)); uint8_t h = SPI.transfer((ch & 3) << 6), l = SPI.transfer(0);
  digitalWrite(cs, HIGH);
  return (h & 0x0F) << 8 | l;
}
void leggiAdc() {
  float s[8] = {}, a[6] = {}; constexpr int N = 8;
  SPI.beginTransaction(SPISettings(800000, MSBFIRST, SPI_MODE0));
  for (int j = 0; j < N; j++) { for (int i = 0; i < 8; i++) s[i] += adc(CS1, i); for (int i = 0; i < 6; i++) a[i] += adc(CS2, i); }
  SPI.endTransaction();
  static bool primo = true; float q = primo ? 1 : 0.2f; primo = false;
  auto f = [&](float &v, float n) { v += q * (n / N - v); };
  for (int i = 0; i < 6; i++) { f(mis.s[i], s[i]); f(mis.a[i], a[i]); }
  f(mis.bat, s[6]); f(mis.vp, s[7]);
}
void seriale() {
  static char r[80]; static size_t n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') { if (n < sizeof r - 1) r[n++] = c; continue; }
    if (!n) continue;
    r[n] = 0; n = 0; std::string out;
    if (comando(cfg, mis, r, out)) nvs.putBytes("cfg", &cfg, sizeof cfg);
    Serial.print(out.c_str());
    if (!strcmp(r, "stato")) {
      static const char *const A[] = {"olio", "temperatura", "ricarica", "invertitore", "liquido", "acqua nel gasolio"};
      for (int i = 0; i < 6; i++) Serial.printf("A%d %-17s %s\n", i + 1, A[i], all.attivo[i] ? "ALLARME" : "a riposo");
      Serial.printf("motore %s, ore %.1f, indirizzo NMEA 2000 %d\n", ist ? "DX" : "SX", ore / 3600, N2k.GetN2kSource());
    }
  }
}
void setup() {
  Serial.begin(115200);
  for (int p : {CS1, CS2}) { pinMode(p, OUTPUT); digitalWrite(p, HIGH); }
  pinMode(PIN_LED, OUTPUT); pinMode(PIN_LATO, INPUT_PULLUP); pinMode(PIN_GIRI, INPUT);
  SPI.begin(18, 19, 23, -1);
  nvs.begin("motore");
  Config t; if (nvs.getBytes("cfg", &t, sizeof t) == sizeof t && t.versione == cfg.versione) cfg = t;
  ore = nvs.getDouble("ore", 0);
  delay(5); ist = digitalRead(PIN_LATO) ? 1 : 0;     // ponticello chiuso = SX (o motore unico)
  attachInterrupt(PIN_GIRI, impulso, RISING);
  uint32_t id = 0; uint64_t mac = ESP.getEfuseMac(); for (int i = 0; i < 6; i++) id = id * 31 + (uint8_t)(mac >> (8 * i));
  static const unsigned long tx[] PROGMEM = {127488L, 127489L, 127493L, 127505L, 127508L, 0};
  N2k.SetProductInformation("00000001", 100, ist ? "Motore DX" : "Motore SX", "1.0", "rev. 1", 2);
  N2k.SetDeviceInformation(id & 0x1FFFFF, 160, 50, 2046);   // gateway motore, propulsione, codice hobbistico
  N2k.SetMode(tNMEA2000::N2km_NodeOnly, nvs.getUChar("ind", 40 + ist));
  N2k.EnableForward(false); N2k.ExtendTransmitMessages(tx); N2k.Open();
  esp_task_wdt_init(5, true); esp_task_wdt_add(NULL);
  leggiAdc();
}
bool ogni(uint32_t &t, uint32_t ms) { uint32_t o = millis(); if (o - t < ms) return false; t = o; return true; }
void manda(const tN2kMsg &M) { digitalWrite(PIN_LED, N2k.SendMsg(M) ? HIGH : LOW); }
void loop() {
  static uint32_t tA, tM, tI, tG, tB, tO; static double salvate = ore; tN2kMsg M;
  esp_task_wdt_reset(); N2k.ParseMessages(); seriale();
  if (ogni(tA, 100)) {
    leggiAdc(); leggiHz(); all.aggiorna(mis, millis());
    if (giri(cfg, mis) > 300) ore += 0.1;
    msgRapido(M, ist, cfg, mis); manda(M);
  }
  if (ogni(tM, 500)) { msgMotore(M, ist, cfg, mis, all, ore); manda(M); }
  if (ogni(tI, 1000)) { msgInvertitore(M, ist, cfg, mis, all); manda(M); }
  if (ogni(tG, 2500) && !std::isnan(valore(cfg, mis, GASOLIO))) { msgGasolio(M, ist, cfg, mis); manda(M); }
  if (ogni(tB, 1500)) { msgBatteria(M, ist, mis); manda(M); }
  if (ogni(tO, 360000) && ore != salvate) { nvs.putDouble("ore", ore); salvate = ore; }
  if (N2k.ReadResetAddressChanged()) nvs.putUChar("ind", N2k.GetN2kSource());
  delay(1);
}
