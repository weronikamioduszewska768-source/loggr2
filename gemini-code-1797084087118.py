import random
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Magazyn Drogerii", page_icon="🧴")

# Czarny motyw tła i kontenerów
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


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu drogerii."""
    rng = random.Random(seed)
    produkty = [
        "Szampon nawilżający 400 ml",
        "Żel pod prysznic cytrusowy 500 ml",
        "Krem do rąk regenerujący 75 ml",
        "Pasta do zębów miętowa 100 ml",
        "Płyn micelarny do demakijażu 400 ml",
        "Antyperspirant w kulce 50 ml",
        "Mydło w płynie antybakteryjne 300 ml",
    ]
    df = pd.DataFrame(
        [{"nazwa": p, "liczba": rng.randint(5, 40)} for p in produkty]
    )
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan towaru lub dopisuje nowy wiersz."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()
    if maska.any():
        idx = nowy_df.index[maska][0]
        nowy_df.loc[idx, "liczba"] = int(nowy_df.loc[idx, "liczba"]) + int(n)
    else:
        nowy_wiersz = pd.DataFrame(
            {"nazwa": [nazwa_czysta], "liczba": [int(n)]}
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru. Przy stanie 0 towar zostaje w tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()
    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' w magazynie.")

    idx = nowy_df.index[maska][0]
    stan = int(nowy_df.loc[idx, "liczba"])
    if stan < n:
        raise ValueError(
            f"Za mało towaru '{nowy_df.loc[idx, 'nazwa']}' (jest {stan}, chcesz wydać {n})."
        )
    nowy_df.loc[idx, "liczba"] = stan - int(n)
    return nowy_df


def dopisz_dokument(
    dok_df: pd.DataFrame,
    dokument: str,
    operacja: str,
    towar: str,
    ilosc: int,
    platnosc: str,
    status: str,
) -> pd.DataFrame:
    """Dopisuje dokument lub płatność do historii w pamięci."""
    wiersz = pd.DataFrame(
        {
            "dokument": [dokument],
            "operacja": [operacja],
            "towar": [towar.strip()],
            "ilosc": [int(ilosc)],
            "platnosc": [platnosc],
            "status": [status],
        }
    )
    return pd.concat([dok_df, wiersz], ignore_index=True)


def zaplac(
    dok_df: pd.DataFrame, towar: str, ilosc: int, platnosc: str
) -> pd.DataFrame:
    """Rejestruje płatność (Karta / Gotówka) i oznacza faktury dla towaru jako Opłacone."""
    nazwa_czysta = towar.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if ilosc <= 0:
        raise ValueError("Ilość musi być większa od zera.")

    nowy_dok = dok_df.copy()
    if not nowy_dok.empty:
        maska = (
            (nowy_dok["dokument"] == "Faktura")
            & (nowy_dok["towar"].str.lower() == nazwa_czysta.lower())
            & (nowy_dok["status"] != "Opłacona")
        )
        if maska.any():
            nowy_dok.loc[maska, "status"] = "Opłacona"

    return dopisz_dokument(
        nowy_dok,
        dokument="Potwierdzenie zapłaty",
        operacja="Zapłać",
        towar=nazwa_czysta,
        ilosc=int(ilosc),
        platnosc=platnosc,
        status="Opłacona",
    )


def wyszukaj_towary(df: pd.DataFrame, fraza: str) -> pd.DataFrame:
    """Filtruje tabelę po fragmencie nazwy."""
    f = fraza.strip()
    if not f:
        return df.copy()
    maska = df["nazwa"].str.contains(f, case=False, na=False, regex=False)
    return df.loc[maska].copy()


st.title("Magazyn Drogerii – Ewidencja Stanów")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "dokumenty" not in st.session_state:
    st.session_state["dokumenty"] = pd.DataFrame(
        columns=["dokument", "operacja", "towar", "ilosc", "platnosc", "status"]
    )

st.subheader("Rejestracja operacji")
operacja = st.radio(
    "Operacja",
    options=["Przyjęcie", "Wydanie", "Zapłać"],
    horizontal=True,
)

if operacja == "Przyjęcie":
    dokument = st.selectbox("Dokument", options=["WZ"])
    platnosc = "—"
elif operacja == "Wydanie":
    dokument = st.selectbox("Dokument", options=["Faktura", "Paragon"])
    platnosc = st.radio("Płatność", options=["Karta", "Gotówka"], horizontal=True)
else:
    dokument = "Potwierdzenie zapłaty"
    platnosc = st.radio("Płatność", options=["Karta", "Gotówka"], horizontal=True)

with st.form("formularz_magazyn", clear_on_submit=True):
    towar = st.text_input("Towar", placeholder="np. Szampon nawilżający 400 ml")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                dokument=dokument,
                operacja=operacja,
                towar=towar,
                ilosc=int(ilosc),
                platnosc=platnosc,
                status="Przyjęto (WZ)",
            )
            st.success(f"Przyjęto ({dokument}): {towar.strip()} (+{int(ilosc)} szt.)")
        elif operacja == "Wydanie":
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                dokument=dokument,
                operacja=operacja,
                towar=towar,
                ilosc=int(ilosc),
                platnosc=platnosc,
                status="Wydano",
            )
            st.success(
                f"Wydano ({dokument}, {platnosc}): {towar.strip()} (-{int(ilosc)} szt.)"
            )
        else:
            st.session_state["dokumenty"] = zaplac(
                st.session_state["dokumenty"], towar, int(ilosc), platnosc
            )
            st.success(
                f"Opłacono ({platnosc}): {towar.strip()} ({int(ilosc)} szt.)"
            )
    except ValueError as err:
        st.error(str(err))

st.subheader("Stan magazynu")
fraza = st.text_input(
    "Wyszukiwarka towarów",
    placeholder="Wpisz fragment nazwy, np. krem, 400 ml, pasta...",
)
widok = wyszukaj_towary(st.session_state["towary"], fraza)

if widok.empty:
    st.info("Brak towarów pasujących do wyszukiwania.")
else:
    st.dataframe(widok, use_container_width=True, hide_index=True)

st.subheader("Dokumenty i płatności")
if st.session_state["dokumenty"].empty:
    st.caption("Brak dokumentów w tej sesji.")
else:
    st.dataframe(st.session_state["dokumenty"], use_container_width=True, hide_index=True)
