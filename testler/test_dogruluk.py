"""
Otomatik doğruluk testi
=======================

Ödev maddesi 4: "n ≤ 20 olan en az 100 rastgele örnekte geri izleme ve dinamik
programlama sonuçlarını kaba kuvvet sonucuyla karşılaştıran otomatik bir test".

Bu dosya 200 rastgele örnek (her girdi türünden 100) üretir ve her örnekte:
    1) Geri izleme, DP (bellekleme) ve DP (tablolu) değerinin kaba kuvvetle AYNI olduğunu,
    2) Her çözümün uygun olduğunu (kapasite aşılmıyor, toplamlar doğru),
    3) Açgözlü değerin en iyiden büyük olmadığını,
    4) Kesirli çözümün 0/1 en iyisi için bir üst sınır olduğunu
denetler. Ayrıca uç durumlar ve (SciPy kuruluysa) büyük örneklerde bağımsız doğrulama vardır.

Çalıştırma:  python main.py test     veya     python -m unittest discover -s testler -v
"""

from __future__ import annotations

import random
import unittest

from sirt_cantasi import Problem, ornek_uret
from sirt_cantasi.algoritmalar import (
    acgozlu,
    dp_bellekleme,
    dp_tablolu,
    geri_izleme,
    kaba_kuvvet,
    kesirli_sirt_cantasi,
)

# Kaba kuvvetle karşılaştırılan kesin (en iyiyi garanti eden) yöntemler
KESIN_YONTEMLER = (geri_izleme, dp_bellekleme, dp_tablolu)

ORNEK_SAYISI_TUR_BASINA = 100   # 2 tür × 100 = 200 örnek (ödevde en az 100 isteniyor)
EN_BUYUK_N = 20                 # Ödev koşulu: n ≤ 20
ANA_TOHUM = 2026                # Testin her çalıştırmada aynı örnekleri üretmesi için


def rastgele_test_ornekleri():
    """n ∈ [1, 20] ve çeşitli kapasite rejimlerinde tekrarlanabilir rastgele örnekler üretir."""
    rastgele = random.Random(ANA_TOHUM)
    for tur in ("iliskisiz", "guclu_iliskili"):
        for k in range(ORNEK_SAYISI_TUR_BASINA):
            n = rastgele.randint(1, EN_BUYUK_N)
            temel = ornek_uret(tur, n, tohum=rastgele.randrange(10**9))

            # Kapasiteyi üç farklı rejimden seç: dar, ödevdeki oran (W = 10n) ve geniş.
            # Böylece hem "hiçbir şey sığmıyor" hem "neredeyse her şey sığıyor" durumları da sınanır.
            rejim = k % 3
            if rejim == 0:
                kapasite = rastgele.randint(0, 60)
            elif rejim == 1:
                kapasite = 10 * n
            else:
                kapasite = rastgele.randint(0, temel.toplam_agirlik + 20)

            yield Problem(temel.agirliklar, temel.degerler, kapasite, tur=tur, tohum=temel.tohum)


class KabaKuvvetleKarsilastirmaTesti(unittest.TestCase):
    """Kesin yöntemlerin kaba kuvvetle birebir aynı en iyi değeri bulduğunu doğrular."""

    def test_rastgele_orneklerde_kesin_yontemler_kaba_kuvvetle_ayni(self):
        """200 rastgele örnekte kesin yöntemleri kaba kuvvetle karşılaştırır (ödev maddesi 4)."""
        ornek_sayisi = 0
        for problem in rastgele_test_ornekleri():
            ornek_sayisi += 1
            with self.subTest(ornek=problem.ozet()):
                # Referans: tüm alt kümeleri deneyen kaba kuvvet
                referans = kaba_kuvvet(problem)
                self.assertTrue(referans.gecerli_mi(problem))

                # Her kesin yöntem aynı en iyi değeri, uygun bir seçimle bulmalı
                for yontem in KESIN_YONTEMLER:
                    cozum = yontem(problem)
                    self.assertEqual(cozum.toplam_deger, referans.toplam_deger,
                                     f"{cozum.yontem} farklı değer buldu")
                    self.assertTrue(cozum.gecerli_mi(problem), f"{cozum.yontem} uygun değil")

                # Açgözlü: uygun olmalı ama en iyiyi geçemez (eşit olabilir)
                cozum = acgozlu(problem)
                self.assertTrue(cozum.gecerli_mi(problem))
                self.assertLessEqual(cozum.toplam_deger, referans.toplam_deger)

                # Kesirli sırt çantası 0/1 en iyisinin üst sınırıdır (geri izlemedeki sınırın dayanağı)
                self.assertGreaterEqual(kesirli_sirt_cantasi(problem), referans.toplam_deger)

        # Ödev koşulunun sağlandığını açıkça doğrula
        self.assertGreaterEqual(ornek_sayisi, 100)


