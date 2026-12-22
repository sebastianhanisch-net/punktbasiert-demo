"""Zahlenformate, Urteile (reine Funktionen) und das Einlesen der vorgerechneten Tabellen."""

import csv
import math
from pathlib import Path

import pkb_constants as C
import pkb_leiter as L

DATEN = Path(__file__).resolve().parent / "data"


# ---------------------------------------------------------------- Formate

def zahl(x, stellen=2):
    """Deutsche Schreibweise mit Minuszeichen; nan wird zu "–"."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    text = f"{x:,.{stellen}f}".replace(",", " ").replace(".", ",")
    if text.startswith("-"):
        rest = text[1:]
        return rest if set(rest) <= {"0", ",", " "} else "−" + rest
    return text


def ganz(n):
    return f"{int(n):,}".replace(",", " ")


def prozent(anteil, stellen=1):
    return zahl(100.0 * anteil, stellen) + " %"


def signale(n):
    return "ein Signal" if n == 1 else f"{ {2: 'zwei', 3: 'drei', 4: 'vier'}.get(n, str(n)) } Signale"


# ---------------------------------------------------------------- Urteile

def fall(a):
    """Welcher Fall liegt bei diesem Reglerpunkt vor? Die Reihenfolge der Prüfungen ist Teil der Aussage."""
    if not a["d"] > L.MINDEST_D:
        return "kein_anteil"
    if a["gleich"] is not None:
        return "gleichstand"
    if a["c"] > C.C_QMDP_NIE:
        return "nie"
    if a["k_qmdp"] == a["k_opt"] or a["v"] - a["v_qmdp"] < 1e-6:
        return "optimal"
    return "frueh"


def verdict_qmdp(a):
    """(Art der Meldung, Text) zu einem Reglerpunkt (Ergebnis von pkb_leiter.analyse)."""
    name = fall(a)
    werte = f"Ertrag {zahl(a['v_qmdp'])} gegen {zahl(a['v'])} beim Optimum"
    if name == "kein_anteil":
        return "info", (f"Die Beobachtungen sind hier höchstens einen Ertragspunkt wert (Optimum {zahl(a['v'])}, ohne Beobachtung {zahl(a['v_blind'])}). "
                        f"Ein verfehlter Anteil wird dann nicht angegeben; QMDP erreicht {werte}.")
    g = f"verfehlter Anteil des Beobachtungswerts g = {zahl(a['g_qmdp'])}"
    if name == "gleichstand":
        wo = ("ohne ein einziges Signal sind für QMDP Hören, links und rechts öffnen gleich viel wert; es wählt jedes zu einem Drittel"
              if a["gleich"] == 0 else
              f"beim Vorsprung {a['gleich']} sind für QMDP Hören und Öffnen gleich viel wert; es wählt beides zur Hälfte")
        return "warning", f"Genauer Gleichstand: {wo[0].upper() + wo[1:]}. {werte}, {g}."
    if name == "nie":
        return "warning", (f"Oberhalb von c = {C.C_QMDP_NIE} hört QMDP nie: Schon ohne ein Signal ist ihm das Öffnen lieber. "
                           f"Damit erreicht es genau den Wert, den man auch ohne jede Beobachtung bekäme: {werte}, {g}.")
    if name == "optimal":
        return "success", f"QMDP öffnet bei demselben Vorsprung wie das Optimum ({a['k_qmdp']}). {werte}, {g}."
    n = a["k_opt"] - a["k_qmdp"]
    klein = " Der Verlust ist hier trotzdem klein." if a["g_qmdp"] <= C.SCHWELLE_GUT else ""
    return "warning", (f"QMDP öffnet {signale(n)} zu früh: beim Vorsprung {a['k_qmdp']} statt {a['k_opt']}. {werte}, {g}.{klein}")


def satz_mls(a):
    return (f"Most-likely-State öffnet schon ohne ein Signal (beide Seiten sind gleich wahrscheinlich, also je zur Hälfte links oder rechts) und hört "
            f"deshalb nie. Ertrag {zahl(a['v_mls'])}" + (f", g = {zahl(a['g_mls'])}." if not math.isnan(a["g_mls"]) else "."))


def satz_einmal(wie_qmdp):
    """Hinweis auf die Einmal-Regel, nur wenn sie an diesem Punkt dieselbe Politik ist."""
    if not wie_qmdp:
        return ""
    return ("Bei dieser Einstellung ist QMDP dieselbe Politik wie die **Einmal-Regel** (hören, solange eine einzige weitere Beobachtung mehr bringt, "
            "als sie kostet; bei genauem Gleichstand hört sie nicht). Die Demo "
            f"[{C.GESCHWISTER['belief-wertfunktion-demo']}]({C.LINKS['belief-wertfunktion-demo']}) erklärt diese Regel.")


# ---------------------------------------------------------------- Vorgerechnete Tabellen

def _lies(name):
    with open(DATEN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _f(text):
    return float(text)


def pbvi_zeilen():
    out = []
    for z in _lies("pbvi.csv"):
        out.append({"aufgabe": z["aufgabe"], "n": int(z["n"]), "menge": z["menge"], "punkte": int(z["punkte"]),
                    "seeds_a": [int(s) for s in z["seeds_a"].split()], "seeds_b": [int(s) for s in z["seeds_b"].split()],
                    "vektoren": int(z["vektoren"]), "abweichung_qmdp": int(z["abweichung_qmdp"]), "g_vorausschau": _f(z["g_vorausschau"]),
                    "g_marke": _f(z["g_marke"]), "aufloesung": _f(z["aufloesung"]), "ok": z["ok"] == "1"})
    return out


def aufgaben():
    return {z["aufgabe"]: {k: _f(z[k]) for k in ("v_stern", "v_blind", "v_qmdp", "g_qmdp", "aufloesung_qmdp")} for z in _lies("aufgaben.csv")}


def gang():
    out = {}
    for z in _lies("gang.csv"):
        out[(z["variante"], _f(z["q"]))] = {k: _f(z[k]) for k in ("v_stern", "v_blind", "v_qmdp", "v_mls", "g_qmdp", "g_mls", "aufloesung_qmdp")} | {
            "ok": z["ok"] == "1"}
    return out


def gang_falsch():
    return {(z["variante"], _f(z["q"]), z["politik"]): {k: _f(z[k]) for k in ("ablieferungen", "falsch", "anteil", "aufloesung")}
            for z in _lies("gang_falsch.csv")}


def raster():
    return {z["teilraster"]: {k: _f(v) for k, v in z.items() if k != "teilraster"} for z in _lies("raster.csv")}


def raster_je_q():
    return {_f(z["q"]): {k: _f(z[k]) for k in ("punkte", "gleicher_vorsprung", "g_max")} for z in _lies("raster_je_q.csv")}


def raster_info():
    return {k: int(v) for k, v in _lies("raster_info.csv")[0].items()}


def zellen(zeilen, aufgabe, n):
    """Die verschiedenen Punktmengen einer Zelle (Aufgabe und Punktzahl)."""
    return [z for z in zeilen if z["aufgabe"] == aufgabe and z["n"] == n]


def zaehle(zeilen, aufgabe, n, ausfuehrung, menge):
    """Zählung für eine Seed-Menge: (Punktmengen mit g <= 0,01, verschiedene Punktmengen, Seeds mit g <= 0,01, Seeds)."""
    teil = [z for z in zellen(zeilen, aufgabe, n) if z[f"seeds_{menge}"]]
    gut = [z for z in teil if z[f"g_{ausfuehrung}"] <= C.SCHWELLE_GUT]
    return len(gut), len(teil), sum(len(z[f"seeds_{menge}"]) for z in gut), sum(len(z[f"seeds_{menge}"]) for z in teil)


def verdict_pbvi(zeilen, aufgabe, ausfuehrung):
    """(Art, Text): ab welcher Punktzahl trifft jede geprüfte Punktmenge das Optimum fast (g <= 0,01)?"""
    art = C.AUFGABEN[aufgabe]["art"]
    ns = C.PUNKTZAHLEN[art]
    arten = ("vorausschau", "marke") if ausfuehrung == "beide" else (ausfuehrung,)
    teile = []
    alle_ok = True
    for a in arten:
        ab = None
        for i in range(len(ns)):
            if all(z[f"g_{a}"] <= C.SCHWELLE_GUT for n in ns[i:] for z in zellen(zeilen, aufgabe, n)):
                ab = ns[i]
                break
        name = "Mit Vorausschau" if a == "vorausschau" else "Mit der Aktion des besten Vektors"
        kleinste = zellen(zeilen, aufgabe, ns[0])
        schlecht = sum(1 for z in kleinste if z[f"g_{a}"] > C.SCHWELLE_GUT)
        if ab is None:
            alle_ok = False
            teile.append(f"{name} trifft auch mit {ns[-1]} Punkten nicht jede Punktmenge das Optimum fast (g ≤ 0,01).")
        elif ab == ns[0]:
            teile.append(f"{name} trifft schon mit {ns[0]} Punkten jede geprüfte Punktmenge das Optimum fast (g ≤ 0,01).")
        else:
            teile.append(f"{name} trifft erst ab {ab} Punkten jede geprüfte Punktmenge das Optimum fast (g ≤ 0,01); "
                         f"bei {ns[0]} Punkten sind es {len(kleinste) - schlecht} von {len(kleinste)} Punktmengen.")
    return ("success" if alle_ok else "warning"), " ".join(teile) + " (Punktmengen beider Seed-Mengen zusammen.)"
