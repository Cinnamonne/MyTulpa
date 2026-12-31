# 🌿 MyTulpa

MyTulpa to aplikacja internetowa wspierająca rozwój osobisty,
budowanie zdrowych nawyków oraz dbanie o samopoczucie.

Użytkownikowi towarzyszy Tulpa – wirtualny przewodnik, który
inspiruje do działania, odkrywania nowych zainteresowań
i podejmowania wartościowych aktywności poza ekranem.

Projekt powstał w ramach przedmiotu Technologie dobra społecznego
jako prototyp aplikacji odpowiadającej na wyzwanie związane
z rozwojem człowieka.

## Funkcjonalności

- Rozmowa z wirtualnym przewodnikiem wykorzystującym AI.
- Zmiana wyglądu Tulpy zależnie od wydźwięku odpowiedzi.
- Codzienne i tygodniowe wyzwania.
- Codzienny check-in oraz historia samopoczucia.
- Dziennik refleksji i analiza samopoczucia.
- Rozwijanie zainteresowań i odkrywanie nowych tematów.
- Wyszukiwanie publikacji naukowych.
- Inspiracje związane z odżywianiem, ruchem i odpoczynkiem.
- Propozycje twórczego odpoczynku.
- Zapisywanie ulubionych inspiracji i wyzwań.
- System punktów doświadczenia i poziomów więzi z Tulpą.
- Przypomnienia o przerwach.
- Rejestracja, logowanie, odzyskiwanie hasła i usuwanie konta.

## Technologie

| Technologia | Zastosowanie |
|---|---|
| Python | Logika aplikacji |
| Streamlit | Interfejs użytkownika |
| Streamlit Community Cloud | Hosting aplikacji |
| Supabase | Baza danych i uwierzytelnianie |
| PostgreSQL | Przechowywanie danych użytkowników |
| Gemini API | Generowanie odpowiedzi i personalizowanych inspiracji |
| Crossref API | Pobieranie informacji o publikacjach naukowych |
| Pandas i Altair | Analiza i wizualizacja danych |
| Git i GitHub | Kontrola wersji kodu |

## Struktura projektu

```text
MyTulpa/
├── app.py             # Główny plik aplikacji
├── services/          # Logika aplikacji i komunikacja z API
├── views/             # Poszczególne widoki aplikacji
├── assets/            # Grafiki Tulpy i tło
├── static/            # Zasoby statyczne
├── tests/             # Testy
├── .streamlit/        # Konfiguracja interfejsu
├── requirements.txt   # Zależności projektu
└── README.md          # Dokumentacja
```

## Uruchomienie lokalne

Wymagany jest Python oraz skonfigurowany projekt Supabase
z tabelami, funkcjami SQL i regułami dostępu.

Utworzenie środowiska wirtualnego w Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Konfiguracja zmiennych środowiskowych:

```powershell
$env:SUPABASE_URL = "adres_projektu_supabase"
$env:SUPABASE_KEY = "klucz_publishable_lub_anon"
$env:GEMINI_API_KEY = "klucz_gemini"
```

Uruchomienie aplikacji:

```powershell
streamlit run app.py
```

Klucze API nie powinny być zapisywane w kodzie
ani przesyłane do repozytorium.

## Bezpieczeństwo i prywatność

- Uwierzytelnianie użytkowników przez Supabase Auth.
- Potwierdzanie adresu e-mail.
- Rozdzielenie danych użytkowników za pomocą Row Level Security.
- Kontrola naliczania punktów doświadczenia po stronie bazy danych.
- Możliwość usunięcia konta wraz z przypisanymi danymi.

## Ograniczenia prototypu

- Wspólny dzienny limit 250 zapytań AI.
- Odpowiedzi generowane przez AI mogą zawierać błędy.
- Wybrane funkcje korzystają z przygotowanych propozycji awaryjnych.
- Aplikacja ma charakter edukacyjny i nie zastępuje
  specjalistycznej pomocy medycznej ani psychologicznej.

## Wersja internetowa

https://mytulpa.streamlit.app/

Aplikacja jest wdrożona na Streamlit Community Cloud
i dostępna dla uprawnionych użytkowników.

## Status projektu

Działający prototyp edukacyjny.