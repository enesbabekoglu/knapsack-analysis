"""
Açgözlü seçimin karşı örnekleri
===============================

Açgözlü kural (önce değer/ağırlık oranı en yüksek nesne) 0/1 sırt çantasında
en iyi çözümü garanti etmez. Aşağıdaki iki örnek bunu gösterir.

Örnek 1 - El ile izlenebilen küçük örnek (W = 10):
    A: w=6, v=9  (oran 1,50)
    B: w=5, v=7  (oran 1,40)
    C: w=5, v=7  (oran 1,40)
    Açgözlü önce A'yı alır (kalan kapasite 4). B ve C artık sığmaz → değer 9.
    Oysa B + C tam 10 birimlik yeri doldurur → değer 14. Sapma: %35,7.
    Sorun: A'nın oranı yüksektir ama çantada "işe yaramaz" 4 birimlik bir boşluk bırakır.

Örnek 2 - Açgözlü çözümün keyfi kötü olabileceği örnek (W = M):
    A: w=1, v=2  (oran 2)
    B: w=M, v=M  (oran 1)
    Açgözlü A'yı alır, B artık sığmaz → değer 2. En iyi çözüm B → değer M.
    Oran 2/M, M büyüdükçe sıfıra yaklaşır: açgözlü çözüm en iyiden istenildiği
    kadar uzak olabilir.
"""

from __future__ import annotations

from .modeller import Problem

# Örnek 1: nesne adları raporda ve konsol çıktısında kullanılır
KARSI_ORNEK_1_ADLAR = ("A", "B", "C")
KARSI_ORNEK_1 = Problem(agirliklar=(6, 5, 5), degerler=(9, 7, 7), kapasite=10, tur="karsi_ornek")


def keyfi_kotu_ornek(M: int = 100) -> Problem:
    """Örnek 2: açgözlü değeri 2, en iyi değer M olan örnek (M ≥ 2)."""
    if M < 2:
        raise ValueError("M en az 2 olmalıdır.")
    return Problem(agirliklar=(1, M), degerler=(2, M), kapasite=M, tur="karsi_ornek")
