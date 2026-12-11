"""
Gerçek seçim problemi: Sprint planlama (Fresh Drop LiveOps backlog'u)
====================================================================

Bir mobil oyun ekibi (Mobiza Games, "Fresh Drop: Triple Match") iki haftalık
sprintte backlog'daki 36 aday işten hangilerini yapacağına karar vermelidir.
Ekibin zamanı sınırlıdır; her işin bir eforu ve oyuna katacağı bir değeri vardır.

0/1 sırt çantası modeli:
    Nesne         = backlog'daki aday iş (36 adet, uygulama/veri/fresh_drop_backlog.csv)
    Ağırlık  w_i  = işin tahmini eforu (kişi-saat)
    Değer    v_i  = işin iş değeri puanı (1-100; oyuncu deneyimi, gelir ve LiveOps etkisi)
    Kapasite W    = sprintte ayrılabilecek toplam kişi-saat (varsayılan 240 = 3 kişi × 80 saat)
    Karar    x_i  ∈ {0, 1}: iş bu sprinte alınır mı?
    Amaç          : en büyükle  Σ v_i·x_i
    Kısıt         : Σ w_i·x_i ≤ W

Neden 0/1 (kesirli değil)? Yarım kalan bir özellik yayınlanamaz, yani değer üretmez.
Literatürde bu problem "Next Release Problem" olarak bilinir (Bagnall vd., 2001);
bağımlılıksız tek kaynaklı hali tam olarak 0/1 sırt çantasıdır.

Not: Efor ve değer sayıları bu çalışma için hazırlanmış TEMSİLİ tahminlerdir.
Gerçek sprintte ekip tahminleri CSV dosyasına yazılarak aynı kod çalıştırılabilir.

Karşılaştırılan çözümler:
    DP (tablolu)       → en iyi çözüm (referans)
    Geri izleme        → en iyi çözüm (bağımsız ikinci kesin yöntem; n = 36 ≤ 50)
    Açgözlü            → değer/efor oranına göre seçim
    Değer öncelikli    → sezgisel: "en değerli işi önce al" (ekiplerin sık yaptığı)
"""

from __future__ import annotations

import csv
from pathlib import Path

from sirt_cantasi import Cozum, Problem
from sirt_cantasi.algoritmalar import acgozlu, dp_tablolu, geri_izleme
from sirt_cantasi.yardimcilar import sure_bicimle, sure_olc, tablo_yazdir

UYGULAMA_KLASORU = Path(__file__).resolve().parent
VERI_DOSYASI = UYGULAMA_KLASORU / "veri" / "fresh_drop_backlog.csv"
CIKTI_KLASORU = UYGULAMA_KLASORU.parent / "sonuclar" / "uygulama"

VARSAYILAN_KAPASITE = 240                                   # 3 geliştirici × 80 verimli saat
KAPASITE_TARAMASI = (80, 120, 160, 200, 240, 280, 320, 400)  # Duyarlılık analizi için kapasiteler


# --- Veri ve model -----------------------------------------------------------------------

def backlog_oku(yol: Path = VERI_DOSYASI) -> list[dict]:
    """Backlog CSV dosyasını okur; efor ve değer sütunlarını tamsayıya çevirir."""
    with open(yol, encoding="utf-8") as dosya:
        gorevler = list(csv.DictReader(dosya))
    for g in gorevler:
        g["efor_saat"] = int(g["efor_saat"])
        g["deger_puani"] = int(g["deger_puani"])
    return gorevler


def problem_olustur(gorevler: list[dict], kapasite: int) -> Problem:
    """Backlog'u 0/1 sırt çantası örneğine dönüştürür (nesne i = görev i)."""
    return Problem(agirliklar=[g["efor_saat"] for g in gorevler],
                   degerler=[g["deger_puani"] for g in gorevler],
                   kapasite=kapasite, tur="sprint_planlama")


def deger_oncelikli(problem: Problem) -> Cozum:
    """Sezgisel karşılaştırma: işleri yalnızca değere göre sıralayıp sığanı alır."""
    sira = sorted(range(problem.n), key=lambda i: problem.degerler[i], reverse=True)
    kalan, secilenler = problem.kapasite, []
    for i in sira:
        if problem.agirliklar[i] <= kalan:
            secilenler.append(i)
            kalan -= problem.agirliklar[i]
    return Cozum.olustur(problem, "Değer öncelikli", secilenler)


def milp_ile_dogrula(problem: Problem) -> int | None:
    """SciPy kuruluysa en iyi değeri MILP çözücüsüyle bağımsız olarak doğrular (yalnızca kontrol)."""
    try:
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, milp
    except ImportError:
        return None
    sonuc = milp(c=-np.array(problem.degerler, dtype=float),
                 constraints=LinearConstraint(np.array([problem.agirliklar], dtype=float), -np.inf, problem.kapasite),
                 integrality=np.ones(problem.n), bounds=Bounds(0, 1))
    return round(-sonuc.fun)


