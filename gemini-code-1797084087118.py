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
    """Tworzy początkowy stan magazynu drogerii wraz z cenami jednostkowymi."""
    rng = random.Random(seed)
    produkty = [
        ("Szampon nawilżający 400 ml", 18.90),
        ("Żel pod prysznic cytrusowy 500 ml", 14.50),
        ("Krem do rąk regenerujący 75 ml", 12.00),
        ("Pasta do zębów miętowa 100 ml", 11.50),
        ("Płyn micelarny do demakijażu 400 ml", 22.00),
        ("Antyperspirant w kulce 50 ml", 13.90),
        ("Mydło w płynie antybakteryjne 300 ml", 9.90),
    ]
    dane = []
    for nazwa, cena_bazowa in produkty:
        liczba = rng.randint(5, 40)
        odchylenie = rng.uniform(-1.5, 2.0)
        cena = round(max(1.0, cena_bazowa + odchylenie), 2)
        dane.append({"nazwa": nazwa, "liczba": liczba, "cena": cena})

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    df["cena"] = df["cena"].astype("float64")
    return df


def pobierz_cene(df: pd.DataFrame, nazwa: str, cena_nowa: float | None = None) -> float:
    """Zwraca cenę istniejącego towaru z tabeli lub cenę podaną dla nowego towaru."""
    nazwa_czysta = nazwa.strip()
    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()
    if maska.any():
        idx = nowy_df.index[maska][0]
        return float(nowy_df.loc[idx, "cena"])
    if cena_nowa is None or cena_nowa <= 0:
        raise ValueError("Dla nowego towaru podaj cenę jednostkową większą od 0.")
    return round(float(cena_nowa), 2)


def oblicz_reszte(wartosc: float, platnosc: str, kwota_klienta: float) -> tuple[float, float]:
    """Oblicza wpłaconą kwotę i resztę do wydania przy płatności gotówką."""
    wartosc_zaokr = round(float(wartosc), 2)
    if platnosc != "Gotówka":
        return wartosc_zaokr, 0.0

    wplata = round(float(kwota_klienta), 2)
    if wplata < wartosc_zaokr:
        brakuje = round(wartosc_zaokr - wplata, 2)
        raise ValueError(
            f"Za mała kwota od klienta ({wplata:.2f} zł). "
            f"Do zapłaty: {wartosc_zaokr:.2f} zł (brakuje {brakuje:.2f} zł)."
        )
    reszta = round(wplata - wartosc_zaokr, 2)
    return wplata, reszta


def przyjecie(
    df: pd.DataFrame, nazwa: str, n: int, cena: float | None = None
) -> pd.DataFrame:
    """Zwiększa stan towaru lub dopisuje nowy wiersz wraz z ceną."""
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
        if cena is not None and cena > 0:
            nowy_df.loc[idx, "cena"] = round(float(cena), 2)
    else:
        if cena is None or cena <= 0:
            raise ValueError("Dla nowego towaru podaj cenę jednostkową większą od 0.")
        nowy_wiersz = pd.DataFrame(
            {
                "nazwa": [nazwa_czysta],
                "liczba": [int(n)],
                "cena": [round(float(cena), 2)],
            }
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_wiersz["cena"] = nowy_wiersz["cena"].astype("float64")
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
    cena_jedn: float,
    platnosc: str,
    wplacono: float,
    reszta: float,
    status: str,
) -> pd.DataFrame:
    """Dopisuje dokument lub płatność wraz z wartością i resztą do historii w pamięci."""
    cena_zaokraglona = round(float(cena_jedn), 2)
    wartosc = round(int(ilosc) * cena_zaokraglona, 2)
    wiersz = pd.DataFrame(
        {
            "dokument": [dokument],
            "operacja": [operacja],
            "towar": [towar.strip()],
            "ilosc": [int(ilosc)],
            "cena_jedn": [cena_zaokraglona],
            "wartosc": [wartosc],
            "platnosc": [platnosc],
            "wplacono": [round(float(wplacono), 2)],
            "reszta": [round(float(reszta), 2)],
            "status": [status],
        }
    )
    return pd.concat([dok_df, wiersz], ignore_index=True)


