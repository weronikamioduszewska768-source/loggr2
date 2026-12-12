import pandas as pd
import streamlit as st
from magazyn import (
    DOKUMENTY_PRZYJECIA,
    DOKUMENTY_WYDANIA,
    METODY_PLATNOSCI,
    OPERACJE,
    dopisz_dokument,
    generuj_towary,
    przyjecie,
    waliduj_dokument_i_platnosc,
    wydanie,
    wyszukaj_towary,
    zaplac,
)

st.set_page_config(page_title="Magazyn Drogerii", page_icon="🧴")

# Czarny motyw tła i głównych kontenerów
st.markdown(
    """
    <style>
        .stApp {
            background-color: #000000;
            color: #f5f5f5;
        }
        [data-testid="stHeader"] {
            background-color: #000000;
        }
        [data-testid="stForm"] {
            background-color: #0b0b0b;
            border: 1px solid #262626;
            border-radius: 10px;
            padding: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Magazyn Drogerii – Ewidencja Stanów")

# Inicjalizacja danych wyłącznie raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "dokumenty" not in st.session_state:
    st.session_state["dokumenty"] = pd.DataFrame(
        columns=["dokument", "operacja", "towar", "ilosc", "platnosc", "status"]
    )

# Wybór operacji, dokumentu oraz płatności poza st.form dla natychmiastowej reakcji UI
st.subheader("Rejestracja ruchu magazynowego i płatności")
operacja = st.radio(
    "Operacja",
    options=list(OPERACJE),
    horizontal=True,
)

if operacja == "Przyjęcie":
    dokument = st.selectbox("Dokument", options=list(DOKUMENTY_PRZYJECIA))
    platnosc = None
elif operacja == "Wydanie":
    dokument = st.selectbox("Dokument", options=list(DOKUMENTY_WYDANIA))
    platnosc = st.radio(
        "Metoda płatności",
        options=list(METODY_PLATNOSCI),
        horizontal=True,
    )
else:
    dokument = None
    platnosc = st.radio(
        "Metoda płatności",
        options=list(METODY_PLATNOSCI),
        horizontal=True,
    )

with st.form("formularz_ruchu", clear_on_submit=True):
    towar = st.text_input("Towar", placeholder="np. Szampon nawilżający 400 ml")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        dokument_zapis, platnosc_zapis = waliduj_dokument_i_platnosc(
            operacja, dokument, platnosc
        )

        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                operacja=operacja,
                dokument=dokument_zapis,
                platnosc=platnosc_zapis,
                nazwa=towar,
                n=int(ilosc),
                status="Przyjęto (WZ)",
            )
            st.success(
                f"Przyjęto na stan ({dokument_zapis}): {towar.strip()} (+{int(ilosc)} szt.)."
            )

        elif operacja == "Wydanie":
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                operacja=operacja,
                dokument=dokument_zapis,
                platnosc=platnosc_zapis,
                nazwa=towar,
                n=int(ilosc),
                status="Wydano",
            )
            st.success(
                f"Wydano ({dokument_zapis}, płatność: {platnosc_zapis}): "
                f"{towar.strip()} (-{int(ilosc)} szt.)."
            )

        else:
            st.session_state["dokumenty"] = zaplac(
                st.session_state["dokumenty"],
                nazwa=towar,
                n=int(ilosc),
                platnosc=platnosc_zapis,
            )
            st.success(
                f"Zarejestrowano płatność ({platnosc_zapis}) dla pozycji: "
                f"{towar.strip()} ({int(ilosc)} szt.)."
            )

    except ValueError as blad:
        st.error(str(blad))

# Dodatkowa funkcja: wyszukiwarka towarów
st.subheader("Aktualny stan magazynu")
fraza_szukana = st.text_input(
    "Wyszukiwarka towarów",
    placeholder="Wpisz fragment nazwy, np. krem, 400 ml, pasta...",
)

widok_towarow = wyszukaj_towary(st.session_state["towary"], fraza_szukana)

if widok_towarow.empty:
    st.info("Nie znaleziono towarów pasujących do wpisanej frazy.")
else:
    st.dataframe(widok_towarow, use_container_width=True, hide_index=True)

# Historia dokumentów i płatności w bieżącej sesji (w pamięci, bez zapisu na dysk)
st.subheader("Dokumenty i płatności w tej sesji")
if st.session_state["dokumenty"].empty:
    st.caption("Brak zarejestrowanych dokumentów w bieżącej sesji.")
else:
    st.dataframe(st.session_state["dokumenty"], use_container_width=True, hide_index=True)
