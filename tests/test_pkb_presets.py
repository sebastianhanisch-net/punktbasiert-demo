"""Permalink (Einrasten, Unlesbares) und die Beispiele samt dem, was ihre Hilfetexte behaupten."""

import pytest

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L
import pkb_presets as P


@pytest.mark.parametrize("text,soll", [("10", 10), ("10.4", 10), ("-3", 0), ("1000", 60), ("45", 45)])
def test_preis_wird_begrenzt(text, soll):
    assert P.SETTING_SPECS["c"].caster(text) == soll


@pytest.mark.parametrize("text,soll", [("0.85", 0.85), ("0.83", 0.85), ("0.1", 0.55), ("2", 0.95), ("0.575", 0.55)])
def test_guete_rastet_ein(text, soll):
    assert P.SETTING_SPECS["q"].caster(text) == soll


@pytest.mark.parametrize("key,text", [("c", "viel"), ("c", "nan"), ("c", "inf"), ("q", ""), ("q", "nan"), ("aufgabe", "x"), ("ausfuehrung", "y")])
def test_unlesbares_wird_abgelehnt(key, text):
    with pytest.raises(ValueError):
        P.SETTING_SPECS[key].caster(text)


def test_url_namen_sind_eindeutig():
    namen = [s.url_param for s in P.SETTING_SPECS.values()]
    assert len(namen) == len(set(namen))


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_beispiele_sind_gueltig_und_haben_eine_hilfe(name):
    pr = C.PRESETS[name]
    assert C.C_MIN <= pr["c"] <= C.C_MAX and pr["q"] in C.Q_STUFEN
    assert C.PRESET_HELP[name]


def test_erstes_beispiel_ist_der_standard():
    assert next(iter(C.PRESETS.values())) == {"c": C.DEFAULT_C, "q": C.DEFAULT_Q}


# Was die Hilfetexte behaupten: (Urteil, Vorsprung Optimum, Vorsprung QMDP)
BEHAUPTUNG = {
    "Ein Signal zu früh": ("frueh", 2, 1),
    "QMDP trifft das Optimum": ("optimal", 2, 2),
    "Schwacher Sensor": ("frueh", None, None),
    "Genauer Gleichstand": ("gleichstand", None, None),
    "Hören wird QMDP zu teuer": ("nie", None, 0),
}


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_hilfetext_stimmt(name):
    fall, k_opt, k_q = BEHAUPTUNG[name]
    a = L.analyse(C.PRESETS[name]["q"], C.PRESETS[name]["c"])
    assert E.fall(a) == fall
    if k_opt is not None:
        assert a["k_opt"] == k_opt
    if k_q is not None:
        assert a["k_qmdp"] == k_q
    if name == "Schwacher Sensor":
        assert a["k_opt"] - a["k_qmdp"] == 1
    if name == "Genauer Gleichstand":
        assert a["gleich"] == 0
