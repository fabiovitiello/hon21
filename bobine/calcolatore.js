/* Dimensionamento di un trasformatore monofase a lamierini E-I.
   progetta(dati) sceglie nucleo, spire e fili, poi ricalcola il circuito con i valori scelti.
   Lamierini "senza sfrido": colonna a, finestra a/2 x 3a/2, ingombro 3a x 5a/2. Misure in mm. */
"use strict";
const LAMIERINI = [[30, 10], [42, 14], [48, 16], [54, 18], [60, 20], [66, 22], [75, 25], [84, 28], [96, 32], [105, 35],
  [120, 40], [135, 45], [150, 50], [174, 58], [192, 64], [210, 70], [240, 80]];       // nome EI, colonna
const FILI = [.05, .056, .063, .071, .08, .09, .1, .112, .125, .14, .15, .16, .18, .2, .212, .224, .25, .265, .28, .3, .315, .335,
  .355, .375, .4, .425, .45, .475, .5, .53, .56, .6, .63, .67, .71, .75, .8, .85, .9, .95, 1, 1.06, 1.12, 1.18, 1.25, 1.32, 1.4,
  1.5, 1.6, 1.7, 1.8, 1.9, 2, 2.12, 2.24, 2.36, 2.5];                                 // diametri nudi in commercio
const FUSIBILI = [.05, .063, .08, .1, .125, .16, .2, .25, .315, .4, .5, .63, .8, 1, 1.25, 1.6, 2, 2.5, 3.15, 4, 5, 6.3, 8, 10, 12.5, 16, 20, 25, 32];
// stessa curva del lamierino e stesse perdite di trasformatore.py
const CB = [0, .25, .5, .8, 1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2], CH = [0, 55, 85, 125, 165, 260, 380, 680, 1500, 3500, 7000, 13000, 45000];
const MU = 4e-7 * Math.PI, RIEMPIMENTO = .96, TRAFERRO = .03e-3, LAMIERINO = .5, CARTA = .05;
function forzaH(b) {
  for (let i = 1; i < CB.length; i++) if (b <= CB[i]) return CH[i - 1] + (CH[i] - CH[i - 1]) * (b - CB[i - 1]) / (CB[i] - CB[i - 1]);
  return 45000 + (b - 2) / MU;
}
const perditeFerro = (b, f) => .0404 * f * b * b + Math.PI ** 2 * (b * f * LAMIERINO * 1e-3) ** 2 / (6 * 4e-7 * 7700);   // W/kg
const rho = t => 1.724e-8 * (1 + .00393 * (t - 20));
const smaltato = d => d + .094 * Math.sqrt(d);                 // smalto di grado 2, circa

function filoPer(sezione) {                                    // un filo solo fino a 2,5 mm, poi più fili in mano
  for (let m = 1; m < 40; m++) {
    const d = FILI.find(x => m * Math.PI * x * x / 4 >= sezione * .985);
    if (d && (m === 1 || d <= 2)) return {d, mano: m, sezione: m * Math.PI * d * d / 4, esterno: smaltato(d)};
  }
  return null;
}

