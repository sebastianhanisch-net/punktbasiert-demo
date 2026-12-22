"""Die vorgerechneten Tabellen: in sich stimmig, und Stichproben neu gerechnet (mit Toleranz, nie auf Gleichheit von Gleitkommazahlen)."""

import math

import pytest

import pkb_constants as C
import pkb_evaluation as E
import pkb_rechnen as R
import pkb_vorrechnen as V
import rw_pomdp as M

ZEILEN = E.pbvi_zeilen()
ZELLEN = [(a, n) for a, x in C.AUFGABEN.items() for n in C.PUNKTZAHLEN[x["art"]]]


@pytest.mark.parametrize("aufgabe,n", ZELLEN)
def test_jede_zelle_hat_jeden_seed_genau_einmal(aufgabe, n):
    teil = E.zellen(ZEILEN, aufgabe, n)
    assert teil
    for menge, seeds in C.SEEDMENGEN.items():
        alle = sorted(s for z in teil for s in z[f"seeds_{menge}"])
        assert alle == list(seeds)
    assert len({z["menge"] for z in teil}) == len(teil)
    for z in teil:
        assert z["ok"] and 1 <= z["punkte"] <= n
        assert -1e-3 <= z["g_vorausschau"] <= 4 and -1e-3 <= z["g_marke"] <= 4
        assert (z["abweichung_qmdp"] >= 0) == (C.AUFGABEN[aufgabe]["art"] == "tiger")


def test_alle_zellen_sind_in_der_tabelle():
    assert {(z["aufgabe"], z["n"]) for z in ZEILEN} == set(ZELLEN)


@pytest.mark.parametrize("aufgabe", list(C.AUFGABEN))
def test_aufgabenwerte(aufgabe):
    soll = E.aufgaben()[aufgabe]
    P = R.aufgabe(aufgabe)
    _, v, vb, vq, _ = R.loese_aufgabe(P)
    assert v == pytest.approx(soll["v_stern"], abs=2e-4)
    assert vb == pytest.approx(soll["v_blind"], abs=2e-4)
    assert vq == pytest.approx(soll["v_qmdp"], abs=2e-2)


@pytest.mark.parametrize("aufgabe,n", [(a, n) for a in C.AUFGABEN if a != "gang90" for n in (3, 10)])
def test_stichprobe_pbvi_tiger(aufgabe, n):
    zeile = E.zellen(ZEILEN, aufgabe, n)[0]
    P = R.aufgabe(aufgabe)
    info = E.aufgaben()[aufgabe]
    pts = M.pbvi_punkte(P, n, seed=(zeile["seeds_a"] or zeile["seeds_b"])[0])
    pb, g, _ = R.pbvi_zelle(P, pts, info["v_stern"], info["v_blind"])
    assert g[0] == pytest.approx(zeile["g_vorausschau"], abs=2e-3)
    assert g[1] == pytest.approx(zeile["g_marke"], abs=2e-3)
    assert abs(R.abweichungen_qmdp(P, pb) - zeile["abweichung_qmdp"]) <= 3


@pytest.mark.slow
@pytest.mark.parametrize("n", [5, 20])
def test_stichprobe_pbvi_gang(n):
    zeile = E.zellen(ZEILEN, "gang90", n)[0]
    P = R.aufgabe("gang90")
    info = E.aufgaben()["gang90"]
    pts = M.pbvi_punkte(P, n, seed=(zeile["seeds_a"] or zeile["seeds_b"])[0])
    _, g, _ = R.pbvi_zelle(P, pts, info["v_stern"], info["v_blind"])
    assert g[0] == pytest.approx(zeile["g_vorausschau"], abs=0.05)


def test_gang_tabelle_in_sich_stimmig():
    gang = E.gang()
    assert set(gang) == {(v, q) for v in C.GANG_VARIANTEN for q in C.GANG_Q}
    for (variante, q), z in gang.items():
        assert z["ok"], (variante, q)
        assert z["v_blind"] <= z["v_stern"] + 2e-4
        assert z["v_qmdp"] <= z["v_stern"] + 2e-3
        d = z["v_stern"] - z["v_blind"]
        if d > 1.0:
            assert z["g_qmdp"] == pytest.approx((z["v_stern"] - z["v_qmdp"]) / d, abs=1e-4)
        else:
            assert math.isnan(z["g_qmdp"])


def test_gang_falsch_in_sich_stimmig():
    falsch = E.gang_falsch()
    assert set(falsch) == {(v, q, p) for v in C.GANG_VARIANTEN for q in C.GANG_Q for p in ("qmdp", "optimal")}
    for z in falsch.values():
        assert 0 <= z["falsch"] <= z["ablieferungen"]
        assert z["anteil"] == pytest.approx(z["falsch"] / z["ablieferungen"], abs=1e-4)


def _pruefe_gang(variante, q, P, geloest):
    loesung, v, vb, vq, _ = geloest
    soll = E.gang()[(variante, q)]
    assert v == pytest.approx(soll["v_stern"], abs=2e-3)
    assert vb == pytest.approx(soll["v_blind"], abs=2e-3)
    assert vq == pytest.approx(soll["v_qmdp"], abs=0.1)
    ziel = C.GANG_VARIANTEN[variante]["ziel"]
    for name, pol in (("qmdp", M.pol_qmdp(P)), ("optimal", loesung.politik)):
        n, f, _ = R.falsche_ablieferungen(P, pol, ziel)
        assert f / n == pytest.approx(E.gang_falsch()[(variante, q, name)]["anteil"], abs=0.005)


@pytest.mark.parametrize("variante,q", [("wand", 0.85), ("wand", 0.9), ("mitte", 0.95)])
def test_stichprobe_gang(variante, q):
    P = R.gang_modell(variante, q)
    _pruefe_gang(variante, q, P, R.loese_aufgabe(P))


@pytest.mark.slow
def test_stichprobe_gang_schwacher_sensor(mitte_schwach):
    P, geloest = mitte_schwach
    _pruefe_gang("mitte", 0.7, P, geloest)


@pytest.mark.slow
def test_raster_neu_gerechnet():
    punkte = V.raster_werte()
    gut = [p for p in punkte if p[5] > 1.0 + 1e-9 and not p[4]]
    assert len(gut) == E.raster()["alle"]["punkte"]                     # die Grenze bei D = 1 hat Spielraum, also plattformfest
    assert sum(1 for p in punkte if abs(p[5] - 1.0) < 1e-9) == 2
    info = E.raster_info()
    assert info["punkte_im_raster"] == len(punkte)
    soll = E.raster()["alle"]
    assert abs(len(gut) - soll["punkte"]) <= 5
    gleich = sum(1 for p in gut if p[2] == p[3])
    assert abs(gleich - soll["gleicher_vorsprung"]) <= 5
    assert sum(1 for p in gut if p[2] < p[3]) == soll["spaeter"] == 0
    assert max(p[6] for p in gut) == pytest.approx(soll["verlust_max"], abs=1e-3)
