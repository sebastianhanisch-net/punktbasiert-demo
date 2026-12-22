"""Was man liest (App, README, Modultexte): keine absoluten Pfade, Reihenname und Geschwister, Kern unverändert."""

import hashlib
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import pkb_constants as C

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
DATEIEN = sorted([*ROOT.glob("*.py"), *ROOT.glob("*.md"), *ROOT.glob("*.txt"), *(ROOT / "data").glob("*.csv")])
PFAD = re.compile(r"[A-Za-z]:[\\/]{1,2}Users|/home/[a-z]|/Users/")

# Kopien aus dem gemeinsamen Kern der Reihe (SHA-256 mit LF-Zeilenenden).
KERN = {
    "rw_pomdp.py": "bdd1473d51c15749f284d1149ed7736d1fb8a92dfae4839bfb84b3eeeea3239e",
    "rw_rng.py": "76eb2bca74ed0acf557f780937f4f2bf8b07178ec9a36f6b27da0f28e8cdd186",
}


@pytest.mark.parametrize("datei", [p for p in DATEIEN if p.name not in KERN], ids=lambda p: p.name)
def test_keine_absoluten_pfade(datei):
    text = datei.read_text(encoding="utf-8")
    assert not PFAD.search(text), PFAD.search(text).group()


def _alle_texte(at):
    teile = []
    for art in ("markdown", "caption", "info", "warning", "success", "subheader", "title"):
        teile += [e.value for e in getattr(at, art)]
    teile += [e.label for e in at.expander] + [t.label for t in at.tabs] + [m.label + " " + (m.help or "") for m in at.metric]
    teile += [b.label + " " + (b.help or "") for b in at.button]
    teile += [str(at.dataframe[0].value)]
    return "\n".join(teile)


@pytest.mark.parametrize("query", [{}, {"c": "45", "q": "0.9", "a": "gang90"}, {"c": "60", "q": "0.55", "a": "t95c1", "x": "marke"}])
def test_texte_der_app(query):
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception
    text = _alle_texte(at)
    for wort in ("Stück", "Preset", "nan", "None"):
        assert not re.search(rf"\b{wort}\b", text), wort


def test_readme_nennt_die_reihe_und_die_sechs_geschwister():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in text
    for repo, titel in C.GESCHWISTER.items():
        assert f"[{titel}](https://github.com/sebastianhanisch-net/{repo})" in text, repo
    assert C.GITHUB in text and C.LIVE in text


def test_app_und_readme_haben_denselben_reihensatz():
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    satz = next(m.value for m in at.markdown if m.value.startswith("Teil der Reihe"))
    assert satz in (ROOT / "README.md").read_text(encoding="utf-8")
    for repo, titel in C.GESCHWISTER.items():
        assert f"[{titel}](https://github.com/sebastianhanisch-net/{repo})" in satz, repo


def test_kein_fester_port():
    config = (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")
    assert "port" not in config


@pytest.mark.parametrize("name", list(KERN))
def test_kerndateien_unveraendert(name):
    inhalt = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(inhalt).hexdigest() == KERN[name]
