# MyMed (WebMed)

Aplikacja do analizy trendów medycznych i interpretacji wyników badań laboratoryjnych.

## Uruchomienie

1. Aktywuj lokalne środowisko i zainstaluj zależności:
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Uruchom aplikację lokalnie:
   ```bash
   ./run_web.sh
   ```

Projekt jest obecnie przechowywany w katalogu `/home/vaari/MyMed`.

## Struktura katalogów
- `backend/` – kod backendu (Flask, parser, szablony)
- `tests/` – testy jednostkowe
- `run_web.sh` – lokalne uruchamianie serwera

## Produkcja

Jeżeli chcesz start po pełnym bootowaniu systemu, na hoście z uprawnieniami administracyjnymi włącz linger dla użytkownika.
```bash
sudo loginctl enable-linger vaari
```
To pozwala usługom użytkownika działać także bez aktywnej sesji logowania.
- Upewnij się, że debug jest wyłączony w `app_working.py`
- Usuń pliki tymczasowe, logi, cache
- Konfiguracja Nginx jest w `nginx_webmed.conf`
- Konfiguracja systemd dla usługi użytkownika jest w `webmed_gunicorn.user.service`
- Skrypt instalacyjny usługi systemowej jest w `install_webmed_service.sh`

### Instalacja jako usługa użytkownika
1. Upewnij się, że aktywne jest lokalne środowisko `.venv/` w katalogu głównym projektu.
2. Zainstaluj usługę:
```bash
./install_webmed_service.sh
```
3. Sprawdź stan usługi:
   ```bash
   systemctl --user status webmed_gunicorn.service
   ```

Jeśli chcesz start po pełnym bootowaniu systemu, na hoście z uprawnieniami administratora włącz linger dla użytkownika.
