#!/bin/bash
# macOS başlatıcısı: Finder'da çift tıklayınca proje menüsünü açar.
# Yalnızca Python ortamını hazırlar ve main.py'yi çalıştırır; algoritma kodu içermez.
cd "$(dirname "$0")" || exit 1

if [ -x ".venv/bin/python" ]; then
    PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PY="python3"
else
    echo "Python 3 bulunamadı. https://www.python.org/downloads/ adresinden Python 3.10+ kurun."
    read -r -p "Kapatmak için Enter'a basın..." _
    exit 1
fi

# Gerekli paketler (matplotlib, scipy) yoksa projeye özel bir sanal ortam kurulur (yalnızca ilk sefer).
if ! "$PY" -c "import matplotlib, scipy" >/dev/null 2>&1; then
    echo "İlk çalıştırma: gerekli paketler .venv klasörüne kuruluyor (1-2 dk)..."
    python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt || {
        echo "Kurulum başarısız oldu. README.md dosyasındaki adımlara bakın."
        read -r -p "Kapatmak için Enter'a basın..." _
        exit 1
    }
    PY=".venv/bin/python"
fi

"$PY" main.py
