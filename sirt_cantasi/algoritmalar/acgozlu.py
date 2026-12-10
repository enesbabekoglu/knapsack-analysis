"""
Açgözlü (greedy) yaklaşım
=========================

Fikir: Nesneleri değer/ağırlık oranına göre büyükten küçüğe sırala; sırayla
gez ve sığan her nesneyi çantaya koy (sığmayanı atla, sonrakilere bakmaya devam et).

* 0/1 sırt çantasında en iyi çözümü GARANTİ ETMEZ: nesneler bölünemediği için
  yüksek oranlı küçük bir nesne, kapasitenin geri kalanını boşa harcatabilir
  (karşı örnek: testler/test_acgozlu_karsi_ornek.py ve `python main.py karsi-ornek`).
* Kesirli sırt çantasında (nesnenin bir kısmı alınabiliyorsa) AYNI kural en iyidir;
  bu yüzden kesirli çözüm, geri izlemede üst sınır olarak kullanılır.

Zaman: Θ(n log n) (sıralama baskın)   Ek bellek: Θ(n) (sıralı indeks listesi)
"""

from __future__ import annotations

from fractions import Fraction

from ..modeller import Cozum, Problem


def oran_sirasi(problem: Problem) -> list[int]:
    """Nesne indekslerini değer/ağırlık oranına göre azalan sırada döndürür.

    Python'un sıralaması kararlı olduğundan eşit oranlı nesneler özgün
    sıralarını korur; böylece sonuç her çalıştırmada aynıdır.
    """
    agirliklar, degerler = problem.agirliklar, problem.degerler
    return sorted(range(problem.n), key=lambda i: degerler[i] / agirliklar[i], reverse=True)


def acgozlu(problem: Problem) -> Cozum:
    """Değer/ağırlık oranına göre açgözlü seçim yapar.

    Zaman: Θ(n log n)   Ek bellek: Θ(n)   En iyiyi garanti eder: Hayır
    """
    # 1) Nesneleri orana göre sırala - algoritmanın Θ(n log n) maliyeti buradan gelir
    sira = oran_sirasi(problem)

    # 2) Sırayla gez; kalan kapasiteye sığan her nesneyi al (Θ(n))
    kalan = problem.kapasite
    secilenler = []
    for i in sira:
        if problem.agirliklar[i] <= kalan:
            secilenler.append(i)
            kalan -= problem.agirliklar[i]

    return Cozum.olustur(problem, "Açgözlü", secilenler)


def kesirli_sirt_cantasi(problem: Problem) -> Fraction:
    """Kesirli sırt çantasının en iyi değerini (tam kesir olarak) hesaplar.

    Aynı oran sırasıyla nesneler tamamen alınır; sığmayan ilk nesnenin
    sığdığı kadarlık KESRİ alınır ve durulur. Bu değer, 0/1 probleminin
    en iyi değeri için her zaman bir ÜST SINIRDIR (0/1 çözümler kesirli
    problemin de uygun çözümleridir).
    """
    kalan = problem.kapasite
    toplam = Fraction(0)
    for i in oran_sirasi(problem):
        agirlik, deger = problem.agirliklar[i], problem.degerler[i]
        if agirlik <= kalan:
            # Nesne tamamen sığıyor: tamamını al
            toplam += deger
            kalan -= agirlik
        else:
            # Sığmayan ilk nesnenin kalan kapasite kadarlık kesrini al ve dur
            toplam += Fraction(deger * kalan, agirlik)
            break
    return toplam
