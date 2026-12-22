"""Die Urteile: jeder Fall in der festgelegten Reihenfolge, an den Rändern der Regler; die Formate."""

import math

import numpy as np
import pytest

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L
import pkb_rechnen as R
import pkb_texte as T
import rw_pomdp as M


def _a(**kw):
    basis = {"c": 10, "q": 0.85, "d": 50.0, "gleich": None, "k_opt": 2, "k_qmdp": 1, "v": -100.0, "v_qmdp": -150.0, "v_blind": -200.0,
             "v_mls": -900.0, "g_qmdp": 1.0, "g_mls": 16.0}
    return basis | kw


def test_reihenfolge_der_faelle():
    assert E.fall(_a(d=0.5, gleich=0, c=50)) == "kein_anteil"
    assert E.fall(_a(gleich=0, c=50)) == "gleichstand"
    assert E.fall(_a(c=46, k_qmdp=0)) == "nie"
    assert E.fall(_a(k_qmdp=2)) == "optimal"
    assert E.fall(_a(v_qmdp=-100.0 - 1e-8)) == "optimal"
    assert E.fall(_a()) == "frueh"


@pytest.mark.parametrize("q,c,soll", [(0.85, 10, "frueh"), (0.85, 1, "optimal"), (0.7, 1, "frueh"), (0.75, 1, "gleichstand"),
                                      (0.9, 1, "gleichstand"), (0.85, 45, "gleichstand"), (0.55, 45, "gleichstand"), (0.85, 46, "nie"),
                                      (0.95, 60, "nie"), (0.55, 60, "kein_anteil")])
def test_echte_reglerpunkte(q, c, soll):
    a = L.analyse(q, c)
    assert E.fall(a) == soll, a
    art, text = E.verdict_qmdp(a)
    assert art in ("info", "success", "warning") and text


@pytest.mark.parametrize("q", [C.Q_STUFEN[0], C.Q_STUFEN[-1]])
@pytest.mark.parametrize("c", [0, 44, 45, 46, 60])
def test_raender(q, c):
    art, text = E.verdict_qmdp(L.analyse(q, c))
    assert text and "nan" not in text


def test_keine_beobachtung_wert_kein_anteil():
    a = L.analyse(0.55, 60)
    assert a["d"] <= 1.0 and math.isnan(a["g_qmdp"])
    art, text = E.verdict_qmdp(a)
    assert art == "info" and "nicht angegeben" in text and "g =" not in text


def test_texte_der_faelle_und_zahlen():
    a = L.analyse(0.85, 10)
    art, text = E.verdict_qmdp(a)
    assert art == "warning" and "ein Signal zu früh" in text and "beim Vorsprung 1 statt 2" in text
    assert E.zahl(a["v_qmdp"]) in text and E.zahl(a["g_qmdp"]) in text and "g = 0,60" in text
    assert "zu je einem Drittel" not in text
    _, gleich = E.verdict_qmdp(L.analyse(0.85, 45))
    assert "jedes zu einem Drittel" in gleich and "g = 0,51" in gleich
    _, halb = E.verdict_qmdp(L.analyse(0.9, 1))
    assert "Beim Vorsprung 1" in halb and "zur Hälfte" in halb
    _, nie = E.verdict_qmdp(L.analyse(0.85, 50))
    assert "hört QMDP nie" in nie and "g = 1,00" in nie


def test_mehrere_signale_zu_frueh():
    punkte = [(q, c) for q in C.Q_STUFEN for c in range(C.C_MIN, C.C_QMDP_NIE)]
    zwei = [(q, c) for q, c in punkte if E.fall(L.analyse(q, c)) == "frueh" and L.analyse(q, c)["k_opt"] - L.analyse(q, c)["k_qmdp"] >= 2]
    assert zwei
    art, text = E.verdict_qmdp(L.analyse(*zwei[0]))
    assert "Signale zu früh" in text


def test_kleiner_verlust_wird_gesagt():
    punkte = [(q, c) for q in C.Q_STUFEN for c in range(C.C_MIN, C.C_QMDP_NIE)]
    klein = next((q, c) for q, c in punkte if E.fall(L.analyse(q, c)) == "frueh" and L.analyse(q, c)["g_qmdp"] <= C.SCHWELLE_GUT)
    assert "trotzdem klein" in E.verdict_qmdp(L.analyse(*klein))[1]
    assert "trotzdem klein" not in E.verdict_qmdp(L.analyse(0.85, 10))[1]


