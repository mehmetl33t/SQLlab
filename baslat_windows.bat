@echo off
chcp 65001 >nul
title SiberBank - SQL Injection Egitim Laboratuvari

echo ========================================================
echo   SiberBank - SQL Injection Egitim Laboratuvari
echo ========================================================
echo.

where python >nul 2>nul
if %errorlevel% equ 0 (
    set PY_CMD=python
) else (
    where py >nul 2>nul
    if %errorlevel% equ 0 (
        set PY_CMD=py
    ) else (
        echo [HATA] Bilgisayarinizda Python bulunamadi!
        echo Lutfen https://www.python.org/downloads/ adresinden Python 3 kurun
        echo ^(Kurulum sirasinda "Add Python to PATH" secenegini isaretleyin^).
        pause
        exit /b 1
    )
)

echo [1/2] Gerekli kutuphaneler kontrol ediliyor...
%PY_CMD% -m pip install -q flask

echo [2/2] SiberBank sunucusu baslatiliyor...
echo.
%PY_CMD% run.py
pause
