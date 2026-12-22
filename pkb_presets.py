"""Permalink (Begrenzen, Einrasten) und Schnellstart. Ein Schnellstart-Beispiel setzt Hörpreis und Signalgüte; die beiden Auswahlfelder des
dritten Reiters gehören nicht dazu."""

import math
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import pkb_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float | None = None
    hi: float | None = None


def _aus(werte):
    def cast(value):
        if value in werte:
            return value
        raise ValueError(value)
    return cast


def _preis(value):
    """Ganzzahliger Preis im Reglerbereich; außerhalb wird abgeschnitten."""
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return int(min(max(round(x), C.C_MIN), C.C_MAX))


def _guete(value):
    """Auf den nächsten Reglerwert einrasten (kleinerer Wert bei Gleichstand)."""
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return min(C.Q_STUFEN, key=lambda w: (abs(w - x), w))


SETTING_SPECS = {
    "c": SettingSpec("c", _preis, C.DEFAULT_C, C.C_MIN, C.C_MAX),
    "q": SettingSpec("q", _guete, C.DEFAULT_Q, C.Q_STUFEN[0], C.Q_STUFEN[-1]),
    "aufgabe": SettingSpec("a", _aus(tuple(C.AUFGABEN)), C.DEFAULT_AUFGABE),
    "ausfuehrung": SettingSpec("x", _aus(C.AUSFUEHRUNGEN), C.AUSFUEHRUNGEN[0]),
}
PRESET_KEYS = {"c": "c", "q": "q"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, eingerastet; Unlesbares wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                st.session_state[state_key] = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def preset_wert(preset, state_key):
    return preset.get(state_key, SETTING_SPECS[state_key].default)


def apply_preset(name):
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = preset_wert(C.PRESETS[name], key)


def aktives_preset():
    """Name des Beispiels, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(sk, SETTING_SPECS[sk].default) == preset_wert(preset, k) for k, sk in PRESET_KEYS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