def test_einmal_satz_nur_bei_gleicher_politik():
    assert E.satz_einmal(False) == ""
    assert "Einmal-Regel" in E.satz_einmal(True) and "bei genauem Gleichstand hört sie nicht" in E.satz_einmal(True)


def test_einmal_regel_bei_gleichstand_hoert_nicht():
    """q = 0,95, c = 0: Nach einem Signal bringt ein weiteres genau 0 und kostet 0. Nur weil die Regel dann nicht hört, ist sie dort wie QMDP."""
    assert R.einmal_wie_qmdp(0.95, 0)
    P = M.tiger(0.95, 0)
    b = L.leiter(0.95, 1)[0][1]
    B = np.array([[1 - b, b]])
    andere = [1, 2]
    danach = sum(((B @ P.M[0, o]) @ P.R[:, andere]).max(1) for o in range(P.O))
    assert float(danach[0] - (B @ P.R[:, andere]).max()) == pytest.approx(0.0, abs=1e-9)
    assert float(M.pol_einmal(P)(B)[0, 0]) == 0.0


@pytest.mark.parametrize("q", [0.55, 0.6, 0.65, 0.7, 0.75])
def test_gangtext_nennt_den_schwachen_sensor(q):
    text = T.gang_befund(E.gang(), E.gang_falsch())
    assert "von q = 0,55 bis 0,75 schlechter als ohne Sensor (4,16)" in text
    if q < 0.65:
        assert E.zahl(E.gang()[("mitte", q)]["v_qmdp"]) in text


def test_gangtext_nennt_ablieferungen_und_falschanteile():
    text = T.gang_befund(E.gang(), E.gang_falsch())
    for teil in ("9,6 Ablieferungen", "44,7", "24,2 %", "12,4 %", "höchstens bei 0,093", "beginnt erst bei q = 0,65"):
        assert teil in text, teil


@pytest.mark.parametrize("x,stellen,soll", [(1234.5, 1, "1 234,5"), (-165.897, 2, "−165,90"), (-0.0, 2, "0,00"), (-0.001, 2, "0,00"),
                                            (19.3712, 2, "19,37"), (float("nan"), 2, "–"), (None, 2, "–")])
def test_zahlen(x, stellen, soll):
    assert E.zahl(x, stellen).replace("\u202f", " ") == soll.replace("\u202f", " ")


def test_prozent_und_signale():
    assert E.prozent(0.17) == "17,0 %"
    assert E.signale(1) == "ein Signal" and E.signale(2) == "zwei Signale" and E.signale(7) == "7 Signale"


@pytest.mark.parametrize("aufgabe", list(C.AUFGABEN))
@pytest.mark.parametrize("ausfuehrung", C.AUSFUEHRUNGEN)
def test_pbvi_urteil_fuer_jede_aufgabe(aufgabe, ausfuehrung):
    art, text = E.verdict_pbvi(E.pbvi_zeilen(), aufgabe, ausfuehrung)
    assert art in ("success", "warning") and "Punktmenge" in text
    assert ("Vorausschau" in text) == (ausfuehrung != "marke")
    assert ("besten Vektors" in text) == (ausfuehrung != "vorausschau")


def test_pbvi_urteil_an_handzeilen():
    def z(n, v, m):
        return {"aufgabe": "t85c1", "n": n, "g_vorausschau": v, "g_marke": m}

    zeilen = [z(3, 0.0, 1.0), z(3, 0.5, 1.0), z(4, 0.0, 0.0), z(5, 0.0, 0.0), z(7, 0.0, 0.0), z(10, 0.0, 0.0), z(20, 0.0, 0.0)]
    art, text = E.verdict_pbvi(zeilen, "t85c1", "vorausschau")
    assert art == "success" and "erst ab 4 Punkten" in text and "1 von 2 Punktmengen" in text
    schlecht = zeilen + [z(20, 0.2, 0.0)]
    art, text = E.verdict_pbvi(schlecht, "t85c1", "vorausschau")
    assert art == "warning" and "nicht jede" in text
    art, text = E.verdict_pbvi([z(n, 0.0, 0.0) for n in (3, 4, 5, 7, 10, 20)], "t85c1", "marke")
    assert art == "success" and "schon mit 3 Punkten" in text
