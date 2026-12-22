"""Eigenschaften: Schranken, verschachtelte Punktmengen, "QMDP öffnet nie später", Gleichstände und Ränder."""

import numpy as np
import pytest

import pkb_constants as C
import pkb_leiter as L
import pkb_rechnen as R
import rw_pomdp as M

TIGER_ZELLEN = [(q, c) for q in (0.7, 0.85, 0.95) for c in (1.0, 10.0)]


@pytest.mark.parametrize("q,c", TIGER_ZELLEN)
def test_pbvi_schaetzung_unter_optimum_und_optimum_unter_qmdp_schranke(q, c):
    P = M.tiger(q, c)
    loesung = M.loese(P)
    x = np.linspace(0, 1, 101)
    B = np.stack([1 - x, x], 1)
    stern = (B @ loesung.G.T).max(1)
    schranke = (B @ M.mdp_q(P)).max(1)
    assert np.all(stern <= schranke + 2e-4)
    for n in (3, 5, 10):
        for seed in (1, 2, 101):
            pb = M.pbvi(P, M.pbvi_punkte(P, n, seed=seed))
            assert pb.ok
            assert np.all((B @ pb.G.T).max(1) <= stern + 2e-4)


def test_schranken_auch_im_gang():
    P = M.gang(q=0.9)
    loesung = M.loese(P)
    B = M.gitter_punkte(4, 6)
    stern = (B @ loesung.G.T).max(1)
    pb = M.pbvi(P, M.pbvi_punkte(P, 20, seed=1))
    assert np.all((B @ pb.G.T).max(1) <= stern + 2e-4)
    assert np.all(stern <= (B @ M.mdp_q(P)).max(1) + 2e-4)


@pytest.mark.parametrize("q,c", TIGER_ZELLEN)
def test_punktmengen_sind_verschachtelt(q, c):
    P = M.tiger(q, c)
    for seed in (1, 7, 101):
        lang = M.pbvi_punkte(P, 20, seed=seed)
        for n in (3, 4, 5, 7, 10):
            kurz = M.pbvi_punkte(P, n, seed=seed)
            assert np.allclose(kurz, lang[: len(kurz)])


@pytest.mark.parametrize("schritte", [1, 2, 5])
def test_backup_formel_der_app_ist_der_schritt_des_kerns(schritte):
    """Die Formel aus "Mathematische Formulierung", hier eigenständig gerechnet: alpha_a = R + gamma * Summe M alpha_{a,o}, dann das beste a."""
    P = M.tiger(0.85, 10)
    B = M.pbvi_punkte(P, 5, seed=1)
    davor = M.pbvi(P, B, max_schritte=schritte - 1).G if schritte > 1 else np.full((1, P.S), P.R.min() / (1 - L.GAMMA))
    danach = M.pbvi(P, B, max_schritte=schritte).G
    for b in B:
        kandidaten = []
        for a in range(P.A):
            alpha = P.R[:, a].astype(float)
            for o in range(P.O):
                projiziert = davor @ P.M[a, o].T                      # M_{a,o} alpha je Vektor
                werte = projiziert @ b
                alpha = alpha + L.GAMMA * projiziert[werte >= werte.max() - 1e-10].mean(axis=0)
            kandidaten.append(alpha)
        neu = max(float(b @ alpha) for alpha in kandidaten)
        alt = float((davor @ b).max())
        assert float((danach @ b).max()) == pytest.approx(max(neu, alt), abs=1e-7)      # ein schlechterer neuer Vektor ersetzt den alten nicht


def test_gleiche_punktmenge_gibt_gleiches_ergebnis():
    P = M.tiger(0.85, 10)
    mengen = {}
    for seed in range(1, 31):
        pts = M.pbvi_punkte(P, 5, seed=seed)
        mengen.setdefault(R.punkt_schluessel(pts), []).append(pts)
    assert 1 < len(mengen) < 30
    v = M.loese(P).wert()
    vb = M.wert_blind(P)
    for gleiche in mengen.values():
        werte = [R.pbvi_zelle(P, pts, v, vb)[1] for pts in gleiche[:2]]
        assert np.allclose(werte[0], werte[-1], atol=1e-9)


