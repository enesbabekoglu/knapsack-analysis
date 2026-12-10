"""
Yardımcı araçlar
================

* derin_ozyinelemeyle_calistir : DP bellekleme gibi derin özyinelemeli kodu güvenle çalıştırır.
* sure_olc                     : Bir algoritmanın süresini tekrarlı ve kararlı biçimde ölçer.
* tablo_yazdir                 : Sonuçları konsolda hizalı tablo olarak gösterir.
"""

from __future__ import annotations

import gc
import sys
import threading
import time
from typing import Callable, Sequence

# Python 3.11 ve sonrasında saf Python özyinelemesi C yığınını tüketmez;
# eski sürümlerde derin özyineleme için büyük yığınlı ayrı bir iş parçacığı gerekir.
_YENI_PYTHON = sys.version_info >= (3, 11)
_IS_PARCACIGI_ESIGI = 400          # Bu derinliğin üstünde (eski Python'da) iş parçacığı kullan
_IS_PARCACIGI_YIGINI = 256 * 1024 * 1024


def derin_ozyinelemeyle_calistir(fonksiyon: Callable[[], object], derinlik: int):
    """`fonksiyon`'u, en az `derinlik` kadar özyinelemeye izin verecek biçimde çalıştırır."""
    # Özyineleme sınırını gerekirse geçici olarak yükselt
    eski_sinir = sys.getrecursionlimit()
    gereken = derinlik + 200
    if gereken > eski_sinir:
        sys.setrecursionlimit(gereken)

    try:
        # Yeni Python'da ya da sığ özyinelemede doğrudan çalıştır (ölçümlere ek yük binmez)
        if _YENI_PYTHON or derinlik < _IS_PARCACIGI_ESIGI:
            return fonksiyon()

        # Eski Python + derin özyineleme: büyük yığınlı iş parçacığında çalıştır
        sonuc: dict = {}

        def hedef() -> None:
            """İş parçacığında fonksiyonu çalıştırır; sonucu ya da hatayı ana iş parçacığına taşır."""
            try:
                sonuc["deger"] = fonksiyon()
            except BaseException as hata:          # Hatayı ana iş parçacığına taşı
                sonuc["hata"] = hata

        eski_yigin = threading.stack_size(_IS_PARCACIGI_YIGINI)
        try:
            is_parcacigi = threading.Thread(target=hedef)
            is_parcacigi.start()
            is_parcacigi.join()
        finally:
            threading.stack_size(eski_yigin)

        if "hata" in sonuc:
            raise sonuc["hata"]
        return sonuc["deger"]
    finally:
        sys.setrecursionlimit(eski_sinir)


def sure_olc(fonksiyon: Callable, *argumanlar, en_az_sure: float = 0.05, en_fazla_tekrar: int = 10_000):
    """Fonksiyonun bir çağrısının ortalama süresini (saniye) ve son sonucunu döndürür.

    Çok hızlı çağrılar (ör. açgözlü, küçük n) saat çözünürlüğünün altında kalabilir.
    Bu yüzden timeit.autorange yaklaşımı izlenir: toplam süre `en_az_sure`yi geçene
    kadar çağrı sayısı 1, 2, 5, 10, 20, 50, ... diye artırılır, ortalama alınır.
    Ölçüm sırasında çöp toplayıcı kapatılır (timeit'in de yaptığı gibi).
    """
    gc_acikti = gc.isenabled()
    gc.disable()
    try:
        for tekrar in _tekrar_dizisi():
            baslangic = time.perf_counter()
            for _ in range(tekrar):
                sonuc = fonksiyon(*argumanlar)
            gecen = time.perf_counter() - baslangic

            # Yeterince uzun sürdüyse ya da tekrar sınırına gelindiyse ortalamayı döndür
            if gecen >= en_az_sure or tekrar >= en_fazla_tekrar:
                return gecen / tekrar, sonuc
    finally:
        # Ölçüm bitti: çöp toplayıcıyı geri aç ve biriken döngüsel çöpü HEMEN temizle.
        # (DP bellekleme'deki özyinelemeli iç fonksiyon kendi kapanışına başvurduğundan
        #  bir referans döngüsü oluşur; gc kapalıyken n·W boyutlu bellek tablosu
        #  serbest kalmaz ve ardışık ölçümlerde bellek tükenebilir.)
        if gc_acikti:
            gc.enable()
        gc.collect()


def _tekrar_dizisi():
    """1, 2, 5, 10, 20, 50, 100, ... dizisini üretir (tekrar sayısı adayları)."""
    taban = 1
    while True:
        for carpan in (1, 2, 5):
            yield taban * carpan
        taban *= 10


def sure_bicimle(saniye: float) -> str:
    """Süreyi okunur birimle yazar: ns, µs, ms veya s."""
    if saniye < 1e-6:
        return f"{saniye * 1e9:.0f} ns"
    if saniye < 1e-3:
        return f"{saniye * 1e6:.1f} µs"
    if saniye < 1:
        return f"{saniye * 1e3:.1f} ms"
    return f"{saniye:.2f} s"


def tablo_yazdir(basliklar: Sequence[str], satirlar: Sequence[Sequence[object]], baslik: str | None = None) -> str:
    """Satırları sütunları hizalı, düz metin tablo olarak biçimler ve döndürür."""
    metin_satirlari = [[str(h) for h in satir] for satir in satirlar]
    genislikler = [len(b) for b in basliklar]
    for satir in metin_satirlari:
        for k, hucre in enumerate(satir):
            genislikler[k] = max(genislikler[k], len(hucre))

    def bicimle(hucreler: Sequence[str]) -> str:
        """Bir satırın hücrelerini sütun genişliklerine göre hizalar."""
        return " │ ".join(h.ljust(genislikler[k]) for k, h in enumerate(hucreler))

    ayrac = "─┼─".join("─" * g for g in genislikler)
    cikti = []
    if baslik:
        cikti.append(baslik)
    cikti.append(bicimle(basliklar))
    cikti.append(ayrac)
    cikti.extend(bicimle(s) for s in metin_satirlari)
    return "\n".join(cikti)
