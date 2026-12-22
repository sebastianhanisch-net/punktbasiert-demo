"""Texte der App. Zahlen aus den Messungen werden aus den vorgerechneten Tabellen eingesetzt, nicht abgeschrieben."""

import math

import pkb_constants as C
import pkb_evaluation as E


def _link(repo):
    return f"[{C.GESCHWISTER[repo]}]({C.LINKS[repo]})"


def reihen_satz():
    links = [_link(repo) for repo in C.GESCHWISTER]
    return f"Teil der Reihe „{C.REIHE}“: " + ", ".join(links[:-1]) + f" und {links[-1]}."


INTRO = (
    "Vor zwei Türen: hinter einer steht ein **Tiger**, hinter der anderen liegt Geld. Man darf **hören**, das kostet etwas und stimmt nicht immer, "
    "oder eine Tür **öffnen**. Wer den Zustand nicht sieht, müsste eigentlich mit seiner Vermutung darüber planen (**Belief-optimal**). Das ist teuer zu "
    "rechnen. Drei **Abkürzungen** tun etwas Einfacheres: **QMDP**, **Most-likely-State** und **PBVI**. Was verliert man dabei?"
)


def aufbau():
    return (
        "**Aufgabe (Tiger):** Zustand: Tiger links oder rechts. Hören kostet c; ein Signal nennt mit Güte q die richtige Seite. Die richtige Tür bringt "
        "+10, die Tigertür −100, danach beginnt alles neu. Gerechnet wird im Dauerbetrieb (Zukunft zählt mit 0,95), gestartet wird ohne Vorwissen.\n\n"
        "**Belief:** die Wahrscheinlichkeit für „Tiger rechts“. Sie hängt nur am **Vorsprung**: wie viele Signale eine Seite mehr hat als die andere.\n\n"
        "**Die Abkürzungen:**\n"
        "- **QMDP** rechnet so, als wäre ab dem nächsten Schritt alles bekannt.\n"
        "- **Most-likely-State** nimmt den wahrscheinlichsten Zustand für wahr.\n"
        "- **PBVI** plant nur an einigen ausgewählten Belief-Punkten.\n\n"
        "**Maß:** der **verfehlte Anteil des Beobachtungswerts** g = (V\\* − V) / (V\\* − V_blind). V\\* ist das Optimum, V der Ertrag der Abkürzung, V_blind das Beste "
        "ohne jede Beobachtung. 0 heißt so gut wie das Optimum, 1 so gut, als gäbe es kein Signal, über 1 schlechter als das.\n\n"
        "**Die drei Reiter:** wer wann öffnet, wann QMDP verliert (auch beim Lagerroboter), und wie viele Punkte PBVI braucht. Die Aufklapper "
        "**Fachteil**, **Wo die Annahmen enden** und **Mathematische Formulierung** stehen am Ende."
    )


REITER1 = (
    "Die Belief-Achse zeigt jeden Punkt, den die Signale erreichen können. Die drei Streifen sagen, was die Verfahren dort tun: **hören** oder "
    "**welche Tür öffnen**. Nach dem Öffnen geht es wieder in der Mitte los."
)

REITER2 = (
    "Der Preis des Hörens c läuft, die Signalgüte q bleibt die aus der Seitenleiste. Die Kurve zeigt, welchen Anteil am Wert der Beobachtung QMDP "
    "verschenkt. Sie springt, wo QMDP ein Signal früher oder später öffnet; die Stücke sind deshalb einzeln gezeichnet."
)


def reiter2_fuss():
    return ("In diesem Tiger öffnet QMDP nie später als das Optimum (Beweisskizze im Fachteil). Oberhalb von c = 45 hört es gar nicht mehr: "
            "Dann ist ihm das Öffnen ohne ein einziges Signal lieber. Genau bei c = 45 sind Hören, links und rechts öffnen für QMDP gleich viel wert.")


GANG_TITEL = "Lagerroboter: keine Aktion nur zum Nachsehen"


