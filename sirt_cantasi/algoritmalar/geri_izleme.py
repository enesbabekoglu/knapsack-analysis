"""
Budamalı geri izleme (backtracking / dal-sınır)
===============================================

Fikir: Karar ağacını derinlik öncelikli gez. k. düzeyde k. nesne için iki dal
vardır: "al" ve "alma". Kaba kuvvetten farkı, umut vaat etmeyen dalların
BUDANMASIDIR:

1) Uygunluk budaması : Nesne kalan kapasiteye sığmıyorsa "al" dalı açılmaz.
2) Sınır budaması    : Bu düğümden ulaşılabilecek en büyük değer için iyimser
                       bir ÜST SINIR hesaplanır. Üst sınır, şimdiye kadar bulunan
                       en iyi değeri (alt sınır) geçemiyorsa alt ağacın tamamı atılır.

Üst sınır = kesirli sırt çantası gevşetmesi:
    Nesneler değer/ağırlık oranına göre sıralıdır. k..n-1 nesnelerinden kalan
    kapasiteye tamamen sığanlar alınır, sığmayan ilkinin KESRİ eklenir.
    Kesirli problemde açgözlü kural en iyi olduğu için bu değer, alt ağaçtaki
    hiçbir 0/1 çözümün aşamayacağı bir sınırdır. Değerler tamsayı olduğundan
    sınırın tabanı (floor) alınabilir; bu, budamayı biraz daha güçlendirir.

Hızlandırma: Üst sınır, ön ek (prefix) toplamları ve ikili arama ile O(log n)'de
hesaplanır. Başlangıç alt sınırı olarak açgözlü çözümün değeri kullanılır;
böylece budama ilk düğümden itibaren devreye girer.

Zaman: En kötü durumda O(2^n · log n) (budama hiç işlemezse); pratikte çok daha az.
Ek bellek: Θ(n) (özyineleme yığını + sıralı diziler + ön ek toplamları).
En iyiyi garanti eder: Evet (yalnızca en iyiyi içeremeyecek dallar atılır).
"""

from __future__ import annotations

from bisect import bisect_right
from itertools import accumulate

from ..modeller import Cozum, Problem
from .acgozlu import oran_sirasi

# Ödevde geri izleme için verilen üst sınır
GERI_IZLEME_UST_SINIR = 50


def geri_izleme(problem: Problem, sinirsiz: bool = False) -> Cozum:
    """Kesirli sırt çantası üst sınırıyla budanan geri izleme.

    Zaman: en kötü O(2^n log n), pratikte budamaya bağlı   Ek bellek: Θ(n)
    En iyiyi garanti eder: Evet
    """
    n = problem.n
    if n > GERI_IZLEME_UST_SINIR and not sinirsiz:
        raise ValueError(
            f"Geri izleme n ≤ {GERI_IZLEME_UST_SINIR} için çalıştırılır (verilen n={n}). "
            "Bilerek daha büyük n denemek için sinirsiz=True verin."
        )

    # --- 1) Hazırlık: nesneleri orana göre sırala ------------------------------------
    sira = oran_sirasi(problem)                       # sıralı konum -> özgün indeks
    w = [problem.agirliklar[i] for i in sira]         # sıralı ağırlıklar
    v = [problem.degerler[i] for i in sira]           # sıralı değerler
    kapasite = problem.kapasite

    # Ön ek toplamları: on_w[k] = w[0] + ... + w[k-1]  (on_w[0] = 0)
    on_w = list(accumulate(w, initial=0))
    on_v = list(accumulate(v, initial=0))

    def ust_sinir(k: int, kalan: int) -> int:
        """k..n-1 nesneleriyle kalan kapasiteden elde edilebilecek ek değerin tamsayı üst sınırı."""
        # Tamamen sığan son konumu ikili aramayla bul: on_w[j] - on_w[k] ≤ kalan olan en büyük j
        hedef = on_w[k] + kalan
        j = bisect_right(on_w, hedef) - 1
        ek = on_v[j] - on_v[k]                        # k..j-1 nesneleri tamamen alınır
        if j < n:
            # Sığmayan ilk nesnenin (j) kesri: tamsayı bölmesi = kesrin tabanı (floor)
            ek += (hedef - on_w[j]) * v[j] // w[j]
        return ek

    # --- 2) Başlangıç alt sınırı: aynı sırayla açgözlü çözüm --------------------------
    en_iyi_deger, en_iyi_secim = 0, []
    kalan = kapasite
    for k in range(n):
        if w[k] <= kalan:
            en_iyi_secim.append(k)
            en_iyi_deger += v[k]
            kalan -= w[k]

    # Gezinme sırasında güncellenen durum
    yigin: list[int] = []                             # o anki yolda alınan sıralı konumlar
    sayac = {"ziyaret_edilen_dugum": 0, "sinir_budamasi": 0}

    # --- 3) Derinlik öncelikli arama ---------------------------------------------------
    def ara(k: int, agirlik: int, deger: int) -> None:
        """k. nesne için önce 'al', sonra 'alma' dalını gezer; umutsuz dalları budar."""
        nonlocal en_iyi_deger, en_iyi_secim
        sayac["ziyaret_edilen_dugum"] += 1

        # Daha iyi bir çözüme ulaşıldıysa kaydet (her düğüm geçerli bir kısmi seçimdir)
        if deger > en_iyi_deger:
            en_iyi_deger = deger
            en_iyi_secim = yigin.copy()

        # Yaprak: karar verilecek nesne kalmadı
        if k == n:
            return

        # Sınır budaması: bu alt ağaç en iyiyi geçemiyorsa hiç girme
        kalan_kapasite = kapasite - agirlik
        if deger + ust_sinir(k, kalan_kapasite) <= en_iyi_deger:
            sayac["sinir_budamasi"] += 1
            return

        # "Al" dalı (yalnızca sığıyorsa - uygunluk budaması). Önce bu dal denenir;
        # yüksek oranlı nesneleri almak iyi çözümleri erken bulup budamayı güçlendirir.
        if w[k] <= kalan_kapasite:
            yigin.append(k)
            ara(k + 1, agirlik + w[k], deger + v[k])
            yigin.pop()

        # "Alma" dalı
        ara(k + 1, agirlik, deger)

    ara(0, 0, 0)

    # Sıralı konumları özgün nesne indekslerine çevir
    secilenler = [sira[k] for k in en_iyi_secim]
    return Cozum.olustur(problem, "Geri izleme", secilenler, sayac)