def zaplac(
    dok_df: pd.DataFrame,
    towary_df: pd.DataFrame,
    towar: str,
    ilosc: int,
    platnosc: str,
    kwota_klienta: float,
    cena_awaryjna: float | None = None,
) -> tuple[pd.DataFrame, float, float]:
    """Rejestruje płatność (Karta / Gotówka), wylicza resztę i oznacza faktury jako Opłacone."""
    nazwa_czysta = towar.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if ilosc <= 0:
        raise ValueError("Ilość musi być większa od zera.")

    nowy_dok = dok_df.copy()
    cena_jedn: float | None = None

    if not nowy_dok.empty:
        maska_faktury = (
            (nowy_dok["dokument"] == "Faktura")
            & (nowy_dok["towar"].str.lower() == nazwa_czysta.lower())
            & (nowy_dok["status"] != "Opłacona")
        )
        if maska_faktury.any():
            cena_jedn = float(nowy_dok.loc[maska_faktury, "cena_jedn"].iloc[0])

    if cena_jedn is None:
        maska_mag = towary_df["nazwa"].str.lower() == nazwa_czysta.lower()
        if maska_mag.any():
            idx = towary_df.index[maska_mag][0]
            cena_jedn = float(towary_df.loc[idx, "cena"])
        elif cena_awaryjna is not None and cena_awaryjna > 0:
            cena_jedn = round(float(cena_awaryjna), 2)
        else:
            raise ValueError(
                "Nie znaleziono ceny towaru. Podaj cenę jednostkową w formularzu."
            )

    wartosc = round(int(ilosc) * cena_jedn, 2)
    wplacono, reszta = oblicz_reszte(wartosc, platnosc, kwota_klienta)

    if not nowy_dok.empty:
        maska_faktury = (
            (nowy_dok["dokument"] == "Faktura")
            & (nowy_dok["towar"].str.lower() == nazwa_czysta.lower())
            & (nowy_dok["status"] != "Opłacona")
        )
        if maska_faktury.any():
            nowy_dok.loc[maska_faktury, "status"] = "Opłacona"

    zaktualizowany = dopisz_dokument(
        nowy_dok,
        dokument="Potwierdzenie zapłaty",
        operacja="Zapłać",
        towar=nazwa_czysta,
        ilosc=int(ilosc),
        cena_jedn=cena_jedn,
        platnosc=platnosc,
        wplacono=wplacono,
        reszta=reszta,
        status="Opłacona",
    )
    return zaktualizowany, wartosc, reszta


def wyszukaj_towary(df: pd.DataFrame, fraza: str) -> pd.DataFrame:
    """Filtruje tabelę po fragmencie nazwy i dodaje kolumnę wartosc."""
    f = fraza.strip()
    if not f:
        widok = df.copy()
    else:
        maska = df["nazwa"].str.contains(f, case=False, na=False, regex=False)
        widok = df.loc[maska].copy()

    widok["wartosc"] = (widok["liczba"] * widok["cena"]).round(2)
    return widok


st.title("Magazyn Drogerii – Ewidencja Stanów, Dokumentów i Cen")

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "dokumenty" not in st.session_state:
    st.session_state["dokumenty"] = pd.DataFrame(
        columns=[
            "dokument",
            "operacja",
            "towar",
            "ilosc",
            "cena_jedn",
            "wartosc",
            "platnosc",
            "wplacono",
            "reszta",
            "status",
        ]
    )

if "ostatnia_reszta" not in st.session_state:
    st.session_state["ostatnia_reszta"] = None

# Podsumowanie wartości magazynu i płatności
wartosc_magazynu = float(
    (st.session_state["towary"]["liczba"] * st.session_state["towary"]["cena"]).sum()
)
dok_df = st.session_state["dokumenty"]
suma_karta = (
    float(dok_df.loc[dok_df["platnosc"] == "Karta", "wartosc"].sum())
    if not dok_df.empty
    else 0.0
)
suma_gotowka = (
    float(dok_df.loc[dok_df["platnosc"] == "Gotówka", "wartosc"].sum())
    if not dok_df.empty
    else 0.0
)