def cozumleri_hesapla(problem: Problem) -> dict[str, tuple[float, Cozum]]:
    """Dört çözümü süreleriyle birlikte hesaplar."""
    return {
        "en_iyi": sure_olc(dp_tablolu, problem, en_az_sure=0.02),
        "geri_izleme": sure_olc(geri_izleme, problem, en_az_sure=0.02),
        "acgozlu": sure_olc(acgozlu, problem, en_az_sure=0.02),
        "deger_oncelikli": sure_olc(deger_oncelikli, problem, en_az_sure=0.02),
    }


def sapma(en_iyi: int, deger: int) -> float:
    """En iyi değerden yüzde sapma."""
    return 0.0 if en_iyi == 0 else 100.0 * (en_iyi - deger) / en_iyi


# --- Raporlama ---------------------------------------------------------------------------

def ana_senaryoyu_yazdir(gorevler: list[dict], problem: Problem, cozumler: dict) -> None:
    """Varsayılan kapasitede seçimleri yan yana gösterir ve CSV'ye yazar."""
    en_iyi = cozumler["en_iyi"][1]
    ac = cozumler["acgozlu"][1]

    # 1) Yöntem özeti
    satirlar = []
    for anahtar, ad in (("en_iyi", "DP (en iyi)"), ("geri_izleme", "Geri izleme (en iyi)"),
                        ("acgozlu", "Açgözlü (oran)"), ("deger_oncelikli", "Değer öncelikli")):
        sure, c = cozumler[anahtar]
        satirlar.append((ad, c.toplam_deger, f"{c.toplam_agirlik}/{problem.kapasite}",
                         len(c.secilenler), f"%{sapma(en_iyi.toplam_deger, c.toplam_deger):.2f}",
                         sure_bicimle(sure)))
    print(tablo_yazdir(("Çözüm", "Toplam değer", "Efor (saat)", "İş sayısı", "Sapma", "Süre"), satirlar,
                       baslik=f"\nSprint kapasitesi W = {problem.kapasite} saat, {problem.n} aday iş"))

    # 2) İki çözümün ayrıştığı işler (karar farkı nerede?)
    secim_en_iyi, secim_ac = set(en_iyi.secilenler), set(ac.secilenler)
    farkli = sorted(secim_en_iyi ^ secim_ac, key=lambda i: -gorevler[i]["deger_puani"] / gorevler[i]["efor_saat"])
    satirlar = [(gorevler[i]["kod"], gorevler[i]["gorev"], gorevler[i]["efor_saat"], gorevler[i]["deger_puani"],
                 f"{gorevler[i]['deger_puani'] / gorevler[i]['efor_saat']:.2f}",
                 "✓" if i in secim_ac else "", "✓" if i in secim_en_iyi else "")
                for i in farkli]
    print(tablo_yazdir(("Kod", "Görev", "Efor", "Değer", "Oran", "Açgözlü", "En iyi"), satirlar,
                       baslik="\nAçgözlü ile en iyi çözümün ayrıştığı işler"))
    print(f"Ortak seçilen iş sayısı: {len(secim_en_iyi & secim_ac)}  |  "
          f"Açgözlünün boş bıraktığı kapasite: {problem.kapasite - ac.toplam_agirlik} saat, "
          f"en iyinin: {problem.kapasite - en_iyi.toplam_agirlik} saat")

    # 3) Tüm işlerin seçim durumunu CSV'ye yaz (rapor tablosu için)
    CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)
    with open(CIKTI_KLASORU / f"secimler_W{problem.kapasite}.csv", "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(["kod", "gorev", "kategori", "efor_saat", "deger_puani", "oran",
                         "acgozlu", "en_iyi", "deger_oncelikli"])
        secim_deger = set(cozumler["deger_oncelikli"][1].secilenler)
        for i, g in enumerate(gorevler):
            yazici.writerow([g["kod"], g["gorev"], g["kategori"], g["efor_saat"], g["deger_puani"],
                             f"{g['deger_puani'] / g['efor_saat']:.3f}",
                             int(i in secim_ac), int(i in secim_en_iyi), int(i in secim_deger)])


def kapasite_taramasi(gorevler: list[dict]) -> list[dict]:
    """Farklı sprint kapasitelerinde açgözlü ve sezgisel çözümün en iyiden sapmasını ölçer."""
    sonuc = []
    for W in KAPASITE_TARAMASI:
        problem = problem_olustur(gorevler, W)
        en_iyi = dp_tablolu(problem)
        bt = geri_izleme(problem)
        ac = acgozlu(problem)
        dg = deger_oncelikli(problem)
        if bt.toplam_deger != en_iyi.toplam_deger:      # İki kesin yöntem birbirini tutmalı
            raise RuntimeError(f"W={W}: geri izleme ve DP uyuşmuyor")
        sonuc.append({"W": W, "en_iyi": en_iyi.toplam_deger, "acgozlu": ac.toplam_deger,
                      "deger_oncelikli": dg.toplam_deger,
                      "acgozlu_sapma": sapma(en_iyi.toplam_deger, ac.toplam_deger),
                      "deger_oncelikli_sapma": sapma(en_iyi.toplam_deger, dg.toplam_deger),
                      "acgozlu_bos": W - ac.toplam_agirlik, "en_iyi_bos": W - en_iyi.toplam_agirlik,
                      "milp": milp_ile_dogrula(problem)})
    return sonuc


