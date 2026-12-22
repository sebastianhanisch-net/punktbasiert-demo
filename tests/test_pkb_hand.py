"""Die Mini-Instanz von Hand (q = 0,85, Hören kostet 10), mit Brüchen nachgerechnet. Kein Code der Demo geht in die Erwartungswerte ein."""

from fractions import Fraction as F

import pytest

import pkb_leiter as L

q = F(17, 20)
c = F(10)
g = F(19, 20)

x1 = 1 - q                                              # P(falsche Tür) beim Vorsprung 1
x2 = (1 - q) ** 2 / (q ** 2 + (1 - q) ** 2)             # beim Vorsprung 2
p1 = q * (1 - x1) + (1 - q) * x1                        # P(zweites Signal stimmt zu)


def _wert_ab_vorsprung_1():
    """V0 = -c + g V1, V1 = 10 q - 100 x1 + g V0."""
    return (-c + g * (10 * q - 100 * x1)) / (1 - g ** 2)


def _wert_ab_vorsprung_2():
    """V0 = -c + g V1; V1 = -c + g (p1 V2 + (1 - p1) V0); V2 = 10 (1 - x2) - 100 x2 + g V0 — nach V0 aufgelöst."""
    r2 = 10 * (1 - x2) - 100 * x2
    zaehler = -c + g * (-c + g * p1 * r2)
    nenner = 1 - g ** 2 * ((g * p1) + (1 - p1))
    return zaehler / nenner


def test_die_wahrscheinlichkeiten_als_brueche():
    assert x1 == F(3, 20)
    assert x2 == F(9, 298)
    assert p1 == F(149, 200)
    b, p = L.leiter(0.85, 2)
    assert 1 - b[1] == pytest.approx(float(x1), abs=1e-12)
    assert 1 - b[2] == pytest.approx(float(x2), abs=1e-12)
    assert p[1] == pytest.approx(float(p1), abs=1e-12)


def test_qmdp_tabelle():
    rest = g * 10 / (1 - g)                             # bekannter Zustand: jeder Schritt 10, abgezinst
    assert rest == 190
    hoeren = -c + rest
    ohne_signal = F(10) - 110 * F(1, 2) + rest
    nach_einem = 10 - 110 * x1 + rest
    assert (hoeren, ohne_signal, nach_einem) == (180, 145, F(367, 2))
    offen, k, gleich = L.qmdp_offen(0.85, 10)
    assert (offen, k, gleich) == ([0.0, 1.0], 1, None)


def test_die_drei_ertraege_und_der_anteil():
    v_qmdp = _wert_ab_vorsprung_1()
    v_opt = _wert_ab_vorsprung_2()
    v_blind = -c / (1 - g)
    assert float(v_qmdp) == pytest.approx(-165.8974359, abs=1e-6)
    assert float(v_opt) == pytest.approx(-114.48, abs=5e-3)
    assert v_blind == -200
    anteil = (v_opt - v_qmdp) / (v_opt - v_blind)
    assert float(anteil) == pytest.approx(0.601, abs=1e-3)
    a = L.analyse(0.85, 10)
    assert a["v_qmdp"] == pytest.approx(float(v_qmdp), rel=1e-9)
    assert a["v"] == pytest.approx(float(v_opt), rel=1e-9)
    assert a["v_blind"] == pytest.approx(-200.0)
    assert a["g_qmdp"] == pytest.approx(float(anteil), rel=1e-9)
    assert (a["k_opt"], a["k_qmdp"]) == (2, 1)


def test_schwelle_der_qmdp_regel():
    """QMDP öffnet, sobald P(falsch) unter (10 + c) / 110 liegt: bei c = 10 also unter 2/11."""
    assert F(10 + 10, 110) == F(2, 11)
    assert x1 < F(2, 11) < F(1, 2)
    for preis in (0, 1, 10, 30, 44, 46, 60):
        offen, k, _ = L.qmdp_offen(0.85, preis)
        b, _ = L.leiter(0.85, 30)
        erster = next(n for n in range(30) if 1 - b[n] < (10 + preis) / 110)
        assert k == erster and offen[-1] == 1.0 and all(o == 0.0 for o in offen[:-1])


def test_mls_und_blind():
    assert L.wert_mls() == pytest.approx(-900.0)
    assert L.wert_blind(0) == 0
    assert L.wert_blind(1) == pytest.approx(-20.0)
    assert L.wert_blind(45) == pytest.approx(-900.0)
    assert L.wert_blind(60) == pytest.approx(-900.0)
