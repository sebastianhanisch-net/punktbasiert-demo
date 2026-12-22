"""Die Zahlen der README gegen die vorgerechneten Tabellen und gegen die geschlossene Formel."""

import inspect
from pathlib import Path

import pytest

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L
import rw_pomdp as M

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
FLACH = " ".join(README.replace("\u202f", " ").replace("\u00a0", " ").split())


def _in_readme(teil):
    assert " ".join(teil.replace("\u202f", " ").replace("\u00a0", " ").split()) in FLACH, teil


def _z(x, n=2):
    return E.zahl(x, n)


def test_zwei_beispiele():
    a1, a10 = L.analyse(0.85, 1), L.analyse(0.85, 10)
    _in_readme(f"| Belief-optimal | {_z(a1['v'])} | {_z(a10['v'])} |")
    _in_readme(f"| QMDP | {_z(a1['v_qmdp'])} (g = 0) | {_z(a10['v_qmdp'])} (g = {_z(a10['g_qmdp'])}) |")
    assert abs(a1["g_qmdp"]) < 1e-9
    _in_readme(f"| Ohne Beobachtung | {_z(a1['v_blind'])} | {_z(a10['v_blind'])} |")
    _in_readme(f"| Most-likely-State | {_z(a1["v_mls"])} (g = {_z(a1['g_mls'])}) | {_z(a10['v_mls'])} (g = {_z(a10['g_mls'])}) |")
    _in_readme(f"(Optimum / QMDP) | {a1['k_opt']} / {a1['k_qmdp']} | {a10['k_opt']} / {a10['k_qmdp']} |")


def test_raster():
    info, r = E.raster_info(), E.raster()
    _in_readme(f"{E.ganz(info['punkte_im_raster'])} Punkte, davon {E.ganz(info['mit_d_ueber_1'])} mit V\\* − V_blind > 1; "
               f"{E.ganz(info['davon_gleichstand'])} davon sind genaue Gleichstände")
    for name, titel in (("alle", "alle"), ("c_unter_45", "c < 45"), ("c_ueber_45", "c > 45")):
        z = r[name]
        _in_readme(f"| {titel} | {E.ganz(z['punkte'])} | {E.prozent(z['gleicher_vorsprung'] / z['punkte'])} | "
                   f"{E.prozent(z['g_ueber_01'] / z['punkte'])} | {_z(z['g_median'], 3)} | {_z(z['g_mittel'], 3)} | {_z(z['verlust_max'], 1)} |")
    a = r["alle"]
    assert a["spaeter"] == 0
    _in_readme(f"in {E.ganz(a['frueher'])} früher: in {E.ganz(a['frueher_1'])} Punkten ein Signal, in {E.ganz(a['frueher_2'])} zwei und in "
               f"{E.ganz(a['frueher_3'])} drei Signale zu früh")


def test_raster_je_q():
    zeilen = E.raster_je_q()
    _in_readme("| q | " + " | ".join(_z(q, 2).rstrip("0") for q in zeilen) + " |")
    _in_readme("| QMDP optimal | " + " | ".join(E.prozent(z["gleicher_vorsprung"] / z["punkte"]) for z in zeilen.values()) + " |")
    _in_readme("| größtes g | " + " | ".join(_z(z["g_max"]) for z in zeilen.values()) + " |")


def test_gleichstand_bei_45():
    for q in (0.7, 0.85, 0.95):
        assert _z(L.analyse(q, 45)["g_qmdp"], 3) == "0,506"
    _in_readme("g = 0,506 für q = 0,7, 0,85 und 0,95")


@pytest.mark.parametrize("menge", ["a", "b"])
@pytest.mark.parametrize("aufgabe", [a for a in C.AUFGABEN if C.AUFGABEN[a]["art"] == "tiger"])
def test_pbvi_tabelle_tiger(aufgabe, menge):
    zeilen = E.pbvi_zeilen()
    zellen = []
    for n in C.PUNKTZAHLEN["tiger"]:
        gv, mv, sv, _ = E.zaehle(zeilen, aufgabe, n, "vorausschau", menge)
        gm, mm, sm, _ = E.zaehle(zeilen, aufgabe, n, "marke", menge)
        assert mv == mm
        zellen.append(f"{gv} / {gm} von {mv} ({sv} / {sm})")
    zeile = f"| {C.AUFGABEN_NAMEN[aufgabe]} | " + " | ".join(zellen) + " |"
    abschnitt = README.split("Zufalls-Seeds 1 bis 30:")[1].split("Zufalls-Seeds 101 bis 130:")
    text = abschnitt[0] if menge == "a" else abschnitt[1].split("**Vorsicht")[0]
    assert zeile in text, zeile