def taramayi_yazdir(tarama: list[dict]) -> None:
    """Kapasite taramasını tablo olarak yazar ve CSV'ye kaydeder."""
    satirlar = [(r["W"], r["en_iyi"], r["acgozlu"], f"%{r['acgozlu_sapma']:.2f}", r["deger_oncelikli"],
                 f"%{r['deger_oncelikli_sapma']:.2f}", "-" if r["milp"] is None else
                 ("✓" if r["milp"] == r["en_iyi"] else "✗")) for r in tarama]
    print(tablo_yazdir(("W (saat)", "En iyi", "Açgözlü", "Sapma", "Değer önc.", "Sapma", "MILP doğrulama"),
                       satirlar, baslik="\nKapasite taraması (duyarlılık analizi)"))
    with open(CIKTI_KLASORU / "kapasite_taramasi.csv", "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=list(tarama[0]))
        yazici.writeheader()
        yazici.writerows(tarama)


def tarama_grafigi(tarama: list[dict]) -> None:
    """Kapasiteye göre toplam değer ve sapma grafiği (iki ayrı panel, tek eksenli)."""
    try:
        from deneyler.analiz import _matplotlib
        plt = _matplotlib()
    except ImportError:
        print("matplotlib kurulu değil: kapasite taraması grafiği atlandı.")
        return
    W =[r["W"] for r in tarama]
    sekil, (sol, sag) = plt.subplots(1, 2, figsize=(12, 4.4))

    # Sol panel: toplam değer
    for anahtar, ad, renk, isaret in (("en_iyi", "En iyi (DP)", "#257de0", "o"),
                                      ("acgozlu", "Açgözlü (oran)", "#f47230", "s"),
                                      ("deger_oncelikli", "Değer öncelikli", "#00b894", "^")):
        sol.plot(W, [r[anahtar] for r in tarama], color=renk, marker=isaret, linewidth=2, markersize=5, label=ad)
    sol.set_xlabel("Sprint kapasitesi W (kişi-saat)")
    sol.set_ylabel("Toplam iş değeri puanı")
    sol.set_title("Seçilen işlerin toplam değeri")
    sol.legend(fontsize=8.5)

    # Sağ panel: en iyiden sapma (yan yana çubuklar)
    genislik = 14
    sag.bar([w - genislik / 2 for w in W], [r["acgozlu_sapma"] for r in tarama], width=genislik,
            color="#f47230", label="Açgözlü (oran)")
    sag.bar([w + genislik / 2 for w in W], [r["deger_oncelikli_sapma"] for r in tarama], width=genislik,
            color="#00b894", label="Değer öncelikli")
    for r in tarama:
        sag.annotate(f"{r['acgozlu_sapma']:.1f}", (r["W"] - genislik / 2, r["acgozlu_sapma"]),
                     xytext=(0, 3), textcoords="offset points", ha="center", fontsize=7.5, color="#333333")
    sag.set_xticks(W)
    sag.set_xlabel("Sprint kapasitesi W (kişi-saat)")
    sag.set_ylabel("En iyiden sapma (%)")
    sag.set_title("Sezgisel çözümlerin kaybı")
    sag.legend(fontsize=8.5)
    sekil.tight_layout()
    sekil.savefig(CIKTI_KLASORU / "kapasite_taramasi.png", facecolor="white")
    plt.close(sekil)


# --- Giriş noktası -----------------------------------------------------------------------

def uygulamayi_calistir(kapasite: int | None = None) -> int:
    """Ana senaryoyu ve kapasite taramasını çalıştırır."""
    kapasite = kapasite or VARSAYILAN_KAPASITE
    gorevler = backlog_oku()
    problem = problem_olustur(gorevler, kapasite)
    print(f"Backlog: {problem.n} iş, toplam efor {problem.toplam_agirlik} saat, "
          f"toplam değer {sum(problem.degerler)} puan")

    # Ana senaryo
    cozumler = cozumleri_hesapla(problem)
    if cozumler["geri_izleme"][1].toplam_deger != cozumler["en_iyi"][1].toplam_deger:
        raise RuntimeError("Geri izleme ve DP aynı en iyi değeri bulmalıydı.")
    ana_senaryoyu_yazdir(gorevler, problem, cozumler)
    dogrulama = milp_ile_dogrula(problem)
    if dogrulama is not None:
        durum = "AYNI ✓" if dogrulama == cozumler["en_iyi"][1].toplam_deger else "FARKLI ✗"
        print(f"SciPy MILP doğrulaması: en iyi değer {dogrulama} → {durum}")

    # Duyarlılık analizi
    tarama = kapasite_taramasi(gorevler)
    taramayi_yazdir(tarama)
    tarama_grafigi(tarama)
    print(f"\nÇıktılar: {CIKTI_KLASORU}")
    return 0
