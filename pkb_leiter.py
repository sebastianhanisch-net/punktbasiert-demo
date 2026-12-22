"""Tiger in geschlossener Form: die Politiken "öffne die wahrscheinlichere Tür, sobald der Vorsprung k erreicht ist".

Der Vorsprung ist die Zahl der Signale, die eine Seite mehr hat als die andere. Er allein bestimmt den Belief, deshalb ist jede solche Politik eine kleine
Markov-Kette, deren Wert sich als lineares Gleichungssystem lösen lässt. Dieser Rechenweg benutzt keine Alpha-Vektoren und nichts aus dem Kern
(`rw_pomdp.py`); er liefert das Optimum (bestes k), QMDP, Most-likely-State und den Wert ohne Beobachtung.

Aufgabe: Hören kostet c, ein Signal ist mit q richtig, die richtige Tür bringt +10, die Tigertür -100, danach beginnt alles neu; Dauerbetrieb mit
Abzinsung 0,95, Start-Belief je zur Hälfte."""

from functools import lru_cache

import numpy as np

GAMMA = 0.95
GEWINN, STRAFE = 10.0, -100.0
K_MAX = 60                   # größter geprüfter Vorsprung
TOL = 1e-8                   # wie im Kern: Aktionen so nah beieinander gelten als gleich viel wert
MINDEST_D = 1.0              # ist der Wert der Beobachtung höchstens 1 Punkt, wird kein Anteil angegeben


def leiter(q, n=K_MAX):
    """b_n = P(die wahrscheinlichere Seite ist richtig) bei Vorsprung n; p_n = P(nächstes Signal stimmt zu)."""
    stufe = np.arange(n + 1)
    b = 1.0 / (1.0 + ((1.0 - q) / q) ** stufe)
    return b, b * q + (1.0 - b) * (1.0 - q)


def wert_offen(q, cs, offen):
    """Wert ab Belief 0,5 für alle Hörpreise cs (Vektor), wenn beim Vorsprung n mit Wahrscheinlichkeit offen[n] geöffnet wird (letzter Eintrag 1)."""
    cs = np.atleast_1d(np.asarray(cs, float))
    k = len(offen) - 1
    b, p = leiter(q, k)
    matrix = np.eye(k + 1)
    rechts = np.zeros((k + 1, len(cs)))
    for n in range(k + 1):
        o = offen[n]
        sofort = b[n] * GEWINN + (1.0 - b[n]) * STRAFE if n else (GEWINN + STRAFE) / 2.0
        rechts[n] = o * sofort - (1.0 - o) * cs
        matrix[n, 0] -= GAMMA * o
        if o < 1:
            if n == 0:
                matrix[0, 1] -= GAMMA * (1.0 - o)
            else:
                matrix[n, n + 1] -= GAMMA * (1.0 - o) * p[n]
                matrix[n, n - 1] -= GAMMA * (1.0 - o) * (1.0 - p[n])
    return np.linalg.solve(matrix, rechts)[0]


def wert_k(q, cs, k):
    """Wert der Politik "öffnen beim Vorsprung k" (k = None: nie öffnen)."""
    cs = np.atleast_1d(np.asarray(cs, float))
    if k is None:
        return -cs / (1.0 - GAMMA)
    return wert_offen(q, cs, [0.0] * k + [1.0])


def optimum(q, cs):
    """Bestes k (0 bis K_MAX, -1 = nie öffnen) und V* je Preis. Bei gleich guten k gewinnt das kleinste."""
    cs = np.atleast_1d(np.asarray(cs, float))
    werte = np.array([wert_k(q, cs, k) for k in range(K_MAX + 1)] + [wert_k(q, cs, None)])
    best = werte.max(axis=0)
    k = np.argmax(werte >= best - 1e-9, axis=0)
    return np.where(k == K_MAX + 1, -1, k), best


