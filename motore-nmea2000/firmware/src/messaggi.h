// Dati motore -> messaggi NMEA 2000. Un dato mancante si trasmette come "non disponibile", mai come zero.
#pragma once
#include <N2kMessages.h>
#include "logica.h"

inline double n2(float v, double k = 1, double o = 0) { return std::isnan(v) ? N2kDoubleNA : v * k + o; }
inline void msgRapido(tN2kMsg &M, uint8_t ist, const Config &k, const Misure &m) {              // 127488
  SetN2kEngineParamRapid(M, ist, n2(giri(k, m)), N2kDoubleNA, N2kInt8NA);
}
inline void msgMotore(tN2kMsg &M, uint8_t ist, const Config &k, const Misure &m, const Allarmi &a, double oreSec) {  // 127489
  tN2kEngineDiscreteStatus1 s1 = 0; tN2kEngineDiscreteStatus2 s2 = 0;
  s1.Bits.LowOilPressure = a.attivo[0]; s1.Bits.OverTemperature = a.attivo[1]; s1.Bits.ChargeIndicator = a.attivo[2];
  s1.Bits.LowCoolantLevel = a.attivo[4]; s1.Bits.WaterInFuel = a.attivo[5];
  SetN2kPGN127489(M, ist, n2(valore(k, m, OLIO), 1e5), n2(valore(k, m, OLIO_TEMP), 1, 273.15), n2(valore(k, m, ACQUA), 1, 273.15),
                  vBatt(m), N2kDoubleNA, oreSec, N2kDoubleNA, N2kDoubleNA, N2kInt8NA, N2kInt8NA, s1, s2);
}
inline void msgInvertitore(tN2kMsg &M, uint8_t ist, const Config &k, const Misure &m, const Allarmi &a) {  // 127493
  SetN2kPGN127493(M, ist, N2kTG_Unknown, n2(valore(k, m, INV_PRESS), 1e5), n2(valore(k, m, INV_TEMP), 1, 273.15), a.attivo[3] ? 0x04 : 0);
}
inline void msgGasolio(tN2kMsg &M, uint8_t ist, const Config &k, const Misure &m) {              // 127505
  SetN2kFluidLevel(M, ist, N2kft_Fuel, n2(valore(k, m, GASOLIO)), N2kDoubleNA);
}
inline void msgBatteria(tN2kMsg &M, uint8_t ist, const Misure &m) { SetN2kDCBatStatus(M, ist, vBatt(m)); }  // 127508
