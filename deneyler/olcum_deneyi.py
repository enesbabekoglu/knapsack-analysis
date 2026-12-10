"""
Ölçüm deneyi
============

Ödev maddesi 5: "Her (yaklaşım, girdi türü, n) üçlüsü için en az 5 tekrar ile süreyi
ve açgözlü çözümün en iyi değerden yüzde sapmasını ölçünüz."

Üç bölümden oluşur:
    1) Küçük ölçek  : n = 5..50, W = 10n. Beş yöntemin tamamı (kaba kuvvet n ≤ 25,
                      geri izleme n ≤ 50 sınırlarıyla).
    2) Büyük ölçek  : n ∈ {100, 250, 500, 1.000} × W ∈ {1.000, 2.500, 5.000, 10.000}
                      tam ızgarası. Açgözlü ve iki DP sürümü. (W = 10n köşegeni,
                      süre-n grafiğinin büyük ölçekli kısmını oluşturur.)
    3) Ek deney     : Geri izleme, W = Σw / 2 (daha zor kapasite) - girdi türünün
                      budamaya etkisini göstermek için.

Her örnek için tüm kesin yöntemlerin aynı en iyi değeri bulduğu da denetlenir;
uyuşmazlık olursa deney durur (ölçümler ancak doğru sonuçlar üzerinden anlamlıdır).

Çıktı: sonuclar/olcumler.csv (her satır = bir yöntemin bir örnek üzerindeki ölçümü)
"""

from __future__ import annotations

import csv
import platform
import sys
import time
from datetime import datetime

from sirt_cantasi import Problem, ornek_uret
from sirt_cantasi.algoritmalar import YONTEMLER
from sirt_cantasi.yardimcilar import sure_bicimle, sure_olc

from .ayarlar import GIRDI_TURLERI, OLCUM_DOSYASI, SONUC_KLASORU, DeneyAyarlari, tohum_hesapla

# CSV sütunları (analiz.py bu adlarla okur)
ALANLAR = [
    "olcek", "yontem", "tur", "n", "W", "kapasite_kurali", "tekrar", "tohum",
    "sure_sn", "deger", "en_iyi_deger", "sapma_yuzde",
    "ziyaret_edilen_dugum", "sinir_budamasi", "hesaplanan_durum", "tablo_boyutu",
]

# En iyiyi garanti eden yöntemler: referans değer bunlardan alınır ve birbirini tutmalıdır
KESIN_YONTEMLER = {"kaba_kuvvet", "geri_izleme", "dp_bellekleme", "dp_tablolu"}


def _calisabilir_yontemler(n: int, adaylar: tuple[str, ...]) -> list[str]:
    """Ödevdeki üst sınırlara göre bu n için çalıştırılabilecek yöntemleri seçer."""
    secilen = []
    for kisa_ad in adaylar:
        ust_sinir = YONTEMLER[kisa_ad][2]
        if ust_sinir is None or n <= ust_sinir:
            secilen.append(kisa_ad)
    return secilen


def ornegi_olc(problem: Problem, yontemler: list[str], ayarlar: DeneyAyarlari,
               olcek: str, kapasite_kurali: str, tekrar: int) -> list[dict]:
    """Bir örneği verilen yöntemlerle çözer; süreleri ve sapmaları satır listesi olarak döndürür."""
    # 1) Her yöntemi ölç (süre + çözüm)
    olcumler = {}
    for kisa_ad in yontemler:
        fonksiyon = YONTEMLER[kisa_ad][0]
        sure, cozum = sure_olc(fonksiyon, problem, en_az_sure=ayarlar.en_az_olcum_suresi)
        if not cozum.gecerli_mi(problem):
            raise RuntimeError(f"{kisa_ad} uygun olmayan çözüm üretti: {problem.ozet()}")
        olcumler[kisa_ad] = (sure, cozum)

    # 2) Referans en iyi değer: kesin yöntemlerin hepsi AYNI değeri bulmalı
    kesin_degerler = {olcumler[k][1].toplam_deger for k in olcumler if k in KESIN_YONTEMLER}
    if len(kesin_degerler) != 1:
        raise RuntimeError(f"Kesin yöntemler uyuşmuyor {kesin_degerler}: {problem.ozet()}")
    en_iyi = kesin_degerler.pop()

    # 3) Satırları oluştur; sapma = (en iyi - bulunan) / en iyi × 100
    satirlar = []
    for kisa_ad, (sure, cozum) in olcumler.items():
        sapma = 0.0 if en_iyi == 0 else 100.0 * (en_iyi - cozum.toplam_deger) / en_iyi
        ist = cozum.istatistik
        satirlar.append({
            "olcek": olcek, "yontem": kisa_ad, "tur": problem.tur, "n": problem.n,
            "W": problem.kapasite, "kapasite_kurali": kapasite_kurali, "tekrar": tekrar,
            "tohum": problem.tohum, "sure_sn": f"{sure:.9g}", "deger": cozum.toplam_deger,
            "en_iyi_deger": en_iyi, "sapma_yuzde": f"{sapma:.6g}",
            "ziyaret_edilen_dugum": ist.get("ziyaret_edilen_dugum", ""),
            "sinir_budamasi": ist.get("sinir_budamasi", ""),
            "hesaplanan_durum": ist.get("hesaplanan_durum", ""),
            "tablo_boyutu": ist.get("tablo_boyutu", ""),
        })
    return satirlar


