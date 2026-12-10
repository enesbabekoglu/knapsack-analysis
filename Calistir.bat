@echo off
rem Windows baslaticisi: cift tiklayinca proje menusunu acar.
rem Yalnizca Python ortamini hazirlar ve main.py'yi calistirir; algoritma kodu icermez.
chcp 65001 >nul
cd /d "%~dp0"

set "PY="
if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    where py >nul 2>&1 && set "PY=py -3"
    if not defined PY where python >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo Python 3 bulunamadi. https://www.python.org/downloads/ adresinden Python 3.10+ kurun.
    pause
    exit /b 1
)

%PY% -c "import matplotlib, scipy" >nul 2>&1
if errorlevel 1 (
    echo Ilk calistirma: gerekli paketler .venv klasorune kuruluyor ^(1-2 dk^)...
    %PY% -m venv .venv
    if errorlevel 1 goto hata
    ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
    if errorlevel 1 goto hata
    set "PY=.venv\Scripts\python.exe"
)

%PY% main.py
pause
exit /b 0

:hata
echo Kurulum basarisiz oldu. README.md dosyasindaki adimlara bakin.
pause
exit /b 1
