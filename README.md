# Abkürzungen beim Entscheiden unter Unsicherheit: QMDP, Most-likely-State und PBVI

Wer den Zustand nicht sieht, müsste mit seiner Vermutung darüber planen. Das ist teuer zu rechnen. **Was verliert, wer beim Entscheiden unter Unsicherheit abkürzt?** Gerechnet an zwei kleinen Aufgaben: dem **Tiger** hinter zwei Türen und einem **Lagerroboter** im Gang.

**[→ Demo live ausprobieren](https://sebastianhanisch-punktbasiert-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/punktbasiert-demo)

*Die Live-Adresse gilt erst nach dem Deploy der App; bis dahin führt sie ins Leere.*

Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?](https://github.com/sebastianhanisch-net/verdeckter-zustand-demo), [Wie sicher muss man sein?](https://github.com/sebastianhanisch-net/belief-demo), [Was ist ein Belief wert?](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo), [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo), [Lernen, ohne alles zu sehen](https://github.com/sebastianhanisch-net/pomdp-lernen-demo) und [Welches Verfahren wann?](https://github.com/sebastianhanisch-net/pomdp-verfahrenswahl-demo).

## Was man sieht

1. **Wer öffnet wann?** Die Belief-Achse mit allen Punkten, die die Signale erreichen, und drei Streifen: was Belief-optimal, QMDP und Most-likely-State dort tun. Darüber die vier Erträge. Regler: Preis des Hörens c (0 bis 60) und Signalgüte q (0,55 bis 0,95).
2. **Wann verliert QMDP?** Der verfehlte Anteil als Kurve über den Preis c, dazu der Lagerroboter über die Signalgüte.
3. **PBVI: wie viele Punkte?** Je verschiedener Punktmenge ein Punkt, für sechs Tiger-Aufgaben und den Gang, mit Vorausschau und mit der Aktion des besten Vektors.

**Die Aufgabe „Tiger“:** Zustand: Tiger links oder rechts. Hören kostet c, ein Signal nennt mit Güte q die richtige Seite. Die richtige Tür bringt +10, die Tigertür −100, danach beginnt alles neu. **Dauerbetrieb** (Zukunft zählt mit 0,95), Start ohne Vorwissen.

**Die Abkürzungen:** **QMDP** rechnet so, als wäre ab dem nächsten Schritt alles bekannt. **Most-likely-State** nimmt den wahrscheinlichsten Zustand für wahr. **PBVI** (punktbasierte Wertiteration) plant nur an ausgewählten Belief-Punkten.

**Das Maß:** der verfehlte Anteil des Beobachtungswerts g = (V\* − V) / (V\* − V_blind), mit V\* dem Optimum, V dem Ertrag der Abkürzung und V_blind dem Besten ohne jede Beobachtung. 0 heißt so gut wie das Optimum, 1 so gut, als gäbe es kein Signal, über 1 schlechter als das. Ist der Wert der Beobachtung V\* − V_blind höchstens 1, wird kein Anteil angegeben.

## Kernaussage

**QMDP tut so, als wäre nach dem nächsten Schritt alles bekannt, und greift deshalb zu, bevor es genug weiß.** Im Tiger öffnet es nie später als das Optimum, oft ein Signal zu früh. Ob das teuer ist, hängt an der Aufgabe: von gar nicht bis schlechter als ohne Sensor.

Voraussetzungen: „nie später“ ist für diesen Tiger (Neustart nach dem Öffnen, symmetrisches Signal) bewiesen (Skizze im Fachteil der Demo), nicht für den Lagerroboter. Dort kann QMDP auch anders scheitern: Mit dem Ziel in der Mitte liefert es bei sehr schwachem Sensor kaum noch ab. „Schlechter als ohne Sensor“ ist an einer Variante gemessen (3 Zellen, Ziel in der Mitte, Fehlablieferung −30), dort bei allen gerechneten Güten von q = 0,55 bis 0,75.

## Messungen

Alle Zahlen: Dauerbetrieb mit 0,95, Start-Belief gleichverteilt, exakt gerechnet, sofern nicht anders gesagt.

### Zwei Beispiele (Tiger, q = 0,85)

| | c = 1 | c = 10 |
|---|---:|---:|
| Belief-optimal | 19,37 | −114,48 |
| QMDP | 19,37 (g = 0) | −165,90 (g = 0,60) |
| Ohne Beobachtung | −20,00 | −200,00 |
| Most-likely-State | −900,00 (g = 23,35) | −900,00 (g = 9,18) |
| Vorsprung, ab dem geöffnet wird (Optimum / QMDP) | 2 / 2 | 2 / 1 |

Der **Vorsprung** ist die Zahl der Signale, die eine Seite mehr hat als die andere. Bei c = 10 ist QMDP hier dieselbe Politik wie die Einmal-Regel („hören, solange eine einzige weitere Beobachtung mehr bringt, als sie kostet“; bei genauem Gleichstand hört sie nicht), die die Demo [Was ist ein Belief wert?](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo) erklärt.

### Wann verliert QMDP? (Raster)

q von 0,55 bis 0,99 in Schritten von 0,005, c von 0 bis 90 in Schritten von 0,1: 80 189 Punkte, davon 64 356 mit V\* − V_blind > 1; 127 davon sind genaue Gleichstände und zählen nicht mit.

| Teilraster | Punkte | QMDP optimal | g > 0,1 | Median g | Mittel g | größter Verlust (Ertragspunkte) |
|---|---:|---:|---:|---:|---:|---:|
| alle | 64 229 | 30,0 % | 64,8 % | 0,445 | 0,504 | 524,2 |
| c < 45 | 39 632 | 48,7 % | 42,9 % | 0,015 | 0,196 | 74,8 |
| c > 45 | 24 597 | 0,0 % | 100,0 % | 1,000 | 1,000 | 524,2 |

„Optimal“ heißt hier: QMDP öffnet beim selben Vorsprung wie das Optimum. **QMDP öffnet in keinem Punkt später**, in 44 934 früher: in 41 403 Punkten ein Signal, in 3 401 zwei und in 130 drei Signale zu früh.

**Oberhalb von c = 45 hört QMDP nie:** Seine Schwelle für P(falsche Tür), (10 + c) / 110, liegt dann über ½. **Genau bei c = 45 ist es ein Gleichstand:** Hören, links und rechts öffnen sind für QMDP gleich viel wert, es wählt jedes zu einem Drittel (g = 0,506 für q = 0,7, 0,85 und 0,95).

Anteil der Preise unter 45, bei denen QMDP optimal ist:

| q | 0,6 | 0,7 | 0,8 | 0,85 | 0,9 | 0,95 | 0,99 |
|---|---:|---:|---:|---:|---:|---:|---:|
| QMDP optimal | 12,1 % | 29,6 % | 54,6 % | 67,5 % | 72,2 % | 92,2 % | 100,0 % |
| größtes g | 0,99 | 0,99 | 0,99 | 0,99 | 0,98 | 0,23 | 0,00 |

### PBVI: wie viele Punkte? (Tiger)

PBVI wählt seine Belief-Punkte durch Simulation aus. **30 Zufalls-Seeds sind keine 30 Stichproben:** Im Tiger ergeben sie nur 1 bis 7 verschiedene Punktmengen je Zelle, und gleiche Punktmengen geben gleiche Ergebnisse. Gezählt werden darum die Punktmengen mit g ≤ 0,01: „mit Vorausschau / Aktion des besten Vektors von allen verschiedenen Mengen (Zahl der Seeds von 30 mit Vorausschau / mit dem besten Vektor)“. Zwei Seed-Mengen zeigen, wie stark die Zählung schwankt.

Zufalls-Seeds 1 bis 30:

| Aufgabe | 3 Punkte | 4 Punkte | 5 Punkte | 7 Punkte | 10 Punkte | 20 Punkte |
|---|---|---|---|---|---|---|
| Tiger q = 0,7, c = 1 | 0 / 0 von 3 (0 / 0) | 0 / 0 von 4 (0 / 0) | 0 / 0 von 4 (0 / 0) | 1 / 0 von 5 (15 / 0) | 4 / 2 von 6 (28 / 18) | 7 / 7 von 7 (30 / 30) |
| Tiger q = 0,7, c = 10 | 0 / 0 von 3 (0 / 0) | 0 / 0 von 4 (0 / 0) | 1 / 0 von 4 (17 / 0) | 3 / 1 von 5 (27 / 15) | 6 / 4 von 6 (30 / 28) | 7 / 7 von 7 (30 / 30) |
| Tiger q = 0,85, c = 1 | 1 / 0 von 3 (17 / 0) | 0 / 0 von 4 (0 / 0) | 1 / 1 von 5 (15 / 15) | 3 / 3 von 5 (27 / 27) | 5 / 5 von 5 (30 / 30) | 5 / 5 von 5 (30 / 30) |
| Tiger q = 0,85, c = 10 | 1 / 0 von 3 (17 / 0) | 2 / 0 von 4 (23 / 0) | 3 / 1 von 5 (28 / 15) | 5 / 3 von 5 (30 / 27) | 5 / 5 von 5 (30 / 30) | 5 / 5 von 5 (30 / 30) |
| Tiger q = 0,95, c = 1 | 0 / 0 von 3 (0 / 0) | 2 / 2 von 4 (21 / 21) | 3 / 3 von 5 (28 / 28) | 5 / 5 von 5 (30 / 30) | 5 / 5 von 5 (30 / 30) | 1 / 1 von 1 (30 / 30) |
| Tiger q = 0,95, c = 10 | 1 / 1 von 3 (15 / 15) | 2 / 2 von 4 (21 / 21) | 3 / 3 von 5 (28 / 28) | 5 / 5 von 5 (30 / 30) | 5 / 5 von 5 (30 / 30) | 1 / 1 von 1 (30 / 30) |

Zufalls-Seeds 101 bis 130:

| Aufgabe | 3 Punkte | 4 Punkte | 5 Punkte | 7 Punkte | 10 Punkte | 20 Punkte |
|---|---|---|---|---|---|---|
| Tiger q = 0,7, c = 1 | 0 / 0 von 3 (0 / 0) | 0 / 0 von 4 (0 / 0) | 0 / 0 von 5 (0 / 0) | 1 / 0 von 5 (10 / 0) | 4 / 2 von 5 (29 / 22) | 6 / 6 von 6 (30 / 30) |
| Tiger q = 0,7, c = 10 | 0 / 0 von 3 (0 / 0) | 0 / 0 von 4 (0 / 0) | 1 / 0 von 5 (15 / 0) | 3 / 1 von 5 (28 / 10) | 4 / 4 von 5 (29 / 29) | 6 / 6 von 6 (30 / 30) |
| Tiger q = 0,85, c = 1 | 1 / 0 von 3 (19 / 0) | 0 / 0 von 4 (0 / 0) | 1 / 1 von 5 (14 / 14) | 3 / 3 von 5 (28 / 28) | 5 / 5 von 5 (30 / 30) | 4 / 4 von 4 (30 / 30) |
| Tiger q = 0,85, c = 10 | 1 / 0 von 3 (19 / 0) | 2 / 0 von 4 (25 / 0) | 3 / 1 von 5 (28 / 14) | 5 / 3 von 5 (30 / 28) | 5 / 5 von 5 (30 / 30) | 4 / 4 von 4 (30 / 30) |
| Tiger q = 0,95, c = 1 | 0 / 0 von 3 (0 / 0) | 2 / 2 von 4 (23 / 23) | 3 / 3 von 5 (27 / 27) | 5 / 5 von 5 (30 / 30) | 6 / 6 von 6 (30 / 30) | 1 / 1 von 1 (30 / 30) |
| Tiger q = 0,95, c = 10 | 1 / 1 von 3 (16 / 16) | 2 / 2 von 4 (23 / 23) | 3 / 3 von 5 (27 / 27) | 5 / 5 von 5 (30 / 30) | 6 / 6 von 6 (30 / 30) | 1 / 1 von 1 (30 / 30) |

**Vorsicht bei 3 Punkten:** Bei c = 1 haben manche 3-Punkte-Lösungen nur einen Vektor („immer hören“) und wählen mit Vorausschau an allen 2 001 geprüften Beliefs genau wie QMDP (q = 0,7: alle 3 Punktmengen; q = 0,85: 1 von 3). Ein gutes Ergebnis ist dort kein Verdienst der Punktmenge. Bei q = 0,85, c = 10 haben die 3-Punkte-Lösungen 5 Vektoren und weichen an 140 oder 433 von 2 001 Beliefs von QMDP ab (g = 0,00 bei 1 Menge, 0,35 bei den anderen 2; QMDP: 0,60).

### PBVI: wie viele Punkte? (Lagerroboter, q = 0,9)

Gang mit 4 Zellen und Ziel an der Wand. Optimum 34,06, ohne Sensor 17,73, QMDP 33,79 (g = 0,017).

| Punkte | Punktmengen (Seeds 1–30 / 101–130) | g ≤ 0,01, Seeds 1–30 | g ≤ 0,01, Seeds 101–130 | Seeds mit g > 1, Vorausschau / bester Vektor |
|---:|---|---|---|---|
| 5 | 24 / 21 | 7 von 24 (8 Seeds) | 7 von 21 (10 Seeds) | 6 / 22 und 7 / 20 |
| 10 | 30 / 30 | 14 von 30 (14 Seeds) | 23 von 30 (23 Seeds) | 1 / 16 und 0 / 7 |
| 20 | 30 / 30 | 25 von 30 (25 Seeds) | 29 von 30 (29 Seeds) | 0 / 5 und 0 / 1 |
| 50 | 30 / 30 | 30 von 30 (30 Seeds) | 30 von 30 (30 Seeds) | 0 / 0 und 0 / 0 |

Die Zahl der guten Punktmengen ist in beiden Ausführungen gleich; verschieden ist, wie schlecht die schlechten sind: größtes g bei 5 Punkten 2,34 mit Vorausschau und 3,31 mit dem besten Vektor. **Mit wenigen Punkten sind viele Punktmengen schlechter als QMDP** (bei 5 Punkten 17 von 24 und 14 von 21 Mengen). Die Bewertung rundet Beliefs auf ein Raster von 0,0001; nur für die Punktmengen mit g = 2,34 musste sie gröber runden (0,01).

### Lagerroboter: keine Aktion nur zum Nachsehen

Gang mit Zielzelle: abliefern bringt 10 (danach ein neuer Auftrag in zufälliger Zelle), an falscher Stelle abliefern kostet 30, ein Fahrschritt 1; Fahren gelingt mit 0,9. Ein Ortungssensor meldet „Stirnwand“ (Endzellen) oder „Regalgang“, richtig mit q.

| Gang | q | Optimum | ohne Sensor | QMDP | g |
|---|---:|---:|---:|---:|---:|
| 4 Zellen, Ziel an der Wand | 0,7 | 22,15 | 17,73 | 21,94 | 0,05 |
| 4 Zellen, Ziel an der Wand | 0,9 | 34,06 | 17,73 | 33,79 | 0,02 |
| 3 Zellen, Ziel in der Mitte | 0,7 | 8,03 | 4,16 | −6,45 | 3,74 |
| 3 Zellen, Ziel in der Mitte | 0,9 | 33,01 | 4,16 | 32,10 | 0,03 |

In diesem Gang mit Ziel an der Wand liegt g bei den gerechneten Güten ab q = 0,7 höchstens 0,093. Mit dem Ziel in der Mitte ist QMDP bei allen gerechneten Güten von q = 0,55 bis 0,75 schlechter als ohne Sensor (4,16). Bei q = 0,55 und 0,6 erreicht es −19,99 und −18,79; die Beobachtung ist dort höchstens einen Ertragspunkt wert, deshalb gibt es kein g. Bei q = 0,65, 0,7 und 0,75 ist g = 14,83, 3,74 und 1,27 (bei q = 0,65 ist die Beobachtung nur 1,35 Ertragspunkte wert, das Verhältnis wird deshalb groß). Im Gang mit 3 Zellen und Ziel in der Mitte meldet „Regalgang“ nur die Zielzelle: Der Sensor ist dort ein Zielmelder.

**Wo abgeliefert wird** (erwartete Zahlen in den ersten 200 Schritten, exakt weitergerechnet): Ziel in der Mitte, q = 0,7: QMDP liefert zu 16,9 % an der falschen Zelle ab, Belief-optimal zu 6,4 %. Ziel an der Wand: 4,6 % gegen 4,0 %. **Bei sehr schwachem Sensor verliert QMDP vor allem, weil es kaum abliefert:** Bei q = 0,6 (Mitte) kommt es in 200 Schritten im Mittel auf 9,6 Ablieferungen, Belief-optimal auf 44,7. Die wenigen treffen zudem häufiger die falsche Zelle (24,2 % gegen 12,4 %).

## Von Hand mitrechnen

Tiger, q = 0,85, c = 10. Nach einem Signal ist die vermeintlich sichere Tür mit x₁ = 3/20 = 0,15 doch die falsche, beim Vorsprung 2 mit x₂ = 9/298 ≈ 0,030; ein zweites Signal stimmt dem ersten mit 149/200 = 0,745 zu. QMDP nimmt an, ab dem nächsten Schritt sei alles bekannt, der Rest also 200, abgezinst 190:

| Lage | hören | sichere Tür öffnen |
|---|---:|---:|
| ohne Signal | −10 + 190 = 180 | 10 − 110 · 0,5 + 190 = 145 |
| nach einem Signal | 180 | 10 − 110 · 0,15 + 190 = 183,5 → **öffnen** |

Die Regel „nach einem Signal öffnen“ ist (−c + 0,95 · (10q − 100x₁)) / (1 − 0,95²) = −165,90 wert, die Regel „beim Vorsprung 2 öffnen“ (das Optimum) −114,48, immer hören −200. Also g = (−114,48 + 165,90) / 85,52 = 0,60.

## Grenzen

* Die Tiger-Aussagen gelten für diesen Tiger (Neustart nach dem Öffnen, +10/−100, symmetrisches Signal, Dauerbetrieb mit 0,95).
* QMDP wählt in diesem Tiger wie die Regel, die nur den nächsten Schritt sieht; das gilt nur, weil der Rest nach dem Öffnen nicht vom Zustand abhängt.
* „QMDP öffnet nie später“ ist für diesen Tiger bewiesen, nicht für andere Aufgaben.
* Die Zahl 45 ist hier die QMDP-Schwelle ((10 + c) / 110 = ½) und nicht der Preis, ab dem Hören gegen blindes Öffnen nichts mehr bringt. Alle Schwellen für c folgen aus +10 und −100.
* PBVI: Die Zahlen gelten für diese Punktauswahl (je Aktion einen Nachfolger simulieren, den entferntesten nehmen) und diese Zufallsquelle (SplitMix64). Andere Erweiterungsregeln geben andere Zahlen; wenige Punkte genügen nicht allgemein. Die PBVI-Wertschätzung ist eine untere Schranke für das Optimum, nicht der Ertrag der Politik.
* PBVI-Lauf: Start mit einem Vektor, der in jedem Zustand Rmin / (1 − 0,95) ist (Tiger: −2 000). Wäre der neue Vektor an einem Punkt schlechter, bleibt der alte. Abbruch, wenn die Werte an den Punkten um weniger als 1e-7 steigen (höchstens 2 000 Schritte). Meist bleibt je Punkt ein Vektor; sind zwei Aktionen gleich gut oder bleibt ein alter Vektor, sind es mehr.
* Die QMDP-Schranke (max_a b · Q_MDP(·, a)) liegt über dem Optimum; der Ertrag der QMDP-Politik liegt darunter.
* Lagerroboter: zwei Gangformen, eine Fehlablieferungsstrafe. Andere Gänge geben andere Zahlen.
* HSVI, SARSOP und Verfahren, die erst im Lauf planen, werden nur genannt, nicht gerechnet.

## Literatur

Nur Teile, Kurzfassungen oder aus dem Gedächtnis gekannt, vor Verwendung am Original prüfen: Pineau, Gordon, Thrun (2003), punktbasierte Wertiteration; Littman, Cassandra, Kaelbling (1995) zu QMDP; Cassandra, Kaelbling, Littman (1994) zum Tiger.

## Lokal starten

```
pip install -r requirements.txt
streamlit run app.py
```

## Tests und Neurechnen

```
pip install -r requirements-dev.txt
pytest tests/ -q
python pkb_vorrechnen.py alles
```

Die Suite hat 369 Tests (auf einem ausgelasteten Windows-Rechner rund 6 Minuten, ein Rechenfaden): Handzahlen als Brüche, die geschlossene Leiterformel gegen die Wertiteration des Kerns, eine Simulation gegen die weitergerechneten Ablieferungen, Schranken und verschachtelte Punktmengen, die Urteile an den Rändern, die App mit AppTest, die Zahlen dieser README gegen die Tabellen in `data/` und Stichproben der Tabellen neu gerechnet. `pkb_vorrechnen.py alles` erzeugt die Tabellen neu: Raster etwa 15 Sekunden, PBVI etwa 7 Minuten, Lagerroboter etwa 11 Minuten (gleicher Rechner). Die App selbst rechnet nur den Tiger live (nach dem ersten Aufbau etwa eine Sekunde je Änderung); PBVI und Lagerroboter liest sie aus den Tabellen.

## Aufbau

| Datei | Inhalt |
|---|---|
| `app.py` | Oberfläche |
| `pkb_leiter.py` | Tiger in geschlossener Form (Irrfahrt des Vorsprungs), unabhängig vom Kern |
| `pkb_rechnen.py`, `pkb_vorrechnen.py` | Rechnungen mit dem Kern und das Vorrechnen der Tabellen |
| `pkb_evaluation.py` | Urteile als reine Funktionen, Zahlenformate, Einlesen der Tabellen |
| `pkb_texte.py`, `pkb_plots.py`, `pkb_layout.py`, `pkb_presets.py`, `pkb_constants.py` | Texte, Bilder, Kopf, Beispiele und Permalink, Konstanten |
| `rw_pomdp.py`, `rw_rng.py` | gemeinsamer Rechenkern der Reihe (unveränderte Kopie) |
| `data/` | vorgerechnete Tabellen |
| `tests/` | Tests |

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
