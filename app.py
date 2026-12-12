import streamlit as st
from drogeria import generuj_towary, przyjecie, wydanie, wyszukaj_towary

st.set_page_config(page_title="Magazyn Drogerii", page_icon="🧴")
st.title("Magazyn Drogerii – Ewidencja Stanów")

# Inicjalizacja danych wyłącznie raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych (przyjęcie / wydanie)
st.subheader("Rejestracja ruchu magazynowego")
with st.form("formularz_ruchu", clear_on_submit=True):
    towar = st.text_input("Towar", placeholder="np. Szampon nawilżający 400 ml")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Przyjęto na stan: {towar.strip()} (+{int(ilosc)} szt.).")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano z magazynu: {towar.strip()} (-{int(ilosc)} szt.).")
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
    import pandas as pd
import streamlit as st
from magazyn import (
    DOKUMENTY_PRZYJECIA,
    DOKUMENTY_WYDANIA,
    METODY_PLATNOSCI,
    dopisz_dokument,
    generuj_towary,
    przyjecie,
    waliduj_dokument_i_platnosc,
    wydanie,
    wyszukaj_towary,
)

st.set_page_config(page_title="Magazyn Drogerii", page_icon="🧴")
st.title("Magazyn Drogerii – Ewidencja Stanów")

# Inicjalizacja danych wyłącznie raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "dokumenty" not in st.session_state:
    st.session_state["dokumenty"] = pd.DataFrame(
        columns=["dokument", "operacja", "towar", "ilosc", "platnosc"]
    )

# Wybór operacji i dokumentu poza st.form, aby lista dokumentów i płatności reagowała natychmiast
st.subheader("Rejestracja ruchu magazynowego")
operacja = st.radio(
    "Operacja",
    options=["Przyjęcie", "Wydanie"],
    horizontal=True,
)

if operacja == "Przyjęcie":
    dokument = st.selectbox("Dokument", options=list(DOKUMENTY_PRZYJECIA))
    platnosc = None
else:
    dokument = st.selectbox("Dokument", options=list(DOKUMENTY_WYDANIA))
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
        platnosc_zapis = waliduj_dokument_i_platnosc(operacja, dokument, platnosc)
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                operacja,
                dokument,
                platnosc_zapis,
                towar,
                int(ilosc),
            )
            st.success(
                f"Przyjęto na stan ({dokument}): {towar.strip()} (+{int(ilosc)} szt.)."
            )
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                operacja,
                dokument,
                platnosc_zapis,
                towar,
                int(ilosc),
            )
            st.success(
                f"Wydano ({dokument}, płatność: {platnosc_zapis}): "
                f"{towar.strip()} (-{int(ilosc)} szt.)."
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

# Historia dokumentów w bieżącej sesji (w pamięci, bez zapisu na dysk)
st.subheader("Dokumenty wystawione w tej sesji")
if st.session_state["dokumenty"].empty:
    st.caption("Brak zarejestrowanych dokumentów w bieżącej sesji.")
else:
    st.dataframe(st.session_state["dokumenty"], use_container_width=True, hide_index=True)
