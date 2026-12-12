import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu drogerii na podstawie ziarna losowości."""
    rng = random.Random(seed)

    # 7 przykładowych artykułów drogeryjnych
    produkty = [
        "Szampon nawilżający 400 ml",
        "Żel pod prysznic cytrusowy 500 ml",
        "Krem do rąk regenerujący 75 ml",
        "Pasta do zębów miętowa 100 ml",
        "Płyn micelarny do demakijażu 400 ml",
        "Antyperspirant w kulce 50 ml",
        "Mydło w płynie antybakteryjne 300 ml",
    ]

    dane = [
        {"nazwa": produkt, "liczba": rng.randint(5, 40)}
        for produkt in produkty
    ]

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan wskazanego towaru o n sztuk lub dodaje nowy towar do tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk przyjęcia musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Aktualizacja stanu istniejącego towaru (bez przypisań łańcuchowych)
        indeks = nowy_df.index[maska][0]
        aktualny_stan = int(nowy_df.loc[indeks, "liczba"])
        nowy_df.loc[indeks, "liczba"] = aktualny_stan + int(n)
    else:
        # Dodanie nowego wiersza za pomocą pd.concat
        nowy_wiersz = pd.DataFrame(
            {"nazwa": [nazwa_czysta], "liczba": [int(n)]}
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan wskazanego towaru o n sztuk. Przy stanie 0 towar zostaje w tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk wydania musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' w kartotece magazynu.")

    indeks = nowy_df.index[maska][0]
    aktualny_stan = int(nowy_df.loc[indeks, "liczba"])

    if aktualny_stan < n:
        raise ValueError(
            f"Niewystarczający zapas towaru '{nowy_df.loc[indeks, 'nazwa']}' "
            f"(dostępne: {aktualny_stan} szt., żądano: {n} szt.)."
        )

    nowy_df.loc[indeks, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def wyszukaj_towary(df: pd.DataFrame, fraza: str) -> pd.DataFrame:
    """Zwraca kopię tabeli przefiltrowaną po fragmencie nazwy (bez rozróżniania wielkości liter)."""
    fraza_czysta = fraza.strip()
    if not fraza_czysta:
        return df.copy()

    maska = df["nazwa"].str.contains(fraza_czysta, case=False, na=False, regex=False)
    return df.loc[maska].copy()
    import random
import pandas as pd

DOKUMENTY_PRZYJECIA = ("WZ",)
DOKUMENTY_WYDANIA = ("Faktura", "Paragon")
METODY_PLATNOSCI = ("Karta", "Gotówka")


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu drogerii na podstawie ziarna losowości."""
    rng = random.Random(seed)

    # 7 przykładowych artykułów drogeryjnych
    produkty = [
        "Szampon nawilżający 400 ml",
        "Żel pod prysznic cytrusowy 500 ml",
        "Krem do rąk regenerujący 75 ml",
        "Pasta do zębów miętowa 100 ml",
        "Płyn micelarny do demakijażu 400 ml",
        "Antyperspirant w kulce 50 ml",
        "Mydło w płynie antybakteryjne 300 ml",
    ]

    dane = [
        {"nazwa": produkt, "liczba": rng.randint(5, 40)}
        for produkt in produkty
    ]

    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def waliduj_dokument_i_platnosc(
    operacja: str, dokument: str, platnosc: str | None
) -> str:
    """Sprawdza zgodność dokumentu z operacją oraz poprawność metody płatności."""
    if operacja == "Przyjęcie":
        if dokument not in DOKUMENTY_PRZYJECIA:
            raise ValueError("Dla operacji Przyjęcie dozwolony dokument to wyłącznie WZ.")
        return "—"

    if operacja == "Wydanie":
        if dokument not in DOKUMENTY_WYDANIA:
            raise ValueError(
                "Dla operacji Wydanie wybierz dokument: Faktura lub Paragon."
            )
        if platnosc not in METODY_PLATNOSCI:
            raise ValueError(
                "Dla dokumentów Faktura i Paragon wybierz płatność: Karta lub Gotówka."
            )
        return platnosc

    raise ValueError("Nieznany typ operacji magazynowej.")


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan wskazanego towaru o n sztuk lub dodaje nowy towar do tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk przyjęcia musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        # Aktualizacja stanu istniejącego towaru (bez przypisań łańcuchowych)
        indeks = nowy_df.index[maska][0]
        aktualny_stan = int(nowy_df.loc[indeks, "liczba"])
        nowy_df.loc[indeks, "liczba"] = aktualny_stan + int(n)
    else:
        # Dodanie nowego wiersza za pomocą pd.concat
        nowy_wiersz = pd.DataFrame(
            {"nazwa": [nazwa_czysta], "liczba": [int(n)]}
        )
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan wskazanego towaru o n sztuk. Przy stanie 0 towar zostaje w tabeli."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba sztuk wydania musi być większa od zera.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Brak towaru '{nazwa_czysta}' w kartotece magazynu.")

    indeks = nowy_df.index[maska][0]
    aktualny_stan = int(nowy_df.loc[indeks, "liczba"])

    if aktualny_stan < n:
        raise ValueError(
            f"Niewystarczający zapas towaru '{nowy_df.loc[indeks, 'nazwa']}' "
            f"(dostępne: {aktualny_stan} szt., żądano: {n} szt.)."
        )

    nowy_df.loc[indeks, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def dopisz_dokument(
    dok_df: pd.DataFrame,
    operacja: str,
    dokument: str,
    platnosc: str,
    nazwa: str,
    n: int,
) -> pd.DataFrame:
    """Dopisuje wpis o wystawionym dokumencie magazynowym/sprzedażowym przez pd.concat."""
    nowy_wiersz = pd.DataFrame(
        {
            "dokument": [dokument],
            "operacja": [operacja],
            "towar": [nazwa.strip()],
            "ilosc": [int(n)],
            "platnosc": [platnosc],
        }
    )
    return pd.concat([dok_df, nowy_wiersz], ignore_index=True)


def wyszukaj_towary(df: pd.DataFrame, fraza: str) -> pd.DataFrame:
    """Zwraca kopię tabeli przefiltrowaną po fragmencie nazwy (bez rozróżniania wielkości liter)."""
    fraza_czysta = fraza.strip()
    if not fraza_czysta:
        return df.copy()

    maska = df["nazwa"].str.contains(fraza_czysta, case=False, na=False, regex=False)
    return df.loc[maska].copy()
