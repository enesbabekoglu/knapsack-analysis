"""
0/1 Sırt Çantası Problemi - Komut Satırı Arayüzü
===============================================

Projedeki her işlem tek bir giriş noktasından çalıştırılır:

    python main.py                 Numaralı etkileşimli menü (Calistir.command / Calistir.bat bunu açar)
    python main.py test            Otomatik doğruluk testleri (n ≤ 20, 200 rastgele örnek + uç durumlar)
    python main.py karsi-ornek     Açgözlü seçimin karşı örneklerini adım adım gösterir
    python main.py coz             Rastgele bir örneği beş yöntemle çözüp karşılaştırır
    python main.py deney           Süre ve sapma ölçümlerini yapar  (--hizli: kısa sürüm)
    python main.py analiz          Ölçümlerden tablo ve grafikleri üretir
    python main.py uygulama        Gerçek seçim problemi: sprint planlama
    python main.py hepsi           test → deney → analiz → uygulama (sırayla)

Her komutun seçenekleri için:  python main.py <komut> --help
"""

from __future__ import annotations

import argparse
import sys
import unittest
from pathlib import Path

# Windows konsolunda Türkçe karakterlerin ve kutu çizgilerinin düzgün görünmesi için
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJE_KOKU = Path(__file__).resolve().parent


# --- Komutlar ---------------------------------------------------------------------------

def komut_test(argumanlar: argparse.Namespace) -> int:
    """testler/ klasöründeki tüm unittest testlerini çalıştırır."""
    yukleyici = unittest.TestLoader()
    takim = yukleyici.discover(start_dir=str(PROJE_KOKU / "testler"), top_level_dir=str(PROJE_KOKU))
    sonuc = unittest.TextTestRunner(verbosity=2).run(takim)
    return 0 if sonuc.wasSuccessful() else 1


def komut_karsi_ornek(argumanlar: argparse.Namespace) -> int:
    """Açgözlü seçimin en iyiyi bulamadığı iki örneği açıklamalı olarak yazdırır."""
    from sirt_cantasi.algoritmalar import acgozlu, dp_tablolu, kesirli_sirt_cantasi, oran_sirasi
    from sirt_cantasi.karsi_ornekler import KARSI_ORNEK_1, KARSI_ORNEK_1_ADLAR, keyfi_kotu_ornek
    from sirt_cantasi.yardimcilar import tablo_yazdir

    # Örnek 1: nesneleri oran sırasıyla tablo halinde göster
    p = KARSI_ORNEK_1
    satirlar = [(KARSI_ORNEK_1_ADLAR[i], p.agirliklar[i], p.degerler[i], f"{p.degerler[i] / p.agirliklar[i]:.2f}")
                for i in oran_sirasi(p)]
    print(tablo_yazdir(("Nesne", "Ağırlık", "Değer", "Oran"), satirlar,
                       baslik=f"\nÖrnek 1 - kapasite W = {p.kapasite} (nesneler oran sırasıyla)"))

    ac, en_iyi = acgozlu(p), dp_tablolu(p)
    adlar = lambda c: " + ".join(KARSI_ORNEK_1_ADLAR[i] for i in c.secilenler) or "-"
    print(f"\nAçgözlü  : {adlar(ac)}  → ağırlık {ac.toplam_agirlik}, değer {ac.toplam_deger}"
          f"   (A alındıktan sonra kalan 4 birime B ve C sığmaz)")
    print(f"En iyi   : {adlar(en_iyi)}  → ağırlık {en_iyi.toplam_agirlik}, değer {en_iyi.toplam_deger}")
    sapma = 100 * (en_iyi.toplam_deger - ac.toplam_deger) / en_iyi.toplam_deger
    print(f"Sapma    : %{sapma:.1f}")
    kesirli = kesirli_sirt_cantasi(p)
    print(f"Kesirli  : A + B'nin 4/5'i → {float(kesirli):.1f}  (0/1 en iyisi {en_iyi.toplam_deger} için üst sınır)")

    # Örnek 2: M büyüdükçe açgözlü/en iyi oranı sıfıra gider
    satirlar = []
    for M in (10, 100, 1000, 10000):
        q = keyfi_kotu_ornek(M)
        a, e = acgozlu(q).toplam_deger, dp_tablolu(q).toplam_deger
        satirlar.append((M, a, e, f"%{100 * (e - a) / e:.2f}"))
    print(tablo_yazdir(("M = W", "Açgözlü", "En iyi", "Sapma"), satirlar,
                       baslik="\nÖrnek 2 - A(w=1, v=2), B(w=M, v=M): açgözlü keyfi kötü olabilir"))
    return 0