k1, k2, k3 = st.columns(3)
k1.metric("Wartość magazynu", f"{wartosc_magazynu:.2f} zł")
k2.metric("Płatności kartą", f"{suma_karta:.2f} zł")
k3.metric("Płatności gotówką", f"{suma_gotowka:.2f} zł")

if st.session_state["ostatnia_reszta"] is not None:
    st.metric("Reszta do wydania (ostatnia gotówka)", f"{st.session_state['ostatnia_reszta']:.2f} zł")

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

    kwota_klienta = 50.0
    if platnosc == "Gotówka":
        kwota_klienta = st.number_input(
            "Kwota przekazana przez klienta (zł – np. 50.00)",
            min_value=0.0,
            step=1.0,
            value=50.0,
            format="%.2f",
        )

    cena_jedn_input = st.number_input(
        "Cena jednostkowa (zł – dla nowego towaru lub nadpisania przyjęcia)",
        min_value=0.0,
        step=0.5,
        value=0.0,
        format="%.2f",
    )
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    try:
        cena_podana = float(cena_jedn_input) if float(cena_jedn_input) > 0 else None

        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc), cena=cena_podana
            )
            cena_zapis = pobierz_cene(st.session_state["towary"], towar, cena_podana)
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                dokument=dokument,
                operacja=operacja,
                towar=towar,
                ilosc=int(ilosc),
                cena_jedn=cena_zapis,
                platnosc=platnosc,
                wplacono=0.0,
                reszta=0.0,
                status="Przyjęto (WZ)",
            )
            st.session_state["ostatnia_reszta"] = None
            st.success(
                f"Przyjęto ({dokument}): {towar.strip()} (+{int(ilosc)} szt., "
                f"{cena_zapis:.2f} zł/szt.)"
            )

        elif operacja == "Wydanie":
            cena_zapis = pobierz_cene(st.session_state["towary"], towar, cena_podana)
            wartosc_transakcji = round(int(ilosc) * cena_zapis, 2)
            wplacono, reszta = oblicz_reszte(
                wartosc_transakcji, platnosc, float(kwota_klienta)
            )
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.session_state["dokumenty"] = dopisz_dokument(
                st.session_state["dokumenty"],
                dokument=dokument,
                operacja=operacja,
                towar=towar,
                ilosc=int(ilosc),
                cena_jedn=cena_zapis,
                platnosc=platnosc,
                wplacono=wplacono,
                reszta=reszta,
                status="Wydano",
            )
            if platnosc == "Gotówka":
                st.session_state["ostatnia_reszta"] = reszta
                st.success(
                    f"Wydano ({dokument}, Gotówka): {towar.strip()} (-{int(ilosc)} szt.) | "
                    f"Do zapłaty: {wartosc_transakcji:.2f} zł | Wpłacono: {wplacono:.2f} zł | "
                    f"RESZTA DO WYDANIA: {reszta:.2f} zł"
                )
            else:
                st.session_state["ostatnia_reszta"] = None
                st.success(
                    f"Wydano ({dokument}, Karta): {towar.strip()} "
                    f"(-{int(ilosc)} szt., do zapłaty: {wartosc_transakcji:.2f} zł)"
                )

        else:
            nowy_dok, wartosc_transakcji, reszta = zaplac(
                st.session_state["dokumenty"],
                towary_df=st.session_state["towary"],
                towar=towar,
                ilosc=int(ilosc),
                platnosc=platnosc,
                kwota_klienta=float(kwota_klienta),
                cena_awaryjna=cena_podana,
            )
            st.session_state["dokumenty"] = nowy_dok
            if platnosc == "Gotówka":
                st.session_state["ostatnia_reszta"] = reszta
                st.success(
                    f"Opłacono (Gotówka): {towar.strip()} ({int(ilosc)} szt.) | "
                    f"Do zapłaty: {wartosc_transakcji:.2f} zł | Wpłacono: {float(kwota_klienta):.2f} zł | "
                    f"RESZTA DO WYDANIA: {reszta:.2f} zł"
                )
            else:
                st.session_state["ostatnia_reszta"] = None
                st.success(
                    f"Opłacono (Karta): {towar.strip()} ({int(ilosc)} szt., {wartosc_transakcji:.2f} zł)"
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
