"""
Dinamik programlama (DP)
========================

Alt problem:
    V(i, c) = yalnızca ilk i nesne (1..i) kullanılarak, c kapasiteli çantaya
              sığdırılabilecek en büyük toplam değer.   (0 ≤ i ≤ n, 0 ≤ c ≤ W)

Yineleme bağıntısı:
    V(0, c) = 0                                   (nesne yok)
    V(i, 0) = 0                                   (kapasite yok)
    V(i, c) = V(i-1, c)                           eğer w_i > c   (i. nesne sığmaz)
    V(i, c) = max( V(i-1, c),                     (i. nesneyi alma)
                   V(i-1, c - w_i) + v_i )        (i. nesneyi al)   aksi halde

Aranan değer V(n, W)'dir.

En iyi alt yapı: V(i, c)'nin en iyi çözümü i. nesneyi içermiyorsa, geri kalanı
(i-1, c) için; içeriyorsa geri kalanı (i-1, c - w_i) için EN İYİ olmak zorundadır.
Aksi halde o parça daha iyisiyle değiştirilir ve V(i, c) iyileşirdi - çelişki.

Karmaşıklık: (n+1)·(W+1) farklı alt problem vardır, her biri O(1)'de iki
komşudan hesaplanır → zaman Θ(nW), tablo belleği Θ(nW).

Bu modülde iki sürüm vardır:
    dp_bellekleme : yukarıdan aşağı (top-down), özyineleme + bellekleme (memoization)
    dp_tablolu    : aşağıdan yukarı (bottom-up), tabloyu satır satır doldurur
"""

from __future__ import annotations

from ..modeller import Cozum, Problem
from ..yardimcilar import derin_ozyinelemeyle_calistir


def dp_bellekleme(problem: Problem) -> Cozum:
    """Yukarıdan aşağı DP: V(n, W)'den başlar, gereken alt problemleri özyinelemeyle çözer.

    Yalnızca V(n, W)'ye ulaşmak için GEREKEN durumlar hesaplanır; her durum en fazla
    bir kez hesaplanıp bellekte saklanır.

    Zaman: O(nW)   Ek bellek: Θ(nW) bellek tablosu + Θ(n) özyineleme yığını
    En iyiyi garanti eder: Evet
    """
    n, kapasite = problem.n, problem.kapasite
    agirliklar, degerler = problem.agirliklar, problem.degerler
    genislik = kapasite + 1

    # Bellek tablosu: düz (tek boyutlu) liste, V(i, c) → bellek[i * genislik + c]
    # -1 = "henüz hesaplanmadı" işareti (gerçek değerler hiçbir zaman negatif olmaz)
    bellek = [-1] * ((n + 1) * genislik)
    sayac = {"hesaplanan_durum": 0, "tablo_boyutu": (n + 1) * genislik}

    def V(i: int, c: int) -> int:
        """V(i, c): ilk i nesneyle c kapasiteden elde edilebilecek en büyük değer (bellekli)."""
        # Taban durumlar: nesne ya da kapasite kalmadı
        if i == 0 or c == 0:
            return 0

        # Daha önce hesaplandıysa doğrudan bellekten döndür
        konum = i * genislik + c
        sonuc = bellek[konum]
        if sonuc >= 0:
            return sonuc

        # Yineleme bağıntısı: i. nesneyi alma / (sığıyorsa) al
        sonuc = V(i - 1, c)
        agirlik = agirliklar[i - 1]
        if agirlik <= c:
            al = V(i - 1, c - agirlik) + degerler[i - 1]
            if al > sonuc:
                sonuc = al

        # Sonucu sakla: bu durum bir daha hesaplanmayacak
        bellek[konum] = sonuc
        sayac["hesaplanan_durum"] += 1
        return sonuc

    def coz_ve_geri_izle() -> list[int]:
        """En iyi değeri hesaplar, ardından seçilen nesneleri geriye doğru izler."""
        # Önce en iyi değeri hesapla (özyineleme derinliği en fazla n+1)
        V(n, kapasite)

        # Çözümü geri izle: V(i, c) ≠ V(i-1, c) ise i. nesne alınmıştır
        secilenler, c = [], kapasite
        for i in range(n, 0, -1):
            if V(i, c) != V(i - 1, c):
                secilenler.append(i - 1)
                c -= agirliklar[i - 1]
        return secilenler

    # Derin özyineleme (n ≈ 1.000) için yığın sınırını güvenli biçimde genişleterek çalıştır
    secilenler = derin_ozyinelemeyle_calistir(coz_ve_geri_izle, derinlik=n + 10)
    return Cozum.olustur(problem, "DP (bellekleme)", secilenler, sayac)


def dp_tablolu(problem: Problem) -> Cozum:
    """Aşağıdan yukarı DP: (n+1)×(W+1) tabloyu i = 1..n satır satır doldurur.

    Zaman: Θ(nW)   Ek bellek: Θ(nW) (tam tablo; çözümü geri izlemek için gerekli)
    En iyiyi garanti eder: Evet
    """
    n, kapasite = problem.n, problem.kapasite
    agirliklar, degerler = problem.agirliklar, problem.degerler

    # tablo[i][c] = V(i, c). 0. satır (nesne yok) tamamen sıfırdır.
    tablo = [[0] * (kapasite + 1)]

    for i in range(1, n + 1):
        agirlik, deger = agirliklar[i - 1], degerler[i - 1]
        onceki = tablo[i - 1]

        # c < w_i için nesne sığmaz: V(i, c) = V(i-1, c) → önceki satırın başını kopyala
        satir = onceki[:min(agirlik, kapasite + 1)]

        # c ≥ w_i için: max( V(i-1, c), V(i-1, c-w_i) + v_i )
        for c in range(agirlik, kapasite + 1):
            alma = onceki[c]
            al = onceki[c - agirlik] + deger
            satir.append(al if al > alma else alma)

        tablo.append(satir)

    # Çözümü geri izle: tablo[i][c] ≠ tablo[i-1][c] ise i. nesne alınmıştır
    secilenler, c = [], kapasite
    for i in range(n, 0, -1):
        if tablo[i][c] != tablo[i - 1][c]:
            secilenler.append(i - 1)
            c -= agirliklar[i - 1]

    return Cozum.olustur(problem, "DP (tablolu)", secilenler,
                         {"tablo_boyutu": (n + 1) * (kapasite + 1)})
