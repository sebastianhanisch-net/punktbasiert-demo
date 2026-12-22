"""Plotly-Bilder der drei Reiter (alle Achsen fest, damit Touch-Scrollen nicht am Bild hängen bleibt)."""

import numpy as np
import plotly.graph_objects as go

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L

ZEILEN = (("Belief-optimal", "v"), ("QMDP", "q"), ("Most-likely-State", "m"))


def _layout(fig, hoehe, **kw):
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.28), separators=", ", **kw)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def entscheidungen(a, k_max):
    """Je Verfahren und Vorsprung n (0 bis k_max): Anteil "hören"; 1 = hört, 0 = öffnet, dazwischen Gleichstand."""
    k_opt = a["k_opt"]
    out = {"Belief-optimal": [], "QMDP": [], "Most-likely-State": []}
    for n in range(k_max + 1):
        out["Belief-optimal"].append(1.0 if (k_opt < 0 or n < k_opt) else 0.0)
        offen = a["offen"][n] if n < len(a["offen"]) else 1.0
        out["QMDP"].append(1.0 - offen)
        out["Most-likely-State"].append(0.0)
    return out


def anzeige_bereich(a):
    """Wie weit die Belief-Achse reicht: bis hinter den letzten Vorsprung, bei dem eines der Verfahren noch hört."""
    k = max(a["k_opt"], a["k_qmdp"], 1)
    return k + 1


def belief_streifen(q, a):
    """Belief-Achse mit den erreichbaren Punkten (Vorsprung -K .. K) und je Verfahren ein Streifen: hören oder welche Tür öffnen."""
    k = anzeige_bereich(a)
    b, _ = L.leiter(q, k)
    stufen = list(range(-k, k + 1))
    rechts = [float(b[s]) if s >= 0 else float(1.0 - b[-s]) for s in stufen]
    anteile = entscheidungen(a, k)
    fig = go.Figure()
    arten = {"hören": (C.FARBE_HOEREN, "circle"), "links öffnen": (C.FARBE_LINKS, "square"), "rechts öffnen": (C.FARBE_RECHTS, "diamond"),
             "Gleichstand": (C.FARBE_GLEICH, "x")}
    punkte = {name: ([], [], []) for name in arten}
    for zeile, _ in ZEILEN:
        for s, x in zip(stufen, rechts):
            h = anteile[zeile][abs(s)]
            if h >= 1.0:
                name, text = "hören", "hört"
            elif h <= 0.0:
                if s == 0:
                    name, text = "Gleichstand", "öffnet, je zur Hälfte links oder rechts"
                else:                                   # P(Tiger rechts) > 0,5: die linke Tür ist die richtige
                    name = "links öffnen" if s > 0 else "rechts öffnen"
                    text = name
            else:
                name, text = "Gleichstand", "Gleichstand: hört oder öffnet zu gleichen Anteilen"
            punkte[name][0].append(s)
            punkte[name][1].append(zeile)
            punkte[name][2].append(f"{zeile}: {text}<br>Vorsprung {s}, P(Tiger rechts) = {E.zahl(x, 4)}")
    for name, (farbe, symbol) in arten.items():
        xs, ys, texte = punkte[name]
        if not xs:
            continue
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", name=name, marker=dict(color=farbe, symbol=symbol, size=15), text=texte,
                                 hovertemplate="%{text}<extra></extra>"))
    schritt = 1 if k <= 6 else (2 if k <= 12 else 5)
    ticks = [s for s in stufen if s % schritt == 0]
    fig.update_xaxes(tickmode="array", tickvals=ticks, ticktext=[f"{s}<br>{E.zahl(rechts[s + k], 2)}" for s in ticks], range=[-k - 0.6, k + 0.6],
                     title_text="Vorsprung der Signale „rechts“ (darunter: P(Tiger rechts))")
    fig.update_yaxes(categoryorder="array", categoryarray=[z for z, _ in ZEILEN][::-1])
    return _layout(fig, 300)


