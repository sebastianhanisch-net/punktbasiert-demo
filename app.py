"""Abkürzungen beim Entscheiden unter Unsicherheit: QMDP, Most-likely-State und PBVI - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Teil der Reihe „Teilbeobachtbare Entscheidungen“. Tiger und Lagerroboter: Was verliert, wer beim Entscheiden unter Unsicherheit abkürzt?

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen.
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import pkb_constants as C
import pkb_evaluation as E
import pkb_leiter as L
import pkb_plots as V
import pkb_rechnen as R
import pkb_texte as T
from pkb_layout import dunkles_design, kopf_css
from pkb_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Abkürzungen beim Entscheiden – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _tabellen():
    return {"pbvi": E.pbvi_zeilen(), "aufgaben": E.aufgaben(), "gang": E.gang(), "falsch": E.gang_falsch()}


@st.cache_data(show_spinner=False, max_entries=200)
def _einmal(q, c):
    return R.einmal_wie_qmdp(q, c)


@st.cache_data(show_spinner=False, max_entries=200)
def _verlustbild(q, c):
    return V.verlust_ueber_c(q, c, L.analyse(q, c))


TAB = _tabellen()

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🚪 " + C.APP_TITLE)
st.markdown(T.INTRO)

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(T.aufbau())

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    st.markdown("**Tiger** (Reiter 1 und 2)")
    c = st.slider("Preis des Hörens c", min_value=C.C_MIN, max_value=C.C_MAX, step=C.C_STUFE, key="c",
                  help="So viel kostet einmal Hören. Die richtige Tür bringt 10, die Tigertür kostet 100.")
    q = st.select_slider("Signalgüte q", options=list(C.Q_STUFEN), format_func=lambda v: E.zahl(v, 2), key="q",
                         help="Mit dieser Wahrscheinlichkeit nennt ein Signal die richtige Seite.")

a = L.analyse(float(q), int(c))

st.subheader("Was verliert, wer beim Entscheiden unter Unsicherheit abkürzt?")
art, satz = E.verdict_qmdp(a)
getattr(st, art)(satz)

tab1, tab2, tab3 = st.tabs(["1 · Wer öffnet wann?", "2 · Wann verliert QMDP?", "3 · PBVI: wie viele Punkte?"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    st.markdown(T.REITER1)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Belief-optimal", E.zahl(a["v"]), help="Ertrag des Optimums ab dem Start (Dauerbetrieb, abgezinst).")
    m2.metric("QMDP", E.zahl(a["v_qmdp"]), help="Ertrag der QMDP-Politik, exakt bewertet.")
    m3.metric("Most-likely-State", E.zahl(a["v_mls"]), help="Ertrag der Politik, die den wahrscheinlichsten Zustand für wahr nimmt.")
    m4.metric("Ohne Beobachtung", E.zahl(a["v_blind"]), help="Das Beste, wenn es keine Signale gäbe: immer hören oder immer öffnen.")
    st.plotly_chart(V.belief_streifen(float(q), a), width="stretch", key="bild_streifen", config={"displayModeBar": False})
    ab_qmdp = a["k_qmdp"]
    ab_opt = a["k_opt"]
    st.caption(
        (f"Das Optimum öffnet ab einem Vorsprung von {ab_opt}, " if ab_opt >= 0 else "Das Optimum öffnet hier nie, ")
        + (f"QMDP ab {ab_qmdp}." if a["gleich"] is None else f"QMDP sicher ab {ab_qmdp}; beim Vorsprung {a['gleich']} herrscht Gleichstand.")
    )
    st.info(E.satz_mls(a))
    zusatz = E.satz_einmal(_einmal(float(q), int(c)))
    if zusatz:
        st.markdown(zusatz)

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    st.markdown(T.REITER2)
    st.plotly_chart(_verlustbild(float(q), int(c)), width="stretch", key="bild_verlust", config={"displayModeBar": False})
    st.caption(T.reiter2_fuss())
    st.subheader(T.GANG_TITEL)
    st.markdown(T.gang_einleitung())
    st.plotly_chart(V.gang_linien(TAB["gang"]), width="stretch", key="bild_gang", config={"displayModeBar": False})
    st.markdown(T.gang_befund(TAB["gang"], TAB["falsch"]))

# --- Reiter 3 ---------------------------------------------------------------------------------------------------------------------------------
with tab3:
    st.markdown(T.REITER3)
    s1, s2 = st.columns(2)
    aufgabe = s1.selectbox("Aufgabe", list(C.AUFGABEN), format_func=C.AUFGABEN_NAMEN.get, key="aufgabe")
    ausfuehrung = s2.radio("Ausführung", list(C.AUSFUEHRUNGEN), format_func=C.AUSFUEHRUNG_NAMEN.get, key="ausfuehrung", horizontal=True)
    info = TAB["aufgaben"][aufgabe]
    art3, satz3 = E.verdict_pbvi(TAB["pbvi"], aufgabe, ausfuehrung)
    getattr(st, art3)(satz3)
    st.plotly_chart(V.pbvi_punkte(TAB["pbvi"], aufgabe, ausfuehrung, info["g_qmdp"]), width="stretch", key="bild_pbvi",
                    config={"displayModeBar": False})
    st.markdown("**Anteil der Punktmengen mit g ≤ 0,01** (in Klammern: Zahl der Zufalls-Seeds von 30), je Seed-Menge:")
    arten = ("vorausschau", "marke") if ausfuehrung == "beide" else (ausfuehrung,)
    zeilen = []
    for n in C.PUNKTZAHLEN[C.AUFGABEN[aufgabe]["art"]]:
        zeile = {"Punkte": str(n)}
        for artname in arten:
            for menge in C.SEEDMENGEN:
                gut, mengen, seeds, _ = E.zaehle(TAB["pbvi"], aufgabe, n, artname, menge)
                zeile[f"{C.AUSFUEHRUNG_NAMEN[artname]}, {C.SEEDMENGEN_NAMEN[menge]}"] = f"{gut} von {mengen} ({seeds})"
        zeilen.append(zeile)
    st.dataframe(zeilen, hide_index=True, width="stretch")
    st.caption(f"QMDP erreicht hier g = {E.zahl(info['g_qmdp'])}. " + T.reiter3_hinweis(TAB["pbvi"], aufgabe))
    st.markdown(T.PBVI_SATZ)

sync_query_params({"c": int(c), "q": float(q), "aufgabe": aufgabe, "ausfuehrung": ausfuehrung})

with st.expander("🔬 Fachteil: Handrechnung, Beweisskizze, Verfahren"):
    st.markdown(T.fachteil())

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.MATHE)

st.markdown(T.reihen_satz())

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
