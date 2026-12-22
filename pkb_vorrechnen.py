"""Vorgerechnete Tabellen der Demo neu erzeugen (schreibt nach data/).

Aufruf:  python pkb_vorrechnen.py raster | pbvi | gang | alles
Rechner und Zeitbedarf: siehe README, Abschnitt "Tests und Neurechnen"."""

import os
import sys
import time

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import csv  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import pkb_constants as C  # noqa: E402
import pkb_leiter as L  # noqa: E402
import pkb_rechnen as R  # noqa: E402
import rw_pomdp as M  # noqa: E402

DATEN = Path(__file__).resolve().parent / "data"


def schreibe(name, kopf, zeilen):
    DATEN.mkdir(exist_ok=True)
    with open(DATEN / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        w.writerows(zeilen)


def g6(x):
    """Sechs Nachkommastellen; -0,0 wird zu 0."""
    return "nan" if np.isnan(x) else f"{round(float(x), 6) + 0.0:.6f}"


def raster_werte(c_max=None):
    """Alle Punkte des (q, c)-Rasters: je Punkt g, k*, k_QMDP, Gleichstand, Wert der Beobachtung, Verlust in Ertragspunkten."""
    q0, q1, dq = C.RASTER_Q
    c0, c1, dc = C.RASTER_C
    qs = [round(q0 + i * dq, 3) for i in range(int(round((q1 - q0) / dq)) + 1)]
    cs = np.round(np.arange(int(round((c1 - c0) / dc)) + 1) * dc + c0, 3)
    out = []
    for q in qs:
        k, v = L.optimum(q, cs)
        assert k.max() < L.K_MAX, "K_MAX zu klein"
        d = v - L.wert_blind(cs)
        offen_je = [L.qmdp_offen(q, c) for c in cs]
        k_q = np.array([o[1] for o in offen_je])
        gleich = np.array([o[2] is not None for o in offen_je])
        vq = np.zeros(len(cs))
        schluessel = [(len(o[0]), o[2]) for o in offen_je]
        for key in set(schluessel):
            idx = np.array([i for i, s in enumerate(schluessel) if s == key])
            vq[idx] = L.wert_offen(q, cs[idx], offen_je[idx[0]][0])
        for i, c in enumerate(cs):
            out.append((q, float(c), int(k[i]), int(k_q[i]), bool(gleich[i]), float(d[i]), float(v[i] - vq[i])))
    return out


def raster():
    t0 = time.time()
    punkte = raster_werte()
    grenze = L.MINDEST_D + 1e-9       # zwei Rasterpunkte liegen genau auf D = 1; ohne Spielraum entschiede die letzte Gleitkommastelle
    gut = [p for p in punkte if p[5] > grenze and not p[4]]
    gleichstand = sum(1 for p in punkte if p[5] > grenze and p[4])

    def zeile(name, teil):
        g = np.array([p[6] / p[5] for p in teil])
        frueher = np.array([p[2] - p[3] for p in teil])
        return [name, len(teil), int((frueher == 0).sum()), int((g <= C.SCHWELLE_GUT).sum()), int((g > 0.1).sum()), g6(np.median(g)), g6(g.mean()),
                g6(g.max()), g6(max(p[6] for p in teil)), int((frueher < 0).sum()), int((frueher > 0).sum()), int((frueher == 1).sum()),
                int((frueher == 2).sum()), int((frueher >= 3).sum())]

    kopf = ["teilraster", "punkte", "gleicher_vorsprung", "g_bis_001", "g_ueber_01", "g_median", "g_mittel", "g_max", "verlust_max",
            "spaeter", "frueher", "frueher_1", "frueher_2", "frueher_3"]
    zeilen = [zeile("alle", gut), zeile("c_unter_45", [p for p in gut if p[1] < C.C_QMDP_NIE]),
              zeile("c_ueber_45", [p for p in gut if p[1] > C.C_QMDP_NIE])]
    schreibe("raster.csv", kopf, zeilen)
    je_q = []
    for q in (0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99):
        teil = [p for p in gut if p[0] == q and p[1] < C.C_QMDP_NIE]
        g = np.array([p[6] / p[5] for p in teil])
        je_q.append([q, len(teil), sum(1 for p in teil if p[2] == p[3]), g6(g.max())])
    schreibe("raster_je_q.csv", ["q", "punkte", "gleicher_vorsprung", "g_max"], je_q)
    schreibe("raster_info.csv", ["punkte_im_raster", "mit_d_ueber_1", "davon_gleichstand"], [[len(punkte), len(gut) + gleichstand, gleichstand]])
    print(f"raster: {len(punkte)} Punkte, {time.time() - t0:.0f} s", flush=True)


def pbvi():
    t0 = time.time()
    zeilen, aufgaben = [], []
    for schluessel, a in C.AUFGABEN.items():
        P = R.aufgabe(schluessel)
        loesung, v, vb, vq, info = R.loese_aufgabe(P)
        aufgaben.append([schluessel, f"{v:.6f}", f"{vb:.6f}", f"{vq:.6f}", g6((v - vq) / (v - vb)), info["aufloesung"]])
        schreibe("aufgaben.csv", ["aufgabe", "v_stern", "v_blind", "v_qmdp", "g_qmdp", "aufloesung_qmdp"], aufgaben)
        cache = {}
        for n in C.PUNKTZAHLEN[a["art"]]:
            mengen = {}
            for menge, seeds in C.SEEDMENGEN.items():
                for seed in seeds:
                    pts = M.pbvi_punkte(P, n, seed=seed)
                    key = R.punkt_schluessel(pts)
                    eintrag = mengen.setdefault(key, {"pts": pts, "a": [], "b": []})
                    eintrag[menge].append(seed)
            for key, e in sorted(mengen.items(), key=lambda kv: (min(kv[1]["a"] or [999]), min(kv[1]["b"] or [999]))):
                if key not in cache:
                    pb, g, grob = R.pbvi_zelle(P, e["pts"], v, vb)
                    abw = R.abweichungen_qmdp(P, pb) if a["art"] == "tiger" else -1
                    cache[key] = (len(e["pts"]), len(pb.G), abw, g[0], g[1], grob, int(pb.ok))
                punkte, vek, abw, gv, gm, grob, ok = cache[key]
                zeilen.append([schluessel, n, key, punkte, " ".join(map(str, e["a"])), " ".join(map(str, e["b"])), vek, abw, g6(gv), g6(gm), grob, ok])
            print(f"pbvi {schluessel} n={n}: {len(mengen)} Punktmengen, {time.time() - t0:.0f} s", flush=True)
            schreibe("pbvi.csv", ["aufgabe", "n", "menge", "punkte", "seeds_a", "seeds_b", "vektoren", "abweichung_qmdp", "g_vorausschau", "g_marke",
                                  "aufloesung", "ok"], zeilen)
    print(f"pbvi fertig: {time.time() - t0:.0f} s", flush=True)


def gang():
    t0 = time.time()
    zeilen, falsch = [], []
    for variante in C.GANG_VARIANTEN:
        for q in C.GANG_Q:
            P = R.gang_modell(variante, q)
            try:
                loesung, v, vb, vq, info = R.loese_aufgabe(P)
            except M.Grenze as e:
                zeilen.append([variante, q, "nan", "nan", "nan", "nan", "nan", "nan", "nan", 0])
                print(f"gang {variante} q={q}: {e}", flush=True)
                continue
            vm = R.bewerte(P, M.pol_mls(P))
            d = v - vb
            zeilen.append([variante, q, f"{v:.6f}", f"{vb:.6f}", f"{vq:.6f}", f"{vm:.6f}",
                           g6(M.anteil_verfehlt(vq, v, vb)), g6(M.anteil_verfehlt(vm, v, vb)), info["aufloesung"], 1])
            ziel = C.GANG_VARIANTEN[variante]["ziel"]
            for name, pol in (("qmdp", M.pol_qmdp(P)), ("optimal", loesung.politik)):
                n_ges, n_falsch, res = R.falsche_ablieferungen(P, pol, ziel)
                falsch.append([variante, q, name, f"{n_ges:.6f}", f"{n_falsch:.6f}", g6(n_falsch / n_ges), res])
            schreibe("gang.csv", ["variante", "q", "v_stern", "v_blind", "v_qmdp", "v_mls", "g_qmdp", "g_mls", "aufloesung_qmdp", "ok"], zeilen)
            schreibe("gang_falsch.csv", ["variante", "q", "politik", "ablieferungen", "falsch", "anteil", "aufloesung"], falsch)
            print(f"gang {variante} q={q}: D={d:.3f} g_qmdp={zeilen[-1][6]} {time.time() - t0:.0f} s", flush=True)
    print(f"gang fertig: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    was = sys.argv[1] if len(sys.argv) > 1 else "alles"
    schritte = {"raster": [raster], "pbvi": [pbvi], "gang": [gang], "alles": [raster, pbvi, gang]}[was]
    for f in schritte:
        f()
