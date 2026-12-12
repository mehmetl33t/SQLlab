#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "========================================================"
echo "  SiberBank - SQL Injection Egitim Laboratuvari"
echo "========================================================"
echo

if ! command -v docker >/dev/null 2>&1; then
  echo "[HATA] Docker bulunamadi!"
  echo "Linux kurulumu: https://docs.docker.com/engine/install/"
  echo "macOS kurulumu: https://www.docker.com/products/docker-desktop/"
  exit 1
fi

USE_SUDO=0
run_cmd() {
  if [ "$USE_SUDO" -eq 1 ]; then
    sudo "$@"
  else
    "$@"
  fi
}

if docker info >/dev/null 2>&1; then
  USE_SUDO=0
elif [ "$(uname -s)" = "Darwin" ]; then
  if [ -d "/Applications/Docker.app" ]; then
    echo "[i] Docker Desktop otomatik baslatiliyor..."
    open -a Docker
    for _ in $(seq 1 30); do
      if docker info >/dev/null 2>&1; then
        break
      fi
      sleep 2
    done
  fi
else
  if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
    if sudo docker info >/dev/null 2>&1; then
      USE_SUDO=1
    elif command -v systemctl >/dev/null 2>&1; then
      echo "[i] Docker servisi otomatik baslatiliyor..."
      sudo systemctl start docker || true
      for _ in $(seq 1 15); do
        if docker info >/dev/null 2>&1; then
          USE_SUDO=0
          break
        elif sudo docker info >/dev/null 2>&1; then
          USE_SUDO=1
          break
        fi
        sleep 2
      done
    fi
  elif [ "$(id -u)" -eq 0 ] && command -v systemctl >/dev/null 2>&1; then
    echo "[i] Docker servisi otomatik baslatiliyor..."
    systemctl start docker || true
    for _ in $(seq 1 15); do
      if docker info >/dev/null 2>&1; then
        break
      fi
      sleep 2
    done
  fi
fi

if ! run_cmd docker info >/dev/null 2>&1; then
  echo "[HATA] Docker servisi calismiyor veya yetki yok!"
  echo "Linux: sudo systemctl start docker"
  echo "macOS: Docker Desktop uygulamasini acip hazir olmasini bekleyin."
  exit 1
fi

if run_cmd docker compose version >/dev/null 2>&1; then
  COMPOSE_ARGS=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE_ARGS=(docker-compose)
else
  echo "[HATA] Docker Compose bulunamadi! Linux: sudo apt install docker-compose-v2"
  exit 1
fi

echo "[1/2] Konteyner olusturuluyor ve baslatiliyor..."
run_cmd "${COMPOSE_ARGS[@]}" up -d --build

echo "[2/2] Uygulamanin hazir olmasi bekleniyor..."
if command -v curl >/dev/null 2>&1; then
  READY=0
  for _ in $(seq 1 30); do
    if curl -fsS http://127.0.0.1:8080/healthz >/dev/null 2>&1; then
      READY=1
      break
    fi
    sleep 1
  done
  if [ "$READY" -ne 1 ]; then
    echo "[UYARI] Servis 30 saniye icinde yanit vermedi; adres yine de aciliyor."
  fi
elif command -v wget >/dev/null 2>&1; then
  READY=0
  for _ in $(seq 1 30); do
    if wget -qO- http://127.0.0.1:8080/healthz >/dev/null 2>&1; then
      READY=1
      break
    fi
    sleep 1
  done
  if [ "$READY" -ne 1 ]; then
    echo "[UYARI] Servis 30 saniye icinde yanit vermedi; adres yine de aciliyor."
  fi
else
  sleep 3
fi

URL="http://localhost:8080"
if [ "$USE_SUDO" -eq 1 ]; then
  STOP_CMD="sudo ${COMPOSE_ARGS[*]} down"
else
  STOP_CMD="${COMPOSE_ARGS[*]} down"
fi

echo
echo "[+] SiberBank hazir: $URL"
echo "[i] Durdurmak icin: $STOP_CMD"
echo

if [ "$(uname -s)" = "Darwin" ]; then
  open "$URL" >/dev/null 2>&1 || true
elif command -v xdg-open >/dev/null 2>&1; then
  if [ -n "${DISPLAY:-}" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; then
    if [ "$(id -u)" -eq 0 ] && [ -n "${SUDO_USER:-}" ]; then
      sudo -u "$SUDO_USER" xdg-open "$URL" >/dev/null 2>&1 &
    else
      xdg-open "$URL" >/dev/null 2>&1 &
    fi
  fi
fi