class UcDurumTesti(unittest.TestCase):
    """Sınır durumlarında tüm yöntemlerin tutarlı davrandığını sınar."""

    TUM_YONTEMLER = (kaba_kuvvet, acgozlu, geri_izleme, dp_bellekleme, dp_tablolu)

    def _hepsi_ayni(self, problem: Problem, beklenen_deger: int):
        """Bütün yöntemlerin beklenen değeri uygun bir seçimle bulduğunu denetler."""
        # Bütün yöntemler (açgözlü dahil) bu basit durumlarda beklenen değeri vermeli
        for yontem in self.TUM_YONTEMLER:
            with self.subTest(yontem=yontem.__name__):
                cozum = yontem(problem)
                self.assertEqual(cozum.toplam_deger, beklenen_deger)
                self.assertTrue(cozum.gecerli_mi(problem))

    def test_bos_problem(self):
        """Nesne yoksa en iyi değer 0'dır."""
        self._hepsi_ayni(Problem((), (), 50), 0)

    def test_sifir_kapasite(self):
        """Kapasite 0 ise hiçbir nesne alınamaz."""
        self._hepsi_ayni(Problem((3, 4, 5), (10, 20, 30), 0), 0)

    def test_hicbir_nesne_sigmiyor(self):
        """Her nesne kapasiteden ağırsa değer 0'dır."""
        self._hepsi_ayni(Problem((11, 12, 13), (5, 6, 7), 10), 0)

    def test_tum_nesneler_sigiyor(self):
        """Kapasite yeterliyse bütün nesneler alınır."""
        self._hepsi_ayni(Problem((1, 2, 3, 4), (5, 6, 7, 8), 100), 26)

    def test_tek_nesne_tam_sigiyor(self):
        """Kapasiteye tam eşit tek nesne alınır."""
        self._hepsi_ayni(Problem((7,), (42,), 7), 42)

    def test_ozdes_nesneler(self):
        """Özdeş nesnelerden sığdığı kadarı alınır."""
        # Beş özdeş nesneden en fazla üçü sığar
        self._hepsi_ayni(Problem((4,) * 5, (9,) * 5, 12), 27)

    def test_hatali_girdi_reddedilir(self):
        """Tutarsız girdi, Problem oluşturulurken reddedilir."""
        with self.assertRaises(ValueError):
            Problem((1, 2), (3,), 10)          # uzunluklar farklı
        with self.assertRaises(ValueError):
            Problem((0,), (3,), 10)            # sıfır ağırlık
        with self.assertRaises(ValueError):
            Problem((1,), (3,), -1)            # negatif kapasite

    def test_ust_sinirlar_korunur(self):
        """Ödevdeki üst sınırlar (kaba kuvvet 25, geri izleme 50) bilinçsizce aşılamaz."""
        # Ödevdeki üst sınırlar (kaba kuvvet 25, geri izleme 50) bilinçsiz aşılamaz
        with self.assertRaises(ValueError):
            kaba_kuvvet(ornek_uret("iliskisiz", 26, tohum=1))
        with self.assertRaises(ValueError):
            geri_izleme(ornek_uret("iliskisiz", 51, tohum=1))


try:
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    SCIPY_VAR = True
except ImportError:  # SciPy isteğe bağlıdır; yoksa bu test atlanır
    SCIPY_VAR = False


@unittest.skipUnless(SCIPY_VAR, "SciPy kurulu değil: büyük örnek doğrulaması atlandı")
class BuyukOrnekMilpDogrulamasi(unittest.TestCase):
    """Kaba kuvvetin çalışamadığı büyük n için DP sonucunu SciPy MILP çözücüsüyle doğrular.

    Ödev, hazır eniyileme kütüphanelerinin YALNIZCA sonuç doğrulamak için kullanılmasına izin verir;
    burada çözücü hiçbir algoritmanın parçası değildir, sadece bağımsız bir hakemdir.
    """

    @staticmethod
    def milp_en_iyi_deger(problem: Problem) -> int:
        """SciPy MILP ile en iyi değeri hesaplar (yalnızca bağımsız doğrulama için)."""
        # max Σ v_i x_i  ⇔  min -Σ v_i x_i ;  Σ w_i x_i ≤ W ;  x_i ∈ {0, 1}
        degerler = np.array(problem.degerler, dtype=float)
        agirliklar = np.array([problem.agirliklar], dtype=float)
        sonuc = milp(c=-degerler,
                     constraints=LinearConstraint(agirliklar, -np.inf, problem.kapasite),
                     integrality=np.ones(problem.n),
                     bounds=Bounds(0, 1))
        return round(-sonuc.fun)

    def test_buyuk_orneklerde_dp_milp_ile_ayni(self):
        """n = 100-500 örneklerinde DP sonucu MILP sonucuyla aynı olmalıdır."""
        for tur in ("iliskisiz", "guclu_iliskili"):
            for n, kapasite in ((100, 1000), (250, 2500), (500, 5000)):
                problem = ornek_uret(tur, n, kapasite, tohum=n)
                with self.subTest(ornek=problem.ozet()):
                    self.assertEqual(dp_tablolu(problem).toplam_deger, self.milp_en_iyi_deger(problem))


if __name__ == "__main__":
    unittest.main(verbosity=2)