def komut_coz(argumanlar: argparse.Namespace) -> int:
    """Tek bir rastgele örneği tüm uygun yöntemlerle çözer ve sonuçları tablo halinde yazar."""
    from sirt_cantasi import ornek_uret
    from sirt_cantasi.algoritmalar import YONTEMLER
    from sirt_cantasi.yardimcilar import sure_bicimle, sure_olc, tablo_yazdir

    problem = ornek_uret(argumanlar.tur, argumanlar.n, argumanlar.W, tohum=argumanlar.tohum)
    print(f"\nÖrnek: {problem.ozet()}  (toplam ağırlık {problem.toplam_agirlik})")

    # Ödevdeki üst sınırları aşan yöntemler atlanır (örn. n = 30 için kaba kuvvet)
    sonuclar = []
    for kisa_ad, (fonksiyon, ad, ust_sinir) in YONTEMLER.items():
        if ust_sinir is not None and problem.n > ust_sinir:
            sonuclar.append((ad, None, None))
            continue
        sure, cozum = sure_olc(fonksiyon, problem, en_az_sure=0.02)
        sonuclar.append((ad, sure, cozum))

    en_iyi = max(c.toplam_deger for _, _, c in sonuclar if c is not None and c.yontem != "Açgözlü")
    satirlar = []
    for ad, sure, cozum in sonuclar:
        if cozum is None:
            satirlar.append((ad, "atlandı (n üst sınırı)", "", "", "", ""))
            continue
        sapma = 0 if en_iyi == 0 else 100 * (en_iyi - cozum.toplam_deger) / en_iyi
        satirlar.append((ad, sure_bicimle(sure), cozum.toplam_deger, cozum.toplam_agirlik,
                         len(cozum.secilenler), f"%{sapma:.2f}"))
    print(tablo_yazdir(("Yöntem", "Süre", "Değer", "Ağırlık", "Seçilen", "Sapma"), satirlar))
    return 0


def komut_deney(argumanlar: argparse.Namespace) -> int:
    """Süre ve sapma ölçüm deneyini çalıştırır."""
    from deneyler.ayarlar import HIZLI_DENEY, TAM_DENEY
    from deneyler.olcum_deneyi import deneyi_calistir

    ayarlar = HIZLI_DENEY if argumanlar.hizli else TAM_DENEY
    print("Deney modu:", "HIZLI (yaklaşık 30 sn)" if argumanlar.hizli else "TAM (yaklaşık 6-10 dk)")
    deneyi_calistir(ayarlar)
    return 0


def komut_analiz(argumanlar: argparse.Namespace) -> int:
    """sonuclar/olcumler.csv dosyasından oran tablolarını ve grafikleri üretir."""
    from deneyler.analiz import analizi_calistir
    return analizi_calistir()


def komut_uygulama(argumanlar: argparse.Namespace) -> int:
    """Gerçek seçim problemini (sprint planlama) çözer ve açgözlü ile karşılaştırır."""
    from uygulama.sprint_planlama import uygulamayi_calistir
    return uygulamayi_calistir(argumanlar.kapasite)


