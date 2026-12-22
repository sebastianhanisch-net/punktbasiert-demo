"""Die ganze App mit AppTest: jedes Beispiel, die Ränder der Regler, jede Aufgabe und Ausführung, Permalink und Kennzahlen."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrik(at, label):
    return next(m.value for m in at.metric if m.label == label)


def _meldungen(at):
    return [e.value for art in (at.success, at.info, at.warning) for e in art]


def _pruefe_kennzahlen(at, q, c):
    a = L.analyse(q, c)
    assert _metrik(at, "Belief-optimal") == E.zahl(a["v"])
    assert _metrik(at, "QMDP") == E.zahl(a["v_qmdp"])
    assert _metrik(at, "Most-likely-State") == E.zahl(a["v_mls"])
    assert _metrik(at, "Ohne Beobachtung") == E.zahl(a["v_blind"])
    assert E.verdict_qmdp(a)[1] in _meldungen(at)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_beispiele(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    _pruefe_kennzahlen(at, C.PRESETS[name]["q"], C.PRESETS[name]["c"])


@pytest.mark.parametrize("q", [C.Q_STUFEN[0], C.Q_STUFEN[-1]])
@pytest.mark.parametrize("c", [C.C_MIN, 44, 45, 46, C.C_MAX])
def test_raender_der_regler(q, c):
    at = _app(q=str(q), c=str(c))
    assert at.sidebar.slider(key="c").value == c
    assert at.sidebar.select_slider(key="q").value == q
    _pruefe_kennzahlen(at, q, c)


def test_regler_aendern():
    at = _app()
    at.sidebar.slider(key="c").set_value(1).run()
    assert not at.exception
    _pruefe_kennzahlen(at, C.DEFAULT_Q, 1)
    at.sidebar.select_slider(key="q").set_value(0.7).run()
    assert not at.exception
    _pruefe_kennzahlen(at, 0.7, 1)


@pytest.mark.parametrize("aufgabe", list(C.AUFGABEN))
@pytest.mark.parametrize("ausfuehrung", C.AUSFUEHRUNGEN)
def test_dritter_reiter(aufgabe, ausfuehrung):
    at = _app(a=aufgabe, x=ausfuehrung)
    assert at.selectbox(key="aufgabe").value == aufgabe
    assert at.radio(key="ausfuehrung").value == ausfuehrung
    assert E.verdict_pbvi(E.pbvi_zeilen(), aufgabe, ausfuehrung)[1] in _meldungen(at)
    tabelle = at.dataframe[0].value
    assert list(tabelle["Punkte"]) == [str(n) for n in C.PUNKTZAHLEN[C.AUFGABEN[aufgabe]["art"]]]
    assert len(tabelle.columns) == 1 + (4 if ausfuehrung == "beide" else 2)


def test_permalink_wird_eingerastet_und_unlesbares_ignoriert():
    at = _app(c="999", q="0.81", a="??", x="y")
    assert at.sidebar.slider(key="c").value == C.C_MAX
    assert at.sidebar.select_slider(key="q").value == 0.8
    assert at.selectbox(key="aufgabe").value == C.DEFAULT_AUFGABE
    assert at.radio(key="ausfuehrung").value == "beide"


def test_adresszeile_spiegelt_die_einstellungen():
    at = _app()
    at.sidebar.slider(key="c").set_value(7).run()
    assert at.query_params["c"] in ("7", ["7"])
    assert at.query_params["q"] in ("0.85", ["0.85"])
    assert at.query_params["a"] in (C.DEFAULT_AUFGABE, [C.DEFAULT_AUFGABE])


def test_drei_reiter_und_die_klapptexte():
    at = _app()
    assert [t.label for t in at.tabs] == ["1 · Wer öffnet wann?", "2 · Wann verliert QMDP?", "3 · PBVI: wie viele Punkte?"]
    labels = [e.label for e in at.expander]
    assert labels[0] == "So funktioniert die Demo"
    assert labels[-3:] == ["🔬 Fachteil: Handrechnung, Beweisskizze, Verfahren", "🚧 Wo die Annahmen enden", "📐 Mathematische Formulierung"]


def test_einmal_hinweis_nur_bei_gleicher_politik():
    assert any("Einmal-Regel" in m.value for m in _app().markdown)
    assert not any("Einmal-Regel" in m.value and "dieselbe Politik" in m.value for m in _app(c="1").markdown)


def test_hinweis_bei_gleichstand_in_der_unterschrift():
    at = _app(c="45")
    assert any("herrscht Gleichstand" in c.value for c in at.caption)
