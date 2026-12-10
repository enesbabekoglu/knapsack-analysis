"""
Veri modelleri
==============

Sırt çantası problem örneğini (Problem) ve bir algoritmanın döndürdüğü
çözümü (Cozum) temsil eden veri sınıfları.

Tüm algoritmalar aynı arayüzü kullanır:

    cozum = algoritma(problem)   # Problem -> Cozum

Böylece testler ve deneyler algoritmaları birbirinin yerine kullanabilir.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Problem:
    """Tek çantalı 0/1 sırt çantası problem örneği.

    agirliklar[i] ve degerler[i], i. nesnenin (0 tabanlı) ağırlığı ve değeridir.
    kapasite, çantanın taşıyabileceği en büyük toplam ağırlıktır (W).
    """

    agirliklar: tuple[int, ...]
    degerler: tuple[int, ...]
    kapasite: int
    tur: str = "ozel"            # "iliskisiz", "guclu_iliskili" veya "ozel"
    tohum: int | None = None     # Örneği üreten rastgele tohum (tekrarlanabilirlik için)

    def __post_init__(self) -> None:
        """Listeleri değişmez tuple'a çevirir ve girdinin tutarlılığını denetler."""
        # Listeleri tuple'a çevir: örnek değişmez (immutable) olsun, yanlışlıkla bozulmasın
        object.__setattr__(self, "agirliklar", tuple(self.agirliklar))
        object.__setattr__(self, "degerler", tuple(self.degerler))

        # Girdi tutarlılığını en başta denetle: hatalı örnek algoritmalara ulaşmasın
        if len(self.agirliklar) != len(self.degerler):
            raise ValueError("Ağırlık ve değer listelerinin uzunlukları eşit olmalıdır.")
        if self.kapasite < 0:
            raise ValueError("Kapasite negatif olamaz.")
        if any(a <= 0 for a in self.agirliklar):
            raise ValueError("Ağırlıklar pozitif tamsayı olmalıdır.")
        if any(d < 0 for d in self.degerler):
            raise ValueError("Değerler negatif olamaz.")

    @property
    def n(self) -> int:
        """Nesne sayısı."""
        return len(self.agirliklar)

    @property
    def toplam_agirlik(self) -> int:
        """Tüm nesnelerin toplam ağırlığı (kapasite ile kıyaslamak için)."""
        return sum(self.agirliklar)

    def ozet(self) -> str:
        """Örneği tek satırda tanımlar (çıktılarda ve hata mesajlarında kullanılır)."""
        return f"[{self.tur}] n={self.n}, W={self.kapasite}, tohum={self.tohum}"


@dataclass(frozen=True)
class Cozum:
    """Bir algoritmanın ürettiği çözüm.

    secilenler: çantaya konan nesnelerin (0 tabanlı) indeksleri, artan sırada.
    istatistik: algoritmaya özgü sayaçlar (ziyaret edilen düğüm, hesaplanan durum vb.).
    """

    yontem: str
    toplam_deger: int
    toplam_agirlik: int
    secilenler: tuple[int, ...]
    istatistik: dict = field(default_factory=dict, compare=False)

    @staticmethod
    def olustur(problem: Problem, yontem: str, secilenler, istatistik: dict | None = None) -> "Cozum":
        """Seçilen indekslerden toplamları yeniden hesaplayarak çözüm nesnesi kurar.

        Toplamların algoritmanın kendi sayaçlarından değil, seçimden hesaplanması
        çözümün her zaman kendi içinde tutarlı olmasını garanti eder.
        """
        secim = tuple(sorted(secilenler))
        toplam_deger = sum(problem.degerler[i] for i in secim)
        toplam_agirlik = sum(problem.agirliklar[i] for i in secim)
        return Cozum(yontem, toplam_deger, toplam_agirlik, secim, dict(istatistik or {}))

    def gecerli_mi(self, problem: Problem) -> bool:
        """Çözüm uygun mu? (indeksler geçerli ve tekil, kapasite aşılmamış, toplamlar doğru)"""
        # 1) Her indeks aralıkta olmalı ve bir nesne en fazla bir kez seçilmeli (0/1 kısıtı)
        if len(set(self.secilenler)) != len(self.secilenler):
            return False
        if any(not 0 <= i < problem.n for i in self.secilenler):
            return False

        # 2) Bildirilen toplamlar seçimle uyuşmalı ve kapasite aşılmamalı
        agirlik = sum(problem.agirliklar[i] for i in self.secilenler)
        deger = sum(problem.degerler[i] for i in self.secilenler)
        return agirlik == self.toplam_agirlik and deger == self.toplam_deger and agirlik <= problem.kapasite
