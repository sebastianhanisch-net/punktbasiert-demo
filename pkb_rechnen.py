"""Rechnungen mit dem gemeinsamen Kern: Aufgaben, punktbasierte Lösungen (PBVI), Lagerroboter, falsche Ablieferungen.

Wird zum Vorrechnen (`pkb_vorrechnen.py`) und von den Tests benutzt; die App rechnet daraus nur die Einmal-Regel live."""

import hashlib

import numpy as np

import pkb_constants as C
import pkb_leiter as L
import rw_pomdp as M

MAX_KNOTEN = 100_000


def aufgabe(schluessel):
    a = C.AUFGABEN[schluessel]
    return M.tiger(a["q"], a["c"]) if a["art"] == "tiger" else M.gang(q=a["q"])


def gang_modell(variante, q):
    return M.gang(q=q, **C.GANG_VARIANTEN[variante])


def punkt_schluessel(punkte):
    """Kennung einer Belief-Menge, unabhängig von der Reihenfolge der Punkte."""
    zeilen = sorted(tuple(z) for z in np.round(punkte, 9))
    return hashlib.sha1(repr([[float(x) for x in z] for z in zeilen]).encode("utf-8")).hexdigest()[:12]


def bewerte(P, pol, info=None):
    """Ertrag einer Belief-Politik im Dauerbetrieb. Reicht das feine Belief-Raster nicht, wird gröber gerundet (steht in info)."""
    info = {} if info is None else info
    try:
        return M.wert_politik(P, pol, max_knoten=MAX_KNOTEN, info=info)
    except M.Grenze:
        return M.wert_politik(P, pol, aufloesung=max(M.AUFLOESUNGEN), max_knoten=2 * MAX_KNOTEN, info=info)


def loese_aufgabe(P, max_sek=900.0):
    """V*, V_blind, Ertrag der QMDP-Politik (samt Belief-Raster) und die exakte Lösung."""
    loesung = M.loese(P, max_sek=max_sek)
    if not loesung.ok:
        raise M.Grenze(f"nicht exakt gelöst (Schranke {loesung.schranke:.3g})")
    info = {}
    vq = bewerte(P, M.pol_qmdp(P), info)
    return loesung, loesung.wert(), M.wert_blind(P), vq, info


def pbvi_zelle(P, punkte, v, v_blind):
    """Eine PBVI-Lösung auf der Belief-Menge `punkte`: g mit Vorausschau und mit der Aktion des besten Vektors."""
    pb = M.pbvi(P, punkte)
    d = v - v_blind
    g, grob = [], 0.0
    for pol in (pb.politik, pb.politik_marke):
        info = {}
        g.append((v - bewerte(P, pol, info)) / d)
        grob = max(grob, info["aufloesung"])
    return pb, g, grob


def abweichungen_qmdp(P, pb, raster=C.BELIEF_RASTER):
    """An wie vielen Beliefs eines gleichmäßigen Rasters wählt PBVI (mit Vorausschau) anders als QMDP? Nur für zwei Zustände."""
    x = np.linspace(0.0, 1.0, raster)
    B = np.stack([1.0 - x, x], 1)
    return int((np.abs(pb.politik(B) - M.pol_qmdp(P)(B)).max(axis=1) > 1e-9).sum())


def einmal_wie_qmdp(q, c, bis=None):
    """Wählt die Einmal-Regel des Kerns bei jedem Vorsprung bis zum Öffnen von QMDP dieselbe Aktion wie QMDP?"""
    offen, k_q, gleich = L.qmdp_offen(q, c)
    if gleich is not None:
        return False
    b, _ = L.leiter(q, k_q if bis is None else bis)
    B = np.stack([1.0 - b, b], 1)                        # Mehrheit für "Tiger rechts": P(rechts) = b_n
    P = M.tiger(q, c)
    return bool(np.allclose(M.pol_einmal(P)(B), M.pol_qmdp(P)(B), atol=1e-9))


def falsche_ablieferungen(P, pol, ziel, schritte=C.GANG_SCHRITTE):
    """Erwartete Zahl der Ablieferungen und der Ablieferungen an der falschen Zelle in den ersten `schritte` Schritten ab dem Start-Belief.

    Ohne Stichproben: die Belief-Politik wird als Regler gebaut und die Verteilung über (Knoten, Zustand) Schritt für Schritt weitergerechnet."""
    info = {}
    regler = None
    for res in M.AUFLOESUNGEN:
        try:
            regler = M.regler_aus_politik(P, pol, res, MAX_KNOTEN)
            info["aufloesung"] = res
            break
        except M.Grenze:
            continue
    if regler is None:
        raise M.Grenze("Belief-Regler zu groß")
    n, S = regler.n, P.S
    liefern = P.A - 1
    d = np.zeros((n, S))
    d[regler.start] = P.b0
    gesamt = falsch = 0.0
    for _ in range(schritte):
        neu = np.zeros((n, S))
        for a in range(P.A):
            masse = d * regler.pi[:, a][:, None]
            if a == liefern:
                gesamt += masse.sum()
                falsch += masse.sum() - masse[:, ziel].sum()
            for o in range(P.O):
                weiter = masse @ P.M[a, o]
                for s in range(S):
                    neu[:, s] += np.bincount(regler.weiter[:, a, o], weights=weiter[:, s], minlength=n)
        d = neu
    return float(gesamt), float(falsch), info["aufloesung"]
