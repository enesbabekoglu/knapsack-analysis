"""
Açgözlü karşı örnek testleri
============================

Ödev maddesi 3'teki iddiaları kodla doğrular:
    * Açgözlü seçim 0/1 sırt çantasında en iyiyi bulamayabilir (Örnek 1 ve 2).
    * Aynı seçim kuralı kesirli sırt çantasında en iyi sonucu verir ve bu değer
      0/1 en iyisinin üst sınırıdır.
"""

from __future__ import annotations

import unittest
from fractions import Fraction

from sirt_cantasi.algoritmalar import acgozlu, dp_tablolu, kaba_kuvvet, kesirli_sirt_cantasi
from sirt_cantasi.karsi_ornekler import KARSI_ORNEK_1, keyfi_kotu_ornek


class AcgozluKarsiOrnekTesti(unittest.TestCase):
    """Açgözlü seçimin karşı örneklerini ve kesirli üst sınırı doğrular."""

    def test_ornek1_acgozlu_en_iyiyi_bulamaz(self):
        """Örnek 1: açgözlü 9 bulur, en iyi çözüm B + C ile 14'tür."""
        # Açgözlü A'yı (oran 1,5) alır ve 4 birimlik işe yaramaz boşluk kalır → 9
        acgozlu_cozum = acgozlu(KARSI_ORNEK_1)
        self.assertEqual(acgozlu_cozum.secilenler, (0,))
        self.assertEqual(acgozlu_cozum.toplam_deger, 9)

        # En iyi çözüm B + C → 14 (kaba kuvvet ve DP aynı sonucu verir)
        self.assertEqual(kaba_kuvvet(KARSI_ORNEK_1).toplam_deger, 14)
        self.assertEqual(dp_tablolu(KARSI_ORNEK_1).secilenler, (1, 2))

    def test_ornek1_kesirli_cozum_ust_sinirdir(self):
        """Örnek 1'de kesirli değer 14,6'dır ve 0/1 en iyisinin üstündedir."""
        # Kesirli: A tamamen (9) + B'nin 4/5'i (7 × 4/5 = 5,6) = 14,6 ≥ 14
        self.assertEqual(kesirli_sirt_cantasi(KARSI_ORNEK_1), Fraction(73, 5))
        self.assertGreaterEqual(kesirli_sirt_cantasi(KARSI_ORNEK_1), 14)

    def test_ornek2_acgozlu_keyfi_kotu_olabilir(self):
        """Örnek 2: M büyüdükçe açgözlü 2'de kalır, en iyi değer M olur."""
        # M büyüdükçe açgözlü/en iyi oranı 2/M → 0
        for M in (10, 100, 1000, 10_000):
            with self.subTest(M=M):
                problem = keyfi_kotu_ornek(M)
                self.assertEqual(acgozlu(problem).toplam_deger, 2)
                self.assertEqual(dp_tablolu(problem).toplam_deger, M)


if __name__ == "__main__":
    unittest.main(verbosity=2)