def test_tiger_hat_hoechstens_sieben_punktmengen():
    zeilen = E.pbvi_zeilen()
    anzahlen = [E.zaehle(zeilen, a, n, "vorausschau", m)[1]
                for a, x in C.AUFGABEN.items() if x["art"] == "tiger" for n in C.PUNKTZAHLEN["tiger"] for m in C.SEEDMENGEN]
    _in_readme(f"nur {min(anzahlen)} bis {max(anzahlen)} verschiedene Punktmengen je Zelle")


def test_pbvi_mit_drei_punkten():
    zeilen = E.pbvi_zeilen()
    a = E.zellen(zeilen, "t70c1", 3)
    assert all(z["vektoren"] == 1 and z["abweichung_qmdp"] == 0 for z in a)
    b = E.zellen(zeilen, "t85c1", 3)
    wie = [z for z in b if z["vektoren"] == 1 and z["abweichung_qmdp"] == 0]
    _in_readme(f"(q = 0,7: alle {len(a)} Punktmengen; q = 0,85: {len(wie)} von {len(b)})")
    c = E.zellen(zeilen, "t85c10", 3)
    assert {z["vektoren"] for z in c} == {5}
    abw = sorted({z["abweichung_qmdp"] for z in c})
    _in_readme(f"weichen an {abw[0]} oder {abw[1]} von 2 001 Beliefs von QMDP ab")
    gut = [z for z in c if z["g_vorausschau"] <= C.SCHWELLE_GUT]
    schlecht = max(z["g_vorausschau"] for z in c)
    _in_readme(f"(g = 0,00 bei {len(gut)} Menge, {_z(schlecht)} bei den anderen {len(c) - len(gut)}; QMDP: {_z(E.aufgaben()['t85c10']['g_qmdp'])})")


def test_pbvi_gang():
    zeilen = E.pbvi_zeilen()
    info = E.aufgaben()["gang90"]
    _in_readme(f"Optimum {_z(info['v_stern'])}, ohne Sensor {_z(info['v_blind'])}, QMDP {_z(info['v_qmdp'])} (g = {_z(info['g_qmdp'], 3)})")
    for n in C.PUNKTZAHLEN["gang"]:
        teile = E.zellen(zeilen, "gang90", n)
        werte = {m: E.zaehle(zeilen, "gang90", n, "vorausschau", m) for m in "ab"}
        for m in "ab":
            assert E.zaehle(zeilen, "gang90", n, "marke", m) == werte[m]      # gleiche Zahl guter Mengen in beiden Ausführungen
        ueber = []
        for m in "ab":
            u = [sum(len(z[f"seeds_{m}"]) for z in teile if z[k] > 1) for k in ("g_vorausschau", "g_marke")]
            ueber.append(f"{u[0]} / {u[1]}")
        _in_readme(f"| {n} | {werte['a'][1]} / {werte['b'][1]} | {werte['a'][0]} von {werte['a'][1]} ({werte['a'][2]} Seeds) | "
                   f"{werte['b'][0]} von {werte['b'][1]} ({werte['b'][2]} Seeds) | {ueber[0]} und {ueber[1]} |")
    fuenf = E.zellen(zeilen, "gang90", 5)
    _in_readme(f"größtes g bei 5 Punkten {_z(max(z['g_vorausschau'] for z in fuenf))} mit Vorausschau und "
               f"{_z(max(z['g_marke'] for z in fuenf))} mit dem besten Vektor")


def test_gang_tabelle():
    gang = E.gang()
    for variante, titel in (("wand", "4 Zellen, Ziel an der Wand"), ("mitte", "3 Zellen, Ziel in der Mitte")):
        for q in (0.7, 0.9):
            z = gang[(variante, q)]
            _in_readme(f"| {titel} | {_z(q, 1)} | {_z(z['v_stern'])} | {_z(z['v_blind'])} | {_z(z['v_qmdp'])} | {_z(z['g_qmdp'])} |")


def test_gang_falsche_ablieferungen():
    falsch = E.gang_falsch()
    a, b = falsch[("mitte", 0.7, "qmdp")]["anteil"], falsch[("mitte", 0.7, "optimal")]["anteil"]
    _in_readme(f"QMDP liefert zu {E.prozent(a)} an der falschen Zelle ab, Belief-optimal zu {E.prozent(b)}")
    a, b = falsch[("wand", 0.7, "qmdp")]["anteil"], falsch[("wand", 0.7, "optimal")]["anteil"]
    _in_readme(f"Ziel an der Wand: {E.prozent(a)} gegen {E.prozent(b)}")


