# MyMed (WebMed)

Aplikacja do analizy trendów medycznych i interpretacji wyników badań laboratoryjnych.

## Uruchomienie

1. Zainstaluj zależności:
   ```bash
   pip install -r requirements.txt
   ```
2. Uruchom serwer:
   ```bash
   python backend/app_working.py
   ```

## Struktura katalogów
- `backend/` – kod backendu (Flask, parser, szablony)
- `tests/` – testy jednostkowe
- `run_web.sh` – uruchamianie serwera

## Produkcja
- Upewnij się, że debug jest wyłączony w `app_working.py`
- Usuń pliki tymczasowe, logi, cache