function tenta(q, ei, a, pacco) {                              // tutto il progetto su un nucleo dato
  const roc = a < 20 ? 1 : 1.5, finestra = a / 2, alta = 1.5 * a, utile = alta - 2 * roc, isolo = q.isolamento;
  const area = a * pacco * RIEMPIMENTO * 1e-6, w = 2 * Math.PI * q.f;
  const pesoFe = (3 * a * 2.5 * a - 2 * finestra * alta) * pacco * RIEMPIMENTO * 1e-9 * 7700;
  const percorso = (2 * (alta + finestra) + Math.PI * a / 4) * 1e-3;
  let e = .93 * q.V1, t = q.ambiente + 40, r1 = 0, r2 = 0, i1 = q.V2 * q.I2 / q.V1 * 1.15, A1, A2, n1, n2;
  const giro = () => {                                         // fili, strati, lunghezze, resistenze
    const fa = filoPer(i1 / q.J), fb = filoPer(q.I2 / q.J); if (!fa || !fb) return false;
    let dentro = roc;
    [A1, A2] = [[n1, fa], [n2, fb]].map(([N, x], k) => {
      const perStrato = Math.floor(utile / (x.esterno * x.mano)); if (perStrato < 1) return null;
      const strati = Math.ceil(N / perStrato - 1e-9), spesso = strati * x.esterno + (strati - 1) * CARTA;
      const media = 2 * (a + pacco) + 2 * Math.PI * (dentro + spesso / 2), lungo = N * media * 1e-3;
      const o = {N, ...x, perStrato, strati, spesso, dentro, media, lungo, peso: lungo * x.sezione * 1e-6 * 8960, r20: rho(20) * lungo / (x.sezione * 1e-6)};
      dentro += spesso + (k ? 0 : isolo); return o;
    });
    if (!A1 || !A2) return false;
    r1 = A1.r20 * rho(t) / rho(20); r2 = A2.r20 * rho(t) / rho(20); return true;
  };
  const RL = q.V2 / q.I2;
  let ris;
  const circuito = () => {                                     // carico resistivo; E1 come riferimento di fase
    const rap = n1 / n2, h = (A1.spesso / 3 + isolo + A2.spesso / 3) * 1e-3;
    const ls = .9 * MU * n1 * n1 * (A1.media + A2.media) / 2 * 1e-3 * h / (utile * 1e-3), x = w * ls;
    for (let k = 0; k < 40; k++) {
      const b = Math.SQRT2 * e / (w * n1 * area), pfe = perditeFerro(b, q.f) * pesoFe;
      let s = 0; const mmf = y => forzaH(y) * percorso + y * TRAFERRO / MU, m0 = mmf(b) / n1;
      for (let j = 0; j < 60; j++) s += mmf(b * Math.sin(Math.PI * (j + .5) / 120)) ** 2;
      const im = Math.sqrt(s / 60) / n1, i2 = e / rap / (r2 + RL), re = i2 / rap + pfe / e, v = Math.hypot(e + re * r1 + im * x, re * x - im * r1);
      e *= q.V1 / v; i1 = Math.hypot(re, im);
      const p1 = e * re + i1 * i1 * r1, cu1 = i1 * i1 * r1, cu2 = i2 * i2 * r2, p2 = i2 * i2 * RL;
      ris = {b, pfe, im, vuoto: Math.hypot(im, pfe / e), picco: m0, i1, i2, v2: i2 * RL, p1, p2, cu1, cu2, rendimento: p2 / p1, cosfi: p1 / (q.V1 * i1), ls};
    }
    ris.v0 = q.V1 / rap;
    const build = (A2.dentro + A2.spesso), B2 = build / 10, W = .3 * a, H = .25 * a, P = pacco / 10;   // cm
    ris.superficie = 2 * (W * H + W * P + H * P) + 2 * (2 * B2 * alta / 10 + (a / 10 + 2 * B2) * B2 * 2);
    ris.scalda = 450 * ((ris.pfe + ris.cu1 + ris.cu2) / ris.superficie) ** .826;
  };
  for (let k = 0; k < 14; k++) {
    const minimo = Math.ceil(Math.SQRT2 * e / (w * q.B * area) - 1e-6), serve = rapporto => minimo / rapporto;
    const rapporto = e / (q.V2 + q.I2 * r2), base = Math.max(1, Math.ceil(serve(rapporto) - 1e-6));
    let scelto = null;
    for (let m = base; m <= base + 8; m++) {                  // spire intere che danno la tensione giusta
      const N = Math.max(minimo, Math.round(m * rapporto)), err = Math.abs(N / m / rapporto - 1);
      if (!scelto || err < scelto.err - 1e-9) scelto = {N, m, err};
      if (scelto.err < .004) break;
    }
    if (!scelto || !(e > .3 * q.V1)) return null;             // nucleo troppo piccolo per questa potenza
    n1 = scelto.N; n2 = scelto.m;
    if (!giro()) return null;
    circuito(); t = (t + Math.min(200, q.ambiente + ris.scalda)) / 2;
  }
  const occupa = (A2.dentro + A2.spesso + .2) / finestra;
  return {...ris, q, ei, a, pacco, roc, finestra, alta, utile, isolo, primario: A1, secondario: A2, r1, r2, t, occupa,
    sezioneFe: a * pacco / 100, netta: area * 1e4, pesoFe, pesoCu: A1.peso + A2.peso, lamierini: Math.round(pacco * RIEMPIMENTO / LAMIERINO),
    perVolt: n1 / e, largo: 3 * a, alto: 2.5 * a, fondo: pacco + 2 * (A2.dentro + A2.spesso + .2), VA: q.V2 * q.I2,
    fusibile: FUSIBILI.find(x => x >= 1.5 * ris.i1) || null, caduta: ris.v0 / ris.v2 - 1, b253: ris.b * 253 / q.V1};
}

function progetta(d) {
  const q = {V1: 220, f: 50, V2: 24, I2: 4, B: 1.2, J: 3, isolamento: .5, scaldaMax: 60, ambiente: 30, ei: null, pacco: null, ...d};
  for (const [k, n, lo, hi] of [["V1", "Tensione di rete", 5, 1000], ["f", "Frequenza", 16, 400], ["V2", "Tensione in uscita", 1, 1000], ["I2", "Corrente in uscita", .005, 300],
    ["B", "Induzione", .3, 1.7], ["J", "Densità di corrente", .5, 8], ["isolamento", "Isolamento tra gli avvolgimenti", .1, 5], ["scaldaMax", "Riscaldamento massimo", 10, 120], ["ambiente", "Temperatura dell'aria", -20, 60]])
    if (!(q[k] >= lo && q[k] <= hi)) throw Error(n + ": indicare un valore tra " + String(lo).replace(".", ",") + " e " + String(hi).replace(".", ",") + ".");
  if (q.pacco != null && !(q.pacco >= 5 && q.pacco <= 300)) throw Error("Pacco: indicare un valore tra 5 e 300 mm.");
  const scelta = q.ei ? LAMIERINI.filter(x => x[0] === q.ei) : LAMIERINI;
  if (!scelta.length) throw Error("Lamierino non previsto.");
  let meglio = null;
  const va = x => x && x.occupa <= .9 && x.scalda <= q.scaldaMax && x.caduta <= .35;
  for (const [ei, a] of scelta)
    for (const pacco of q.pacco != null ? [q.pacco] : (q.ei ? [.8, .9, 1, 1.1, 1.2, 1.35, 1.5, 1.7] : [1, 1.1, 1.2, 1.35, 1.5]).map(k => Math.round(k * a))) {
      const x = tenta(q, ei, a, pacco);
      if (va(x)) return {...x, note: note(x)};
      if (x && (!meglio || Math.max(x.occupa / .9, x.scalda / q.scaldaMax) < Math.max(meglio.occupa / .9, meglio.scalda / q.scaldaMax))) meglio = x;
    }
  if (!q.ei && q.pacco == null) throw Error("Troppa potenza per i lamierini previsti (fino a EI 240): ridurre la corrente o la tensione in uscita.");
  if (!meglio) throw Error("Con questo nucleo il filo non entra nella finestra: serve un lamierino più grande.");
  return {...meglio, note: note(meglio)};
}

function note(x) {                                             // [gravità, testo]
  const n = [], v = (y, c = 2) => y.toFixed(c).replace(".", ",");
  if (x.occupa > 1) n.push(["male", `Gli avvolgimenti non entrano: servono ${v(x.occupa * x.finestra, 1)} mm e la finestra ne ha ${v(x.finestra, 1)}. Scegliere un lamierino più grande o un pacco più spesso.`]);
  else if (x.occupa > .9) n.push(["attento", "La finestra è quasi piena: avvolgendo a mano il filo si gonfia e potrebbe non entrare."]);
  if (x.scalda > x.q.scaldaMax) n.push([x.scalda > 1.5 * x.q.scaldaMax ? "male" : "attento", `Scalda troppo: circa ${Math.round(Math.min(x.scalda, 999))} °C sopra l'aria. Serve un nucleo più grande o meno densità di corrente.`]);
  if (x.q.f < 61 && x.q.V1 >= 200 && x.q.V1 <= 240 && x.b253 > 1.5) n.push(["attento", `Se la rete sale a 253 V (il massimo ammesso oggi) il ferro arriva a ${v(x.b253)} T e satura. Progettare per 230 V o abbassare l'induzione.`]);
  else if (x.b > 1.45) n.push(["attento", "Induzione alta: corrente a vuoto, ronzio e calore crescono in fretta."]);
  if (Math.abs(x.v2 / x.q.V2 - 1) > .03) n.push(["attento", `Con spire intere si ottengono ${v(x.v2)} V invece di ${v(x.q.V2)}.`]);
  if (x.caduta > .2) n.push(["attento", `A vuoto la tensione sale a ${v(x.v0, 1)} V (+${Math.round(100 * x.caduta)} %): normale nei trasformatori piccoli, ma va tenuto presente.`]);
  return n;
}
if (typeof module !== "undefined") module.exports = {progetta, LAMIERINI};