def _ilerleme_yaz(olcek: str, tur: str, n: int, W_etiketi: str, satirlar: list[dict]) -> None:
    """Bir (ölçek, tür, n, W) grubunun ortalama sürelerini tek satırda yazar."""
    gruplar: dict[str, list[float]] = {}
    for s in satirlar:
        gruplar.setdefault(s["yontem"], []).append(float(s["sure_sn"]))
    parcalar = [f"{YONTEMLER[k][1]}: {sure_bicimle(sum(v) / len(v))}" for k, v in gruplar.items()]
    print(f"  [{olcek:<6}] {tur:<15} n={n:<5} W={W_etiketi:<6} | " + " | ".join(parcalar), flush=True)


def ortam_bilgisini_yaz() -> None:
    """Ölçümlerin alındığı ortamı kaydeder (rapordaki 'deney ortamı' bölümü için)."""
    SONUC_KLASORU.mkdir(parents=True, exist_ok=True)
    bilgi = [
        f"Tarih          : {datetime.now():%Y-%m-%d %H:%M}",
        f"Python         : {sys.version.split()[0]} ({platform.python_implementation()})",
        f"İşletim sistemi: {platform.platform()}",
        f"İşlemci        : {platform.processor() or platform.machine()}",
    ]
    (SONUC_KLASORU / "ortam.txt").write_text("\n".join(bilgi) + "\n", encoding="utf-8")


def deneyi_calistir(ayarlar: DeneyAyarlari) -> None:
    """Üç bölümlü deneyi çalıştırır ve sonuçları CSV'ye satır satır yazar."""
    ortam_bilgisini_yaz()
    baslangic = time.perf_counter()

    with open(OLCUM_DOSYASI, "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=ALANLAR)
        yazici.writeheader()

        def grubu_olc(olcek, tur, n, W, adaylar, tekrar_sayisi, kapasite_kurali):
            """Aynı (tür, n, W) için farklı tohumlu örnekleri ölçüp CSV'ye yazar."""
            # Aynı (tür, n, W) için farklı tohumlarla `tekrar_sayisi` örnek ölç
            grup = []
            for tekrar in range(tekrar_sayisi):
                tohum = tohum_hesapla(n, W if kapasite_kurali != "yarim" else 0, tekrar)
                problem = ornek_uret(tur, n, W, tohum=tohum)
                if kapasite_kurali == "yarim":
                    # Ek deney: kapasite toplam ağırlığın yarısı (en zor bölgelerden biri)
                    problem = Problem(problem.agirliklar, problem.degerler,
                                      problem.toplam_agirlik // 2, tur=tur, tohum=tohum)
                yontemler = _calisabilir_yontemler(n, adaylar)
                grup.extend(ornegi_olc(problem, yontemler, ayarlar, olcek, kapasite_kurali, tekrar))
            yazici.writerows(grup)
            dosya.flush()
            _ilerleme_yaz(olcek, tur, n, "Σw/2" if kapasite_kurali == "yarim" else str(W), grup)

        # --- Bölüm 1: küçük ölçek, tüm yöntemler, W = 10n ---------------------------
        print("\n1) Küçük ölçek (W = 10n, tüm yöntemler)")
        tum_yontemler = tuple(YONTEMLER)
        for tur in GIRDI_TURLERI:
            for n in ayarlar.kucuk_n:
                grubu_olc("kucuk", tur, n, 10 * n, tum_yontemler, ayarlar.tekrar, "10n")

        # --- Bölüm 2: büyük ölçek, n × W ızgarası, açgözlü + DP ---------------------
        print("\n2) Büyük ölçek (n × W ızgarası; açgözlü ve DP)")
        buyuk_yontemler = ("acgozlu", "dp_bellekleme", "dp_tablolu")
        for tur in GIRDI_TURLERI:
            for n in ayarlar.buyuk_n:
                for W in ayarlar.buyuk_W:
                    kural = "10n" if W == 10 * n else "izgara"
                    grubu_olc("buyuk", tur, n, W, buyuk_yontemler, ayarlar.tekrar, kural)

        # --- Bölüm 3: ek deney, geri izleme + W = Σw / 2 ------------------------------
        print("\n3) Ek deney (geri izleme, W = Σw / 2)")
        ek_yontemler = ("acgozlu", "geri_izleme", "dp_tablolu")
        for tur in GIRDI_TURLERI:
            for n in ayarlar.zor_kapasite_n:
                grubu_olc("ek", tur, n, 0, ek_yontemler, ayarlar.zor_kapasite_tekrar, "yarim")

    print(f"\nDeney tamamlandı ({sure_bicimle(time.perf_counter() - baslangic)}). "
          f"Ölçümler: {OLCUM_DOSYASI.relative_to(OLCUM_DOSYASI.parent.parent)}")
