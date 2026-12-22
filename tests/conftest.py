"""Gemeinsames: BLAS auf einen Thread, Projektordner in den Suchpfad, Marke für lange Tests."""

import os
import sys
from pathlib import Path

import pytest

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def pytest_configure(config):
    config.addinivalue_line("markers", "slow: rechnet länger (Stichproben der vorgerechneten Tabellen)")


@pytest.fixture(scope="session")
def mitte_schwach():
    """Gang mit Ziel in der Mitte, q = 0,7: Die exakte Lösung dauert, deshalb nur einmal je Lauf."""
    import pkb_rechnen as R

    P = R.gang_modell("mitte", 0.7)
    return P, R.loese_aufgabe(P)