def qmdp_offen(q, c):
    """(offen je Vorsprung, erster Vorsprung mit sicherem Öffnen, Vorsprung mit Gleichstand oder None).

    QMDP hört, solange P(falsche Tür) > (10 + c) / 110; der Unterschied "Hören minus Öffnen" ist 110 * P(falsch) - 10 - c."""
    b, _ = leiter(q)
    offen, gleich = [], None
    for n in range(K_MAX + 1):
        vorsprung = 110.0 * (1.0 - b[n]) - 10.0 - c
        if vorsprung > TOL:
            offen.append(0.0)
        elif vorsprung < -TOL:
            offen.append(1.0)
            return offen, n, gleich
        else:                                   # genauer Gleichstand: im Start drei Aktionen, sonst Hören und eine Tür
            offen.append(2.0 / 3.0 if n == 0 else 0.5)
            gleich = n
    raise ValueError("QMDP öffnet innerhalb von K_MAX Signalen nicht")


def wert_qmdp(q, c):
    return float(wert_offen(q, [c], qmdp_offen(q, c)[0])[0])


def wert_blind(cs):
    """Bester Ertrag ohne jede Beobachtung: der Belief bleibt 0,5, also immer hören (-c) oder immer öffnen (-45 im Mittel)."""
    cs = np.asarray(cs, float)
    return np.maximum(-cs, (GEWINN + STRAFE) / 2.0) / (1.0 - GAMMA)


def wert_mls():
    """Most-likely-State: im Start-Belief sind beide Seiten gleich wahrscheinlich, es öffnet sofort (je zur Hälfte) und hört deshalb nie."""
    return (GEWINN + STRAFE) / 2.0 / (1.0 - GAMMA)


def anteil(v, v_stern, v_blind):
    """Verfehlter Anteil des Beobachtungswerts g = (V* - V) / (V* - V_blind); nan, wenn die Beobachtung höchstens 1 Punkt wert ist."""
    d = v_stern - v_blind
    return float((v_stern - v) / d) if d > MINDEST_D else float("nan")


@lru_cache(maxsize=2048)
def analyse(q, c):
    """Alle Größen eines Reglerpunkts als Wörterbuch."""
    k, v = optimum(q, [c])
    offen, k_q, gleich = qmdp_offen(q, c)
    v, vq = float(v[0]), float(wert_offen(q, [c], offen)[0])
    vb, vm = float(wert_blind(c)), wert_mls()
    return {"q": q, "c": c, "k_opt": int(k[0]), "k_qmdp": k_q, "gleich": gleich, "offen": offen, "v": v, "v_qmdp": vq, "v_mls": vm, "v_blind": vb,
            "d": v - vb, "g_qmdp": anteil(vq, v, vb), "g_mls": anteil(vm, v, vb)}


def stuecke(q, c_min, c_max, schritte=601):
    """g von QMDP über den Preis c, zerlegt in Stücke mit gleicher QMDP-Politik: Liste (cs, g). Sprungstellen (Wechsel des Vorsprungs, Gleichstände)
    trennen die Stücke, damit keine senkrechten Striche entstehen."""
    cs = np.linspace(c_min, c_max, schritte)
    _, v = optimum(q, cs)
    schluessel = []
    for c in cs:
        offen, _, gleich = qmdp_offen(q, c)
        schluessel.append((len(offen), gleich))
    g = np.full(len(cs), np.nan)
    d = v - wert_blind(cs)
    for key in set(schluessel):
        idx = np.array([i for i, s in enumerate(schluessel) if s == key])
        offen, _, _ = qmdp_offen(q, cs[idx[0]])
        vq = wert_offen(q, cs[idx], offen)
        ok = d[idx] > MINDEST_D
        g[idx[ok]] = (v[idx][ok] - vq[ok]) / d[idx][ok]
    out, start = [], 0
    for i in range(1, len(cs) + 1):
        if i == len(cs) or schluessel[i] != schluessel[start]:
            out.append((cs[start:i], g[start:i]))
            start = i
    return out