def gang_einleitung():
    return (
        "Ein Roboter fährt in einem Gang und soll an der Zielzelle abliefern (+10, danach neuer Auftrag in zufälliger Zelle). An falscher Stelle "
        "abliefern kostet 30, ein Fahrschritt 1. Ein Ortungssensor meldet nach jeder Aktion „Stirnwand“ (Endzellen) oder „Regalgang“, richtig mit q. "
        "Anders als beim Tiger gibt es **keine Aktion, die nur Information kauft**. Die Kurven sind vorgerechnet (Dauerbetrieb, Start gleichverteilt).\n\n"
        "Im Gang mit 3 Zellen und dem Ziel in der Mitte meldet „Regalgang“ nur die Zielzelle: der Sensor ist dort ein **Zielmelder**. Wo die "
        "Beobachtung höchstens 1 Ertragspunkt wert ist, wird kein g angegeben; Werte über 4 sind als Dreieck am oberen Rand gezeichnet."
    )


def gang_befund(gang, falsch):
    q = C.GANG_Q_BEISPIEL
    mitte, wand = gang[("mitte", q)], gang[("wand", q)]
    fq, fo = falsch[("mitte", q, "qmdp")], falsch[("mitte", q, "optimal")]
    wq, wo = falsch[("wand", q, "qmdp")], falsch[("wand", q, "optimal")]
    schlechter = ("schlechter als ohne Sensor" if mitte["v_qmdp"] < mitte["v_blind"] else "schwächer als das Optimum")
    werte_wand = [gang[("wand", x)]["g_qmdp"] for x in C.GANG_Q if gang[("wand", x)]["ok"] and x >= q]
    return (
        f"**Ziel in der Mitte, q = {E.zahl(q, 1)}:** QMDP erreicht {E.zahl(mitte['v_qmdp'])} statt {E.zahl(mitte['v_stern'])} (ohne Sensor "
        f"{E.zahl(mitte['v_blind'])}), g = {E.zahl(mitte['g_qmdp'])}: {schlechter}. In den ersten {C.GANG_SCHRITTE} Schritten gehen "
        f"{E.prozent(fq['anteil'])} seiner Ablieferungen an die falsche Zelle, bei Belief-optimal {E.prozent(fo['anteil'])}.\n\n"
        f"**Ziel an der Wand, q = {E.zahl(q, 1)}:** g = {E.zahl(wand['g_qmdp'])}; falsche Ablieferungen {E.prozent(wq['anteil'])} gegen "
        f"{E.prozent(wo['anteil'])}. Bei den gerechneten Güten ab q = {E.zahl(q, 1)} liegt g in diesem Gang höchstens bei {E.zahl(max(werte_wand), 3)}.\n\n"
        + gang_schwach(gang, falsch)
    )


def gang_schwach(gang, falsch):
    """Schwacher Sensor im Gang mit dem Ziel in der Mitte: schlechter als ohne Sensor, vor allem weil QMDP kaum abliefert."""
    unter_blind = [q for q in C.GANG_Q if gang[("mitte", q)]["v_qmdp"] < gang[("mitte", q)]["v_blind"]]
    ohne_g = [q for q in unter_blind if math.isnan(gang[("mitte", q)]["g_qmdp"])]
    mit_g = [q for q in unter_blind if q not in ohne_g]
    q_hoch = max(mit_g, key=lambda q: gang[("mitte", q)]["g_qmdp"])
    z = gang[("mitte", q_hoch)]
    q_leer = ohne_g[-1]
    nq, no = falsch[("mitte", q_leer, "qmdp")], falsch[("mitte", q_leer, "optimal")]
    ertraege = " und ".join(E.zahl(gang[("mitte", q)]["v_qmdp"]) for q in ohne_g)
    gueten = " und ".join(E.zahl(q, 2) for q in ohne_g)
    return (
        f"**Schwacher Sensor (Ziel in der Mitte):** QMDP ist hier bei allen gerechneten Güten von q = {E.zahl(unter_blind[0], 2)} bis "
        f"{E.zahl(unter_blind[-1], 2)} schlechter als ohne Sensor ({E.zahl(z['v_blind'])}). Bei q = {gueten} erreicht es {ertraege}; die "
        f"Beobachtung ist dort höchstens einen Ertragspunkt wert, deshalb gibt es kein g, und die Linie im Bild beginnt erst bei "
        f"q = {E.zahl(mit_g[0], 2)}. Bei q = {E.zahl(q_hoch, 2)} steigt g auf {E.zahl(z['g_qmdp'], 1)}, weil die Beobachtung dort nur "
        f"{E.zahl(z['v_stern'] - z['v_blind'])} Ertragspunkte wert ist.\n\n"
        f"Bei sehr schwachem Sensor verliert QMDP vor allem, weil es kaum abliefert: Bei q = {E.zahl(q_leer, 2)} kommt es in "
        f"{C.GANG_SCHRITTE} Schritten im Mittel auf {E.zahl(nq['ablieferungen'], 1)} Ablieferungen, Belief-optimal auf "
        f"{E.zahl(no['ablieferungen'], 1)}. Die wenigen treffen zudem häufiger die falsche Zelle ({E.prozent(nq['anteil'])} gegen "
        f"{E.prozent(no['anteil'])})."
    )


