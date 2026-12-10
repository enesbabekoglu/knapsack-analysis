"""
Deney ayarları
==============

Ölçüm deneyinin bütün parametreleri tek yerde tutulur. Rapordaki her sayı
bu ayarlarla üretilmiştir; değiştirmek için yalnızca bu dosyayı düzenlemek yeterlidir.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# --- Çıktı klasörleri ----------------------------------------------------------------
PROJE_KOKU = Path(__file__).resolve().parent.parent
SONUC_KLASORU = PROJE_KOKU / "sonuclar"
GRAFIK_KLASORU = SONUC_KLASORU / "grafikler"
TABLO_KLASORU = SONUC_KLASORU / "tablolar"
OLCUM_DOSYASI = SONUC_KLASORU / "olcumler.csv"

GIRDI_TURLERI = ("iliskisiz", "guclu_iliskili")


@dataclass(frozen=True)
class DeneyAyarlari:
    """Bir deney koşusunun parametreleri."""

    tekrar: int                      # Her (yöntem, tür, n) için farklı tohumlu örnek sayısı
    kucuk_n: tuple[int, ...]         # Tüm yöntemlerin karşılaştırıldığı küçük ölçek (W = 10n)
    buyuk_n: tuple[int, ...]         # Büyük ölçek n değerleri (açgözlü + DP)
    buyuk_W: tuple[int, ...]         # Büyük ölçek W değerleri (n × W tam ızgara)
    zor_kapasite_n: tuple[int, ...]  # Ek deney: geri izleme, W = Σw / 2
    zor_kapasite_tekrar: int         # Ek deneyde örnek sayısı (değişkenlik yüksek olduğu için daha fazla)
    en_az_olcum_suresi: float = 0.05 # Hızlı çağrılar bu süreyi doldurana kadar tekrarlanır (s)


# Ödevin istediği tam deney (yaklaşık 6-10 dakika sürer)
TAM_DENEY = DeneyAyarlari(
    tekrar=5,                                                   # Ödev: en az 5 tekrar
    kucuk_n=(5, 10, 15, 20, 21, 22, 23, 24, 25, 30, 35, 40, 45, 50),
    buyuk_n=(100, 250, 500, 1000),                              # Ödevdeki n değerleri
    buyuk_W=(1000, 2500, 5000, 10000),                          # Ödevdeki W değerleri
    zor_kapasite_n=(10, 20, 30, 40, 50),
    zor_kapasite_tekrar=10,
)

# Kurulumu doğrulamak için kısa deney (yaklaşık 30 saniye)
HIZLI_DENEY = DeneyAyarlari(
    tekrar=2,
    kucuk_n=(5, 10, 15, 18, 20, 30, 40),
    buyuk_n=(100, 250),
    buyuk_W=(1000, 2500),
    zor_kapasite_n=(10, 20, 30),
    zor_kapasite_tekrar=3,
    en_az_olcum_suresi=0.01,
)


def tohum_hesapla(n: int, kapasite: int, tekrar: int) -> int:
    """Her örnek için deterministik ve benzersiz bir tohum üretir.

    Aynı (n, W, tekrar) için iki girdi türü AYNI ağırlık dizisini paylaşır
    (türler yalnızca değer üretiminde ayrışır); bu, türleri adil karşılaştırmayı sağlar.
    """
    return n * 1_000_003 + kapasite * 101 + tekrar
