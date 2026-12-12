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
