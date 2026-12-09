#!/usr/bin/env bash
set -e

echo "========================================================"
echo "  SiberBank - SQL Injection Eğitim Laboratuvarı"
echo "========================================================"

if command -v python3 >/dev/null 2>&1; then
  PY_CMD="python3"
elif command -v python >/dev/null 2>&1; then
  PY_CMD="python"
else
  echo "[HATA] Python 3 bulunamadı. Lütfen Python 3 yükleyin."
  exit 1
fi

echo "[1/2] Gerekli paketler kontrol ediliyor..."
$PY_CMD -m pip install -q flask

echo "[2/2] SiberBank sunucusu başlatılıyor..."
$PY_CMD run.py
