#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVICE_NAME="webmed_gunicorn.service"
SERVICE_SOURCE="$PROJECT_DIR/webmed_gunicorn.user.service"
USER_SERVICE_TARGET="$HOME/.config/systemd/user/$SERVICE_NAME"

if [[ ! -f "$SERVICE_SOURCE" ]]; then
    echo "Brak pliku usługi: $SERVICE_SOURCE" >&2
    exit 1
fi

install_user_service() {
    install -d -m 0755 "$HOME/.config/systemd/user"
    install -m 0644 "$SERVICE_SOURCE" "$USER_SERVICE_TARGET"
    systemctl --user daemon-reload
    systemctl --user enable --now "$SERVICE_NAME"
    systemctl --user --no-pager --full status "$SERVICE_NAME"
    echo ""
    echo "Usługa użytkownika została zainstalowana w: $USER_SERVICE_TARGET"
    echo "Jeśli chcesz start po uruchomieniu systemu, na hoście z uprawnieniami administratora uruchom: sudo loginctl enable-linger vaari"
}

install_user_service