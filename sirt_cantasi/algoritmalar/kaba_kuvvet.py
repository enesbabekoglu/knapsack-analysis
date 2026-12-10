"""
Kaba kuvvet (brute force)
=========================

Fikir: n nesnenin 2^n alt kümesinin HEPSİNİ dene; kapasiteyi aşmayanlar
arasından değeri en büyük olanı seç. En iyi çözümü her zaman bulur.

Gerçekleme ayrıntısı - Gray kodu sırası:
    Alt kümeler 0, 1, 2, ... sırasıyla gezilirse her alt kümenin toplamını
    sıfırdan hesaplamak Θ(n) sürer ve toplam süre Θ(n·2^n) olur.
    Bunun yerine alt kümeler "yansıtılmış Gray kodu" sırasıyla gezilir:
    ardışık iki alt küme arasında yalnızca TEK bir nesnenin durumu değişir.
    Böylece toplam ağırlık/değer her adımda O(1)'de güncellenir ve
    toplam süre Θ(2^n) olur. Ek bellek yalnızca birkaç sayaçtır: Θ(n) bitlik maske.

    i. adımda değişen nesne, i sayısının en düşük 1 bitinin konumudur:
        j = (i & -i).bit_length() - 1
"""

from __future__ import annotations

from ..modeller import Cozum, Problem

# Ödevde kaba kuvvet için verilen üst sınır (2^25 ≈ 33,5 milyon alt küme)
KABA_KUVVET_UST_SINIR = 25


def kaba_kuvvet(problem: Problem, sinirsiz: bool = False) -> Cozum:
    """Tüm alt kümeleri Gray kodu sırasıyla deneyerek en iyi çözümü bulur.

    Zaman: Θ(2^n)   Ek bellek: Θ(n)   En iyiyi garanti eder: Evet
    """
    n = problem.n

    # Üst sınır koruması: n büyüdükçe süre her adımda iki katına çıkar
    if n > KABA_KUVVET_UST_SINIR and not sinirsiz:
        raise ValueError(
            f"Kaba kuvvet n ≤ {KABA_KUVVET_UST_SINIR} için çalıştırılır (verilen n={n}). "
            "Bilerek daha büyük n denemek için sinirsiz=True verin."
        )

    # Sık erişilen değerleri yerel değişkenlere al (Python'da yerel erişim daha hızlıdır)
    agirliklar, degerler, kapasite = problem.agirliklar, problem.degerler, problem.kapasite

    # Başlangıç: boş küme (maske = 0) → ağırlık 0, değer 0 (her zaman uygun)
    maske = 0
    toplam_agirlik = 0
    toplam_deger = 0
    en_iyi_deger = 0
    en_iyi_maske = 0

    # Boş küme dışındaki 2^n - 1 alt kümeyi Gray kodu sırasıyla gez
    for i in range(1, 1 << n):
        # Bu adımda durumu değişen nesnenin indeksi (i'nin en düşük 1 biti)
        j = (i & -i).bit_length() - 1

        # Nesne kümedeyse çıkar, değilse ekle: toplamlar O(1)'de güncellenir
        if maske >> j & 1:
            toplam_agirlik -= agirliklar[j]
            toplam_deger -= degerler[j]
        else:
            toplam_agirlik += agirliklar[j]
            toplam_deger += degerler[j]
        maske ^= 1 << j

        # Uygun (kapasiteyi aşmayan) ve daha değerli bir küme bulunduysa kaydet
        if toplam_agirlik <= kapasite and toplam_deger > en_iyi_deger:
            en_iyi_deger = toplam_deger
            en_iyi_maske = maske

    # Maskedeki 1 bitlerini nesne indekslerine çevir
    secilenler = [j for j in range(n) if en_iyi_maske >> j & 1]
    return Cozum.olustur(problem, "Kaba kuvvet", secilenler,
                         {"denenen_alt_kume": 1 << n})
