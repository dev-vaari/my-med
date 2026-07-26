# Checklista produkcyjna WebMed

## 1. Środowisko
- [x] Aktywne wirtualne środowisko (venv)
- [x] Wszystkie zależności zainstalowane (`pip install -r requirements.txt`)
- [x] Gunicorn zainstalowany i wpisany do requirements.txt

## 2. Uruchamianie aplikacji
- [x] Uruchamiaj Gunicorn z katalogu głównego:
  ```bash
  source .venv/bin/activate
  gunicorn -c gunicorn.conf.py backend.app_working:app
  ```
- [x] Sprawdź, czy aplikacja działa lokalnie na porcie 8001

## 3. Nginx (reverse proxy)
- [x] Skonfiguruj plik Nginx (przykład: nginx_webmed_example.conf)
- [x] Upewnij się, że ścieżka do statycznych plików jest poprawna
- [x] Przeładuj konfigurację Nginx po zmianach:
  ```bash
  sudo nginx -t
  sudo systemctl reload nginx
  ```

## 4. Bezpieczeństwo
- [x] Ograniczaj dostęp do ukrytych plików (`location ~* /\..+ { deny all; }`)
- [x] Ustaw odpowiednie uprawnienia katalogów (Nginx i Gunicorn muszą mieć dostęp)
- [x] Wyłącz tryb debug w aplikacji Flask

## 5. Logi i monitoring
- [x] Skonfiguruj logi Gunicorn i Nginx
- [x] Upewnij się, że logi nie rosną bez limitu (logrotate)

## 6. Automatyzacja i restart
- [x] Rozważ uruchamianie Gunicorna przez systemd (przykład poniżej)

### Przykładowa jednostka systemd:
```ini
[Unit]
Description=WebMed Gunicorn
After=network.target

[Service]
User=vaari
Group=vaari
WorkingDirectory=/home/vaari/MyMed
Environment="PATH=/home/vaari/MyMed/venv/bin"
ExecStart=/home/vaari/MyMed/venv/bin/gunicorn -c gunicorn.conf.py backend.app_working:app
Restart=always

[Install]
WantedBy=multi-user.target
```

### Instalacja usługi systemowej
```bash
sudo ./install_webmed_service.sh
```

## 7. GitHub/Backup
- [x] Katalog czysty, bez śmieci, gotowy do commita
- [x] Pliki produkcyjne i README.md aktualne

---
Masz pytania? Potrzebujesz automatyzacji lub CI/CD? Zapytaj!
