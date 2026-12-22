"""Feste Werte der Demo: Aufgaben, Regler, Schnellstart, Messaufbau, Farben und Adressen."""

APP_TITLE = "Abkürzungen beim Entscheiden unter Unsicherheit"
REIHE = "Teilbeobachtbare Entscheidungen"

# ---------------------------------------------------------------- Regler (Tiger)
C_MIN, C_MAX, C_STUFE = 0, 60, 1
Q_STUFEN = (0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95)
DEFAULT_C, DEFAULT_Q = 10, 0.85
C_QMDP_NIE = 45          # oberhalb dieses Preises hört QMDP nie; genau bei 45 herrscht im Start-Belief Gleichstand

PRESETS = {
    "Ein Signal zu früh": {"c": 10, "q": 0.85},
    "QMDP trifft das Optimum": {"c": 1, "q": 0.85},
    "Schwacher Sensor": {"c": 1, "q": 0.7},
    "Genauer Gleichstand": {"c": 45, "q": 0.85},
    "Hören wird QMDP zu teuer": {"c": 50, "q": 0.85},
}
PRESET_HELP = {
    "Ein Signal zu früh": "Hören kostet 10, ein Signal ist mit 0,85 richtig: QMDP öffnet nach einem Signal, das Optimum erst bei Vorsprung 2.",
    "QMDP trifft das Optimum": "Hören kostet 1: Beide öffnen beim Vorsprung 2.",
    "Schwacher Sensor": "Ein Signal ist nur mit 0,7 richtig, Hören kostet 1: QMDP öffnet ein Signal früher als das Optimum.",
    "Genauer Gleichstand": "Hören kostet 45: Ohne Signal sind für QMDP Hören, links und rechts öffnen gleich viel wert.",
    "Hören wird QMDP zu teuer": "Hören kostet 50: QMDP öffnet sofort und hört nie.",
}

# ---------------------------------------------------------------- PBVI (Reiter 3), vorgerechnet
AUFGABEN = {
    "t70c1": {"art": "tiger", "q": 0.7, "c": 1.0},
    "t70c10": {"art": "tiger", "q": 0.7, "c": 10.0},
    "t85c1": {"art": "tiger", "q": 0.85, "c": 1.0},
    "t85c10": {"art": "tiger", "q": 0.85, "c": 10.0},
    "t95c1": {"art": "tiger", "q": 0.95, "c": 1.0},
    "t95c10": {"art": "tiger", "q": 0.95, "c": 10.0},
    "gang90": {"art": "gang", "q": 0.9},
}
AUFGABEN_NAMEN = {
    "t70c1": "Tiger q = 0,7, c = 1",
    "t70c10": "Tiger q = 0,7, c = 10",
    "t85c1": "Tiger q = 0,85, c = 1",
    "t85c10": "Tiger q = 0,85, c = 10",
    "t95c1": "Tiger q = 0,95, c = 1",
    "t95c10": "Tiger q = 0,95, c = 10",
    "gang90": "Lagerroboter, Sensor 0,9",
}
DEFAULT_AUFGABE = "t85c10"
PUNKTZAHLEN = {"tiger": (3, 4, 5, 7, 10, 20), "gang": (5, 10, 20, 50)}
SEEDMENGEN = {"a": tuple(range(1, 31)), "b": tuple(range(101, 131))}
SEEDMENGEN_NAMEN = {"a": "Zufalls-Seeds 1 bis 30", "b": "Zufalls-Seeds 101 bis 130"}
AUSFUEHRUNGEN = ("beide", "vorausschau", "marke")
AUSFUEHRUNG_NAMEN = {"beide": "beide nebeneinander", "vorausschau": "mit Vorausschau", "marke": "Aktion des besten Vektors"}
SCHWELLE_GUT = 0.01          # verfehlter Anteil bis 0,01 zählt als "trifft das Optimum fast"
BELIEF_RASTER = 2001         # Beliefs, an denen die 3-Punkte-Politik mit QMDP verglichen wird

# ---------------------------------------------------------------- Lagerroboter (Reiter 2), vorgerechnet
GANG_Q = Q_STUFEN
GANG_VARIANTEN = {
    "wand": {"n": 4, "ziel": 3},
    "mitte": {"n": 3, "ziel": 1},
}
GANG_NAMEN = {"wand": "4 Zellen, Ziel an der Wand", "mitte": "3 Zellen, Ziel in der Mitte"}
GANG_SCHRITTE = 200          # Schritte, über die falsche Ablieferungen gezählt werden
GANG_Q_BEISPIEL = 0.7

# ---------------------------------------------------------------- Raster der Leiterformel (README und Fachteil), vorgerechnet
RASTER_Q = (0.55, 0.99, 0.005)
RASTER_C = (0.0, 90.0, 0.1)

# ---------------------------------------------------------------- Farben (auch für Rot-Grün-Sehschwäche unterscheidbar)
FARBE_HOEREN = "#0072B2"
FARBE_LINKS = "#D55E00"
FARBE_RECHTS = "#009E73"
FARBE_GLEICH = "#999999"
FARBE_QMDP = "#D55E00"
FARBE_VORAUSSCHAU = "#0072B2"
FARBE_MARKE = "#CC79A7"
FARBE_GANG = {"wand": "#0072B2", "mitte": "#D55E00"}

# ---------------------------------------------------------------- Adressen
_ORG = "https://github.com/sebastianhanisch-net"
REPO = "punktbasiert-demo"
GITHUB = f"{_ORG}/{REPO}"
LIVE = f"https://sebastianhanisch-{REPO}.streamlit.app/"
GESCHWISTER = {
    "verdeckter-zustand-demo": "Reicht die letzte Meldung?",
    "belief-demo": "Wie sicher muss man sein?",
    "belief-wertfunktion-demo": "Was ist ein Belief wert?",
    "gedaechtnis-fenster-demo": "Wie weit zurück?",
    "pomdp-lernen-demo": "Lernen, ohne alles zu sehen",
    "pomdp-verfahrenswahl-demo": "Welches Verfahren wann?",
}
LINKS = {repo: f"{_ORG}/{repo}" for repo in GESCHWISTER}