def test_gang_kurve():
    gang = E.gang()
    wand = [gang[("wand", q)]["g_qmdp"] for q in C.GANG_Q if q >= 0.7]
    _in_readme(f"ab q = 0,7 höchstens {_z(max(wand), 3)}")
    assert max(wand) < 0.0935
    mitte = [gang[("mitte", q)]["g_qmdp"] for q in (0.65, 0.7, 0.75)]
    assert all(g > 1 for g in mitte)
    assert [q for q in C.GANG_Q if gang[("mitte", q)]["g_qmdp"] > 1] == [0.65, 0.7, 0.75]
    _in_readme(f"g = {_z(mitte[0])}, {_z(mitte[1])} und {_z(mitte[2])}")
    d = gang[("mitte", 0.65)]["v_stern"] - gang[("mitte", 0.65)]["v_blind"]
    _in_readme(f"nur {_z(d)} Ertragspunkte wert")


def test_gang_schlechter_als_ohne_sensor_von_055_bis_075():
    gang = E.gang()
    unter = [q for q in C.GANG_Q if gang[("mitte", q)]["v_qmdp"] < gang[("mitte", q)]["v_blind"]]
    assert unter == [0.55, 0.6, 0.65, 0.7, 0.75]
    _in_readme("von q = 0,55 bis 0,75 schlechter als ohne Sensor (4,16)")
    a, b = gang[("mitte", 0.55)], gang[("mitte", 0.6)]
    assert a["v_stern"] - a["v_blind"] <= 1 and b["v_stern"] - b["v_blind"] <= 1
    _in_readme(f"Bei q = 0,55 und 0,6 erreicht es {_z(a['v_qmdp'])} und {_z(b['v_qmdp'])}")
    assert _z(a["v_blind"]) == "4,16"


def test_gang_kaum_abliefern_und_oefter_falsch():
    falsch = E.gang_falsch()
    nq, no = falsch[("mitte", 0.6, "qmdp")], falsch[("mitte", 0.6, "optimal")]
    _in_readme(f"auf {_z(nq['ablieferungen'], 1)} Ablieferungen, Belief-optimal auf {_z(no['ablieferungen'], 1)}")
    _in_readme(f"({E.prozent(nq['anteil'])} gegen {E.prozent(no['anteil'])})")
    assert nq["anteil"] > 1.9 * no["anteil"]
    # "kaum noch abliefern" gilt nur für das Ziel in der Mitte, an der Wand liefert QMDP sogar öfter ab
    assert falsch[("wand", 0.55, "qmdp")]["ablieferungen"] > falsch[("wand", 0.55, "optimal")]["ablieferungen"]
    _in_readme("Mit dem Ziel in der Mitte liefert es bei sehr schwachem Sensor kaum noch ab")


def test_pbvi_mit_wenigen_punkten_oft_schlechter_als_qmdp():
    zeilen, q = E.pbvi_zeilen(), E.aufgaben()["gang90"]["g_qmdp"]
    teile = []
    for m in "ab":
        t = [z for z in E.zellen(zeilen, "gang90", 5) if z[f"seeds_{m}"]]
        schlechter = [sum(z[k] > q + 1e-6 for z in t) for k in ("g_vorausschau", "g_marke")]
        assert schlechter[0] == schlechter[1]
        teile.append(f"{schlechter[0]} von {len(t)}")
    _in_readme(f"(bei 5 Punkten {teile[0]} und {teile[1]} Mengen)")


def test_groebere_bewertung_nur_bei_den_schlechtesten_mengen():
    zeilen = [z for z in E.pbvi_zeilen() if z["aufgabe"] == "gang90"]
    grob = [z for z in zeilen if float(z["aufloesung"]) > 0.001]
    assert grob and {E.zahl(z["g_vorausschau"]) for z in grob} == {"2,34"}
    assert not [z for z in zeilen if z not in grob and E.zahl(z["g_vorausschau"]) == "2,34"]
    assert {float(z["aufloesung"]) for z in E.pbvi_zeilen() if z["aufgabe"] != "gang90"} == {0.0001}
    _in_readme("nur für die Punktmengen mit g = 2,34 musste sie gröber runden (0,01)")


def test_pbvi_lauf_steht_in_der_readme_wie_im_kern():
    parameter = inspect.signature(M.pbvi).parameters
    assert parameter["tol"].default == 1e-7 and parameter["max_schritte"].default == 2000
    P = M.tiger(0.85, 10)
    _in_readme(f"(Tiger: −{E.ganz(round(-P.R.min() / (1 - L.GAMMA)))})")
    _in_readme("um weniger als 1e-7 steigen (höchstens 2 000 Schritte)")
    assert any(len(M.pbvi(P, M.pbvi_punkte(P, 3, seed=s)).G) > 3 for s in (1, 4, 5))      # mehr Vektoren als Punkte gibt es wirklich