def test_qmdp_oeffnet_nie_spaeter_als_das_optimum():
    for q in np.round(np.linspace(0.55, 0.99, 23), 3):
        cs = np.arange(0.0, 90.0, 0.5)
        k, _ = L.optimum(float(q), cs)
        for i, c in enumerate(cs):
            _, k_q, _ = L.qmdp_offen(float(q), float(c))
            assert k_q <= k[i] or k[i] < 0, (q, c, k_q, k[i])


def test_hoert_qmdp_hoert_auch_das_optimum_an_allen_beliefs():
    """Die Beweisskizze an den Lösungen des Kerns: Wo QMDP sicher hört, hört auch Belief-optimal."""
    for q, c in ((0.6, 3.0), (0.85, 10.0), (0.9, 30.0), (0.75, 20.0)):
        P = M.tiger(q, c)
        x = np.linspace(0.001, 0.999, 999)
        B = np.stack([1 - x, x], 1)
        qm = M.pol_qmdp(P)(B)[:, 0]
        opt = M.loese(P).politik(B)[:, 0]
        assert np.all(opt[qm >= 1.0 - 1e-9] > 0)


@pytest.mark.parametrize("q", C.Q_STUFEN)
def test_oberhalb_von_45_hoert_qmdp_nie(q):
    for c in (45.5, 46, 60):
        offen, k, gleich = L.qmdp_offen(q, c)
        assert (offen, k, gleich) == ([1.0], 0, None)
        assert L.analyse(q, c)["v_qmdp"] == pytest.approx(-900.0)


@pytest.mark.parametrize("q", C.Q_STUFEN)
def test_bei_45_ein_drittel(q):
    offen, k, gleich = L.qmdp_offen(q, 45)
    assert gleich == 0 and k == 1 and offen[0] == pytest.approx(2 / 3)
    P = M.tiger(q, 45)
    assert np.allclose(M.pol_qmdp(P)(np.array([[0.5, 0.5]])), 1 / 3)


@pytest.mark.parametrize("q", (0.7, 0.85, 0.95))
def test_gleichstand_bei_45_gibt_den_anteil_506(q):
    assert L.analyse(q, 45)["g_qmdp"] == pytest.approx(0.506, abs=2e-3)


def test_reglergitter_kennt_nur_klare_gleichstaende_und_klare_entscheidungen():
    """Auf keinem Reglerpunkt liegt "Hören minus Öffnen" in der unklaren Zone zwischen Gleichstand und deutlichem Unterschied."""
    gleich = []
    for q in C.Q_STUFEN:
        b, _ = L.leiter(q, 40)
        for c in range(C.C_MIN, C.C_MAX + 1):
            _, k, t = L.qmdp_offen(q, c)
            d = np.abs(110 * (1 - b[: k + 1]) - 10 - c)
            assert np.all((d < 1e-9) | (d > 1e-4)), (q, c, d.min())
            if t is not None:
                gleich.append((q, c))
    assert (0.75, 1) in gleich and (0.9, 1) in gleich
    assert sum(1 for _, c in gleich if c == 45) == len(C.Q_STUFEN)


def test_blind_und_wert_der_beobachtung_nie_negativ():
    for q in C.Q_STUFEN:
        for c in range(C.C_MIN, C.C_MAX + 1, 5):
            a = L.analyse(q, c)
            assert a["d"] >= -1e-9
            assert a["v_qmdp"] <= a["v"] + 1e-9
            assert a["v_mls"] <= a["v"] + 1e-9


def test_stuecke_der_verlustkurve_decken_den_ganzen_preisbereich():
    for q in (0.55, 0.75, 0.95):
        teile = L.stuecke(q, 0, 60)
        cs = np.concatenate([t[0] for t in teile])
        assert np.array_equal(cs, np.linspace(0, 60, 601))
        for preise, g in teile:
            for preis, wert in zip(preise[::37], g[::37]):
                soll = L.analyse(q, round(float(preis), 1))["g_qmdp"]
                assert (np.isnan(wert) and np.isnan(soll)) or wert == pytest.approx(soll, abs=1e-6)
