"""
Algoritmalar
============

Dört tasarım paradigması (DP iki sürümle) - hepsi Problem -> Cozum arayüzündedir.
YONTEMLER sözlüğü, testlerin ve deneylerin algoritmaları döngüyle gezmesini sağlar.
"""

from .acgozlu import acgozlu, kesirli_sirt_cantasi, oran_sirasi
from .dinamik_programlama import dp_bellekleme, dp_tablolu
from .geri_izleme import GERI_IZLEME_UST_SINIR, geri_izleme
from .kaba_kuvvet import KABA_KUVVET_UST_SINIR, kaba_kuvvet

# Kısa ad -> (algoritma fonksiyonu, okunur ad, çalıştırılabileceği en büyük n)
# None = ödevde bu yöntem için üst sınır yok (yalnızca bellek/süre sınırlar)
YONTEMLER = {
    "kaba_kuvvet": (kaba_kuvvet, "Kaba kuvvet", KABA_KUVVET_UST_SINIR),
    "acgozlu": (acgozlu, "Açgözlü", None),
    "geri_izleme": (geri_izleme, "Geri izleme", GERI_IZLEME_UST_SINIR),
    "dp_bellekleme": (dp_bellekleme, "DP (bellekleme)", None),
    "dp_tablolu": (dp_tablolu, "DP (tablolu)", None),
}

__all__ = [
    "YONTEMLER",
    "acgozlu",
    "dp_bellekleme",
    "dp_tablolu",
    "geri_izleme",
    "kaba_kuvvet",
    "kesirli_sirt_cantasi",
    "oran_sirasi",
    "GERI_IZLEME_UST_SINIR",
    "KABA_KUVVET_UST_SINIR",
]