def verlust_ueber_c(q, c_jetzt, a):
    """g von QMDP über den Hörpreis c, mit der Marke bei c = 45 und dem Punkt aus Reiter 1."""
    fig = go.Figure()
    for i, (cs, g) in enumerate(L.stuecke(q, C.C_MIN, C.C_MAX)):
        fig.add_trace(go.Scatter(x=cs, y=g, mode="lines" if len(cs) > 1 else "markers", line=dict(color=C.FARBE_QMDP, width=3),
                                 marker=dict(color=C.FARBE_QMDP, size=7), name="QMDP", showlegend=i == 0,
                                 hovertemplate="c = %{x:.1f}<br>g = %{y:.3f}<extra></extra>"))
    fig.add_vline(x=C.C_QMDP_NIE, line=dict(color=C.FARBE_GLEICH, dash="dash"), annotation_text="c = 45", annotation_position="top left")
    if a["d"] > L.MINDEST_D:
        fig.add_trace(go.Scatter(x=[c_jetzt], y=[a["g_qmdp"]], mode="markers", name="Ihre Einstellung",
                                 marker=dict(color="#111111", size=12, symbol="circle-open", line=dict(width=3)),
                                 hovertemplate="c = %{x}<br>g = %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="Preis des Hörens c", range=[C.C_MIN - 1, C.C_MAX + 1])
    fig.update_yaxes(title_text="verfehlter Anteil g", range=[-0.05, 1.1])
    return _layout(fig, 340)


GANG_RAND = 4.0


def gang_linien(gang):
    """g von QMDP über die Sensorgüte, zwei Gangformen (vorgerechnet)."""
    fig = go.Figure()
    for variante, name in C.GANG_NAMEN.items():
        qs = [q for q in C.GANG_Q if gang[(variante, q)]["ok"]]
        g = [gang[(variante, q)]["g_qmdp"] for q in qs]
        # Werte über dem Bildrand (kleiner Wert der Beobachtung, also großes Verhältnis) werden am Rand gezeichnet und beschriftet.
        y = [x if np.isnan(x) else min(x, GANG_RAND) for x in g]
        fig.add_trace(go.Scatter(x=qs, y=y, mode="lines+markers", name=name, line=dict(color=C.FARBE_GANG[variante], width=3),
                                 marker=dict(size=8, symbol=["triangle-up" if x > GANG_RAND else "circle" for x in g]),
                                 customdata=[E.zahl(x, 3) for x in g], hovertemplate="Sensor q = %{x}<br>g = %{customdata}<extra></extra>"))
        for q, x in zip(qs, g):
            if x > GANG_RAND:
                fig.add_annotation(x=q, y=GANG_RAND, text=f"g = {E.zahl(x, 1)}", showarrow=False, yshift=14)
    fig.add_hline(y=1.0, line=dict(color=C.FARBE_GLEICH, dash="dash"), annotation_text="g = 1: wie ohne Sensor", annotation_position="top right")
    fig.update_xaxes(title_text="Güte des Ortungssensors q", tickmode="array", tickvals=list(C.GANG_Q), range=[0.52, 0.98])
    fig.update_yaxes(title_text="verfehlter Anteil g", range=[-0.3, GANG_RAND * 1.14])
    return _layout(fig, 340)


def pbvi_punkte(zeilen, aufgabe, ausfuehrung, g_qmdp):
    """Je verschiedener Punktmenge ein Punkt (Größe: Zahl der Zufalls-Seeds, die sie erzeugen); QMDP als Linie."""
    ns = C.PUNKTZAHLEN[C.AUFGABEN[aufgabe]["art"]]
    arten = ("vorausschau", "marke") if ausfuehrung == "beide" else (ausfuehrung,)
    fig = go.Figure()
    hoch = max(g_qmdp if not np.isnan(g_qmdp) else 0.0, 0.1)
    for i, art in enumerate(arten):
        farbe = C.FARBE_VORAUSSCHAU if art == "vorausschau" else C.FARBE_MARKE
        symbol = "circle" if art == "vorausschau" else "diamond"
        versatz = 0.0 if len(arten) == 1 else (-0.17 if art == "vorausschau" else 0.17)
        xs, ys, groesse, texte = [], [], [], []
        for j, n in enumerate(ns):
            for z in [z for z in zeilen if z["aufgabe"] == aufgabe and z["n"] == n]:
                anzahl = len(z["seeds_a"]) + len(z["seeds_b"])
                xs.append(j + versatz)
                ys.append(z[f"g_{art}"])
                hoch = max(hoch, z[f"g_{art}"])
                groesse.append(7 + 2.4 * anzahl ** 0.5)
                texte.append(f"{n} Punkte, {C.AUSFUEHRUNG_NAMEN[art]}<br>g = {E.zahl(z[f'g_{art}'], 3)}<br>erzeugt von {anzahl} von 60 Zufalls-Seeds")
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", name=C.AUSFUEHRUNG_NAMEN[art],
                                 marker=dict(color=farbe, size=groesse, symbol=symbol, opacity=0.65, line=dict(color=farbe, width=1)),
                                 text=texte, hovertemplate="%{text}<extra></extra>"))
    if not np.isnan(g_qmdp):
        fig.add_trace(go.Scatter(x=[-0.5, len(ns) - 0.5], y=[g_qmdp, g_qmdp], mode="lines", name="QMDP",
                                 line=dict(color=C.FARBE_QMDP, dash="dash", width=2), hovertemplate=f"QMDP: g = {E.zahl(g_qmdp, 3)}<extra></extra>"))
    fig.update_xaxes(title_text="Zahl der Belief-Punkte", tickmode="array", tickvals=list(range(len(ns))), ticktext=[str(n) for n in ns],
                     range=[-0.6, len(ns) - 0.4])
    fig.update_yaxes(title_text="verfehlter Anteil g", range=[-0.07 * hoch, hoch * 1.1])
    return _layout(fig, 380)