def komut_hepsi(argumanlar: argparse.Namespace) -> int:
    """Tüm adımları sırayla çalıştırır; bir adım başarısız olursa durur."""
    for ad, adim in (("TEST", komut_test), ("DENEY", komut_deney),
                     ("ANALİZ", komut_analiz), ("UYGULAMA", komut_uygulama)):
        print(f"\n{'=' * 70}\n{ad}\n{'=' * 70}")
        if adim(argumanlar) != 0:
            print(f"{ad} adımı başarısız oldu; işlem durduruldu.")
            return 1
    return 0


# --- Argüman ayrıştırıcı ------------------------------------------------------------------

def ayristirici_olustur() -> argparse.ArgumentParser:
    """Alt komutları ve seçeneklerini tanımlar."""
    ayristirici = argparse.ArgumentParser(
        description="0/1 sırt çantası: kaba kuvvet, açgözlü, geri izleme ve dinamik programlama",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    alt = ayristirici.add_subparsers(dest="komut", required=True, metavar="komut")

    alt.add_parser("test", help="otomatik doğruluk testlerini çalıştır").set_defaults(fonksiyon=komut_test)
    alt.add_parser("karsi-ornek", help="açgözlü karşı örneklerini göster").set_defaults(fonksiyon=komut_karsi_ornek)

    coz = alt.add_parser("coz", help="bir rastgele örneği tüm yöntemlerle çöz")
    coz.add_argument("--tur", choices=("iliskisiz", "guclu_iliskili"), default="iliskisiz", help="girdi türü")
    coz.add_argument("--n", type=int, default=20, help="nesne sayısı (varsayılan 20)")
    coz.add_argument("--W", type=int, default=None, help="kapasite (varsayılan 10·n)")
    coz.add_argument("--tohum", type=int, default=1, help="rastgele tohum (varsayılan 1)")
    coz.set_defaults(fonksiyon=komut_coz)

    for ad, yardim, fonksiyon in (("deney", "süre ve sapma ölçümlerini yap", komut_deney),
                                  ("hepsi", "test, deney, analiz ve uygulamayı sırayla çalıştır", komut_hepsi)):
        p = alt.add_parser(ad, help=yardim)
        p.add_argument("--hizli", action="store_true", help="kısa deney (kurulum kontrolü için)")
        p.add_argument("--kapasite", type=int, default=None, help="uygulamada sprint kapasitesi (saat)")
        p.set_defaults(fonksiyon=fonksiyon)

    alt.add_parser("analiz", help="tablo ve grafikleri üret").set_defaults(fonksiyon=komut_analiz)

    uyg = alt.add_parser("uygulama", help="gerçek seçim problemi: sprint planlama")
    uyg.add_argument("--kapasite", type=int, default=None, help="sprint kapasitesi (saat), varsayılan 240")
    uyg.set_defaults(fonksiyon=komut_uygulama)
    return ayristirici


# --- Etkileşimli menü (argümansız çalıştırıldığında) ------------------------------------

def _sor(soru: str, varsayilan: str = "") -> str:
    """Kullanıcıdan bir değer okur; boş bırakılırsa varsayılanı döndürür."""
    ek = f" [{varsayilan}]" if varsayilan else ""
    try:
        cevap = input(f"{soru}{ek}: ").strip()
    except EOFError:
        cevap = ""
    return cevap or varsayilan


def _sayi_sor(soru: str, varsayilan: int | None, en_az: int, en_cok: int) -> int | None:
    """Kullanıcıdan [en_az, en_cok] aralığında bir tamsayı okur; geçersizse yeniden sorar."""
    while True:
        cevap = _sor(soru, "" if varsayilan is None else str(varsayilan))
        if cevap == "" and varsayilan is None:
            return None
        if cevap.isdigit() and en_az <= int(cevap) <= en_cok:
            return int(cevap)
        print(f"  Lütfen {en_az} ile {en_cok} arasında bir tamsayı girin.")


def _onayla(mesaj: str) -> bool:
    """Evet/hayır sorusu sorar; yalnızca 'e' cevabı onay sayılır."""
    return _sor(f"{mesaj} (e/h)", "h").lower() in ("e", "evet")


def _sonuc_klasorunu_ac() -> int:
    """sonuclar/ klasörünü işletim sisteminin dosya gezgininde açar."""
    import os
    import subprocess
    klasor = PROJE_KOKU / "sonuclar"
    klasor.mkdir(exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(klasor)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.run(["open", str(klasor)], check=False)
    else:
        subprocess.run(["xdg-open", str(klasor)], check=False)
    print(f"Açıldı: {klasor}")
    return 0


def menu() -> int:
    """Komutları numaralı bir menüden seçtirir; çift tıkla açılan başlatıcılar bunu kullanır."""
    uyari = "sonuclar/ klasöründeki mevcut ölçümlerin, tabloların ve grafiklerin üzerine yazılır."
    while True:
        print("\n" + "=" * 62)
        print("  0/1 SIRT ÇANTASI PROBLEMİ - ANA MENÜ")
        print("=" * 62)
        print("  1) Otomatik testleri çalıştır                    (yaklaşık 5 sn)")
        print("  2) Açgözlü karşı örneklerini göster              (anında)")
        print("  3) Bir rastgele örneği beş yöntemle çöz          (yaklaşık 1 sn)")
        print("  4) Sprint planlama uygulamasını çalıştır         (yaklaşık 2 sn)")
        print("  5) Hızlı deney + analiz (kurulum kontrolü)       (yaklaşık 30 sn)")
        print("  6) Tam deney + analiz (ödevdeki ölçümler)        (yaklaşık 6-10 dk)")
        print("  7) Mevcut ölçümlerden tablo ve grafikleri üret   (yaklaşık 5 sn)")
        print("  8) Sonuç klasörünü aç")
        print("  0) Çıkış")
        secim = _sor("\nSeçiminiz", "")
        a = argparse.Namespace(hizli=False, kapasite=None)

        if secim == "0":
            return 0
        elif secim == "1":
            komut_test(a)
        elif secim == "2":
            komut_karsi_ornek(a)
        elif secim == "3":
            tur = "guclu_iliskili" if _sor("Girdi türü: 1) ilişkisiz  2) güçlü ilişkili", "1") == "2" else "iliskisiz"
            n = _sayi_sor("Nesne sayısı n (kaba kuvvet n ≤ 25, geri izleme n ≤ 50)", 20, 1, 1000)
            W = _sayi_sor("Kapasite W (boş bırakılırsa 10·n)", None, 0, 100_000)
            tohum = _sayi_sor("Rastgele tohum", 1, 0, 10**9)
            komut_coz(argparse.Namespace(tur=tur, n=n, W=W, tohum=tohum))
        elif secim == "4":
            a.kapasite = _sayi_sor("Sprint kapasitesi (kişi-saat)", 240, 1, 10_000)
            komut_uygulama(a)
        elif secim in ("5", "6"):
            if _onayla(f"Bu işlem {uyari} Devam edilsin mi?"):
                a.hizli = secim == "5"
                if komut_deney(a) == 0:
                    komut_analiz(a)
        elif secim == "7":
            if _onayla(f"Tablolar ve grafikler yeniden üretilir; {uyari} Devam edilsin mi?"):
                komut_analiz(a)
        elif secim == "8":
            _sonuc_klasorunu_ac()
        else:
            print("Geçersiz seçim; 0 ile 8 arasında bir sayı girin.")
            continue
        _sor("\nAna menüye dönmek için Enter'a basın")


def main() -> int:
    """Argüman yoksa menüyü açar; varsa seçilen komutu çalıştırıp çıkış kodunu döndürür."""
    if len(sys.argv) == 1:
        return menu()
    argumanlar = ayristirici_olustur().parse_args()
    return argumanlar.fonksiyon(argumanlar)


if __name__ == "__main__":
    sys.exit(main())
