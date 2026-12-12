#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "========================================================"
echo "  SiberBank - SQL Injection Egitim Laboratuvari"
echo "========================================================"
echo

if ! command -v docker >/dev/null 2>&1; then
  echo "[HATA] Docker bulunamadi!"
  echo "Lutfen Docker Desktop kurun: https://www.docker.com/products/docker-desktop/"
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "[HATA] Docker calismiyor!"
  echo "Lutfen Docker Desktop uygulamasini acip hazir olmasini bekleyin."
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  COMPOSE_CMD="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE_CMD="docker-compose"
else
  echo "[HATA] Docker Compose bulunamadi!"
  exit 1
fi

echo "[1/2] Konteyner olusturuluyor ve baslatiliyor..."
$COMPOSE_CMD up -d --build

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
else
  sleep 3
fi

URL="http://localhost:8080"
echo
echo "[+] SiberBank hazir: $URL"
echo "[i] Durdurmak icin: $COMPOSE_CMD down"
echo

if [ "$(uname -s)" = "Darwin" ]; then
  open "$URL" >/dev/null 2>&1 || true
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 &
fi