REITER3 = (
    "PBVI plant nur an einigen Belief-Punkten, die es durch Simulation auswählt, und legt an diesen Punkten Bewertungsvektoren an. Wie gut das "
    "Ergebnis ist, hängt davon ab, **welche** Punkte zufällig dabei sind. Darum zählt hier nicht der Zufalls-Seed, sondern die **verschiedene Punktmenge**: ein Punkt "
    "im Bild je Menge, die Größe sagt, wie viele Zufalls-Seeds sie erzeugen. Alles vorgerechnet, Dauerbetrieb."
)


def reiter3_hinweis(zeilen, aufgabe):
    """Was bei drei Punkten passiert (nur Tiger, aus den vorgerechneten Zählungen)."""
    if C.AUFGABEN[aufgabe]["art"] != "tiger":
        return ("Beim Lagerroboter erzeugen die Zufalls-Seeds viel mehr verschiedene Punktmengen als beim Tiger. Mit wenigen Punkten sind manche "
                "Mengen schlechter als ohne Sensor (g über 1), vor allem mit der Aktion des besten Vektors.")
    klein = E.zellen(zeilen, aufgabe, 3)
    wie = [z for z in klein if z["vektoren"] == 1 and z["abweichung_qmdp"] == 0]
    anders = [z for z in klein if z not in wie]
    teile = []
    if wie:
        wer = f"allen {len(klein)}" if not anders else f"{len(wie)} von {len(klein)}"
        teile.append(f"Mit 3 Punkten hat PBVI hier in {wer} Punktmengen nur einen Vektor („immer hören“) und wählt mit Vorausschau an allen "
                     f"{C.BELIEF_RASTER} geprüften Beliefs genau wie QMDP; ein gutes Ergebnis ist dann kein Verdienst der Punktmenge.")
    if anders:
        vek = sorted({z["vektoren"] for z in anders})
        abw = sorted({z["abweichung_qmdp"] for z in anders})
        v = f"{vek[0]}" if len(vek) == 1 else f"{vek[0]} bis {vek[-1]}"
        a = f"{abw[0]}" if len(abw) == 1 else f"{abw[0]} bis {abw[-1]}"
        wer = "Mit 3 Punkten hat PBVI hier" if not wie else "In den übrigen Punktmengen hat PBVI"
        teile.append(f"{wer} {v} Vektoren und weicht mit Vorausschau an {a} von {C.BELIEF_RASTER} geprüften Beliefs von QMDP ab.")
    return " ".join(teile)


PBVI_SATZ = ("Die PBVI-Wertschätzung ist eine **untere Schranke** für das Optimum, nicht der Ertrag der Politik; g stammt aus der exakten Bewertung "
             "der gespielten Politik. **Vorausschau:** einen Schritt voraus rechnen und dann die Vektoren benutzen. **Aktion des besten Vektors:** die "
             "Lehrbuch-Ausführung ohne diesen Schritt.")


def fachteil():
    return (
        "#### Von Hand (q = 0,85, c = 10)\n\n"
        "Nach einem Signal ist die vermeintlich sichere Tür mit der Wahrscheinlichkeit x₁ = 3/20 = 0,15 doch die falsche, beim Vorsprung 2 mit "
        "x₂ = 9/298 ≈ 0,030. Ein zweites Signal stimmt dem ersten mit 149/200 = 0,745 zu.\n\n"
        "QMDP nimmt an, ab dem nächsten Schritt sei der Zustand bekannt: Dann ist jeder Schritt 10 wert, der Rest 200, abgezinst 190.\n\n"
        "| Lage | hören | die sicherere Tür öffnen |\n"
        "|---|---:|---:|\n"
        "| ohne Signal | −10 + 190 = 180 | 10 − 110 · 0,5 + 190 = 145 |\n"
        "| nach einem Signal | 180 | 10 − 110 · 0,15 + 190 = 183,5 → **öffnen** |\n\n"
        "Die Regel „nach einem Signal öffnen“ ist V₁ = (−c + 0,95 · (10q − 100x₁)) / (1 − 0,95²) wert, hier −165,90. Die Regel „beim Vorsprung 2 "
        "öffnen“ ist das Optimum, −114,48. Immer hören ist −c / (1 − 0,95) = −200 wert. Also g = (−114,48 + 165,90) / 85,52 = 0,60.\n\n"
        "#### Warum QMDP hier wie eine Ein-Schritt-Regel wählt\n\n"
        "Nach dem Öffnen beginnt die Aufgabe neu, und bei bekanntem Zustand ist der Rest in beiden Zuständen gleich viel wert. Er fällt beim "
        "Vergleich heraus: QMDP öffnet genau dann, wenn Öffnen **jetzt** mehr bringt als einmal Hören (−c), also wenn P(falsche Tür) unter "
        "(10 + c) / 110 liegt. Ob Wissen später etwas wert wäre, rechnet es nicht mit. Beim Lagerroboter hängt der Rest vom Zustand ab, dort gilt das nicht.\n\n"
        "#### QMDP öffnet nie später als das Optimum (Beweisskizze)\n\n"
        "Der Unterschied „Hören minus Öffnen“ ist bei QMDP −c − (10 − 110 · x). Beim Optimum kommt γ · (E V\\*(b′) − V\\*(½)) dazu. V\\* ist konvex "
        "und symmetrisch, hat bei ½ sein Minimum, und der Belief ist im Mittel nach dem Hören derselbe wie davor. Also E V\\*(b′) ≥ V\\*(b) ≥ V\\*(½): "
        "Der Zusatz ist nicht negativ. Wo QMDP hört, hört das Optimum auch. Das gilt für diesen Tiger (Neustart, symmetrisches Signal), nicht für "
        "den Lagerroboter.\n\n"
        "#### Schranken und PBVI\n\n"
        "V_PBVI ≤ V\\* ≤ QMDP-Schranke, wobei die QMDP-Schranke max_a b · Q_MDP(·, a) ist. Sie ist nicht der Ertrag der QMDP-Politik, der unter V\\* "
        "liegt.\n\n"
        "Ein PBVI-Schritt nimmt jeden Belief-Punkt, rechnet für jede Aktion den Sofortertrag plus den besten vorhandenen Vektor je Beobachtung und "
        "behält den besten so entstandenen Vektor. Meist bleibt je Punkt ein Vektor (gleiche fallen zusammen); sind zwei Aktionen gleich gut oder "
        "wäre der neue Vektor an einem Punkt schlechter als der alte, bleiben mehr. Neue Punkte entstehen, indem jede Aktion einmal simuliert und der "
        "Nachfolger genommen wird, der am weitesten von den vorhandenen Punkten liegt.\n\n"
        "**Verwandt:** Die Seite " + _link("belief-demo") + " führt den Belief ein, " + _link("belief-wertfunktion-demo") + " die Vektoren und den "
        "Informationskauf, " + _link("gedaechtnis-fenster-demo") + " eine andere Abkürzung (nur die letzten Beobachtungen merken).\n\n"
        "**Literatur** (nur Teile, Kurzfassungen oder aus dem Gedächtnis gekannt, vor Verwendung am Original prüfen): Pineau, Gordon, Thrun (2003), "
        "punktbasierte Wertiteration; Littman, Cassandra, Kaelbling (1995) zu QMDP; Cassandra, Kaelbling, Littman (1994) zum Tiger. HSVI und "
        "SARSOP gehen weiter als PBVI und werden hier nicht gerechnet."
    )


GRENZEN = (
    "- Die Tiger-Aussagen gelten für **diesen** Tiger: Neustart nach dem Öffnen, +10 / −100, symmetrisches Signal, Dauerbetrieb mit 0,95. "
    "Die Gleichheit „QMDP = Ein-Schritt-Regel“ gilt nur, weil der Rest nach dem Öffnen nicht vom Zustand abhängt.\n"
    "- „QMDP öffnet nie später“ ist für diesen Tiger bewiesen, nicht für andere Aufgaben.\n"
    "- Die Zahl 45 (ab der QMDP nie hört) ist die QMDP-Schwelle (10 + c) / 110 = ½, nicht der Preis, ab dem Hören nichts mehr bringt. Die Schwellen "
    "für c folgen aus +10 und −100 und sind keine allgemeinen Grenzen.\n"
    "- Der Lagerroboter: zwei Gangformen, Fehlablieferung −30, Fahren gelingt mit 0,9. Andere Gänge geben andere Zahlen.\n"
    "- PBVI: Die Zahlen gelten für diese Punktauswahl und diese Zufallsquelle. Andere Erweiterungsregeln geben andere Zahlen. Die Anteile schwanken "
    "zwischen den beiden Seed-Mengen; wenige Punkte genügen nicht allgemein.\n"
    "- Die Bewertung einer Politik rundet Beliefs auf ein Raster von 0,0001. Nur für die Punktmengen des Gangs mit g = 2,34 musste sie gröber "
    "runden (0,01).\n"
    "- HSVI, SARSOP und Verfahren, die erst im Lauf planen, werden nur genannt."
)

MATHE = r"""
**Lesehilfe.** Gegeben sind Zustände s, Aktionen a, Beobachtungen o, Übergänge T, Beobachtungswahrscheinlichkeiten Z und Belohnungen R. Gesucht ist
eine Regel, die aus dem **Belief** b (Verteilung über die Zustände) eine Aktion wählt und den abgezinsten Ertrag möglichst groß macht.

| Symbol | Bedeutung |
|---|---|
| b, b′ | Belief vor und nach einem Schritt |
| γ | Abzinsung, hier 0,95 |
| V\*(b) | Ertrag der besten Regel ab Belief b |
| Γ | Menge der Vektoren α |
| Q_MDP(s, a) | Ertrag von a in s, wenn ab dem nächsten Schritt der Zustand bekannt ist |

$$b'(s') = \frac{Z(o \mid s', a)\,\sum_s T(s' \mid s, a)\, b(s)}{P(o \mid b, a)}$$

$$V^*(b) = \max_a \Big[ b \cdot R(\cdot, a) + \gamma \sum_o P(o \mid b, a)\, V^*(b') \Big] = \max_{\alpha \in \Gamma} \alpha \cdot b$$

**QMDP:** wählt die Aktion mit dem größten b · Q_MDP(·, a) und liefert die QMDP-Schranke

$$V^*(b) \le \max_a \sum_s b(s)\, Q_{\mathrm{MDP}}(s, a).$$

**Most-likely-State:** wählt die beste Aktion für den wahrscheinlichsten Zustand (bei Gleichstand gleich verteilt).

**PBVI:** wendet den Rückwärtsschritt nur an ausgewählten Beliefs an, je Punkt ein Backup:

$$\alpha_{a,o}^{b} = \arg\max_{\alpha \in \Gamma} \; b \cdot M_{a,o}\,\alpha, \qquad \alpha_a^{b} = R(\cdot, a) + \gamma \sum_o M_{a,o}\,\alpha_{a,o}^{b}$$

$$\alpha_b = \alpha_{a^*}^{b} \quad \text{mit} \quad a^* = \arg\max_a \; b \cdot \alpha_a^{b}$$

mit M_{a,o}(s, s′) = T(s′ | s, a) · Z(o | s′, a). Die so gebauten Vektoren liegen nie über V\*, also ist die PBVI-Wertschätzung eine untere
Schranke. Es ist eine **Skizze**: Start, Abbruch und Auswahl der Punkte stehen in der README.

Alle Aktionen bis 1e-8 unter dem Maximum gelten als gleich gut und werden zu gleichen Anteilen gewählt. Ausnahme ist die Einmal-Regel: Sie hört
nur, wenn der Zuwachs den Preis übersteigt; bei genauem Gleichstand hört sie nicht.
"""
