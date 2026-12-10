"""
Girdi üreteci testleri
======================

Üretilen örneklerin ödevdeki tanıma uyduğunu doğrular:
    * Ağırlıklar 1-100, değerler 1-1.000 aralığında tamsayılar
    * Güçlü ilişkili türde değer = ağırlık + 10
    * Aynı tohum → aynı örnek (tekrarlanabilirlik)
"""

from __future__ import annotations

import unittest

from sirt_cantasi import ornek_uret, varsayilan_kapasite


class GirdiUreticiTesti(unittest.TestCase):
    """Girdi üretecinin ödevdeki tanıma uyduğunu doğrular."""

    def test_iliskisiz_aralik(self):
        """İlişkisiz türde ağırlık 1-100, değer 1-1.000 aralığındadır."""
        problem = ornek_uret("iliskisiz", 1000, tohum=7)
        self.assertTrue(all(1 <= w <= 100 for w in problem.agirliklar))
        self.assertTrue(all(1 <= v <= 1000 for v in problem.degerler))

    def test_guclu_iliskili_bagintisi(self):
        """Güçlü ilişkili türde her nesne için değer = ağırlık + 10'dur."""
        problem = ornek_uret("guclu_iliskili", 1000, tohum=7)
        self.assertTrue(all(1 <= w <= 100 for w in problem.agirliklar))
        self.assertTrue(all(v == w + 10 for w, v in zip(problem.agirliklar, problem.degerler)))

    def test_ayni_tohum_ayni_ornek(self):
        """Aynı tohum aynı örneği, farklı tohum farklı örneği üretir."""
        self.assertEqual(ornek_uret("iliskisiz", 50, tohum=3), ornek_uret("iliskisiz", 50, tohum=3))
        self.assertNotEqual(ornek_uret("iliskisiz", 50, tohum=3), ornek_uret("iliskisiz", 50, tohum=4))

    def test_varsayilan_kapasite_odevdeki_ciftlerle_uyumlu(self):
        """W = 10n kuralı ödevdeki (n, W) çiftleriyle örtüşür."""
        # Ödevdeki (n, W) çiftleri: (100, 1.000), (250, 2.500), (500, 5.000), (1.000, 10.000)
        for n, W in ((100, 1000), (250, 2500), (500, 5000), (1000, 10000)):
            self.assertEqual(varsayilan_kapasite(n), W)

    def test_bilinmeyen_tur_reddedilir(self):
        """Tanımsız bir girdi türü hata verir."""
        with self.assertRaises(ValueError):
            ornek_uret("zayif_iliskili", 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
