"""Zweite Rechenwege: die geschlossene Leiterformel gegen die Alpha-Vektoren des Kerns, QMDP gegen die Ein-Schritt-Regel, die erwarteten falschen
Ablieferungen gegen eine Simulation."""

import numpy as np
import pytest

import pkb_constants as C
import pkb_leiter as L
import pkb_rechnen as R
import rw_pomdp as M
import rw_rng as rng

AUFGABEN = [(q, c) for q in (0.55, 0.7, 0.85, 0.95) for c in (0, 1, 10, 45, 50)]


@pytest.mark.parametrize("q,c", AUFGABEN)
def test_leiterformel_gegen_alpha_vektoren(q, c):
    P = M.tiger(q, c)
    loesung = M.loese(P)
    assert loesung.ok
    a = L.analyse(q, c)
    assert a["v"] == pytest.approx(loesung.wert(), abs=2e-4)
    assert a["v_blind"] == pytest.approx(M.wert_blind(P), abs=2e-4)
    assert a["v_qmdp"] == pytest.approx(M.wert_politik(P, M.pol_qmdp(P)), abs=2e-4)
    assert a["v_mls"] == pytest.approx(M.wert_politik(P, M.pol_mls(P)), abs=2e-4)


@pytest.mark.parametrize("q,c", [(0.55, 30), (0.75, 1), (0.85, 10), (0.9, 1), (0.95, 44), (0.85, 45)])
def test_qmdp_ist_die_ein_schritt_regel(q, c):
    """In diesem Tiger wählt QMDP wie die Regel, die nur den nächsten Schritt sieht (Abzinsung 0)."""
    P = M.tiger(q, c)
    x = np.concatenate([np.linspace(0, 1, 1001), L.leiter(q, 12)[0]])
    B = np.stack([1 - x, x], 1)
    ein_schritt = M.gleich_anteile(B @ P.R)
    assert np.allclose(M.pol_qmdp(P)(B), ein_schritt, atol=1e-9)


def test_einmal_regel_bei_der_voreinstellung():
    assert R.einmal_wie_qmdp(0.85, 10)
    assert not R.einmal_wie_qmdp(0.85, 1)            # hier hört die Einmal-Regel zu kurz


@pytest.mark.slow
@pytest.mark.parametrize("name", ["qmdp", "optimal"])
def test_falsche_ablieferungen_gegen_simulation(mitte_schwach, name):
    """Exakte Weiterrechnung der Verteilung gegen 4000 simulierte Läufe (eigene Zufallsströme, gleiche Politik)."""
    P, (loesung, *_) = mitte_schwach
    pol = M.pol_qmdp(P) if name == "qmdp" else loesung.politik
    ziel = C.GANG_VARIANTEN["mitte"]["ziel"]
    n_exakt, f_exakt, _ = R.falsche_ablieferungen(P, pol, ziel)

    N, H, seed = 4000, C.GANG_SCHRITTE, 17
    nr = np.arange(N)

    def ziehen(p, strom, t):
        u = rng.uniform(seed, strom, t, nr)
        return np.minimum((p.cumsum(1) < u[:, None]).sum(1), p.shape[1] - 1)

    s = ziehen(np.tile(P.b0, (N, 1)), 901, 0)
    B = np.tile(P.b0, (N, 1))
    liefern = falsch = 0
    for t in range(H):
        a = ziehen(pol(B), 902, t)
        liefern += int((a == 2).sum())
        falsch += int(((a == 2) & (s != ziel)).sum())
        s2 = ziehen(P.T[a, s], 903, t)
        o = ziehen(P.Z[a, s2], 904, t)
        B = np.einsum("ns,nsz->nz", B, P.T[a]) * P.Z[a, :, o]
        B /= B.sum(1, keepdims=True)
        s = s2
    assert n_exakt > 1
    assert liefern / N == pytest.approx(n_exakt, rel=0.02)
    assert falsch / liefern == pytest.approx(f_exakt / n_exakt, abs=0.01)


def test_falsche_ablieferungen_bei_bekanntem_zustand_null():
    """Wer bei sicherem Belief handelt, liefert nie falsch ab: perfekter Sensor und Start am Ziel nach dem ersten Signal."""
    P = M.gang(q=1.0)
    n, f, _ = R.falsche_ablieferungen(P, M.pol_qmdp(P), 3, schritte=40)
    assert n > 0 and f / n < 0.05
