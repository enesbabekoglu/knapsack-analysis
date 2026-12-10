"""
Analiz: oran tabloları ve grafikler
===================================

sonuclar/olcumler.csv dosyasını okuyup şunları üretir:

Tablolar (sonuclar/tablolar/, hem .csv hem .md):
    sure_ozeti          Her (ölçek, yöntem, tür, n, W) için ortalama/std/min/maks süre
    oran_tablosu        Ölçülen süre / öngörülen fonksiyon  (2^n, n·log2 n, n·W)
    dp_izgara_orani     DP süresi / (n·W) - büyük ölçekli n × W ızgarasının tamamı
    acgozlu_sapma       Açgözlü çözümün en iyiden yüzde sapması (ort., maks., en iyiyi bulma)
    geri_izleme_dugum   Geri izlemede ziyaret edilen düğüm sayısı ve tam ağaca oranı
    dp_bellekleme_durum Belleklemenin hesapladığı durum sayısı ve durum başına süre
    ampirik_us          Log-log regresyonla ölçülen büyüme üssü (kuramsal: 1)

Grafikler (sonuclar/grafikler/):
    sure_n_iliskisiz.png, sure_n_guclu_iliskili.png   Süre-n (her girdi türü için)
    oran_grafigi.png                                   Süre / öngörülen fonksiyon
    dp_sure_nW.png                                     DP süresi - n·W
    acgozlu_sapma.png                                  Açgözlü sapma - n
    geri_izleme_dugum.png                              Geri izleme düğüm sayısı - n
"""

from __future__ import annotations

import csv
import math
import statistics
from collections import defaultdict

from sirt_cantasi import TUR_ETIKETLERI
from sirt_cantasi.algoritmalar import YONTEMLER

from .ayarlar import GIRDI_TURLERI, GRAFIK_KLASORU, OLCUM_DOSYASI, TABLO_KLASORU

# --- Görsel kimlik: her yöntemin rengi ve işaretçisi bütün grafiklerde aynıdır ----------
# Kategorik renkler sabit sırayla atanır (renk körlüğüne göre doğrulanmış paletin ilk 5'i).
YONTEM_RENK = {
    "kaba_kuvvet": "#257de0",     # mavi
    "acgozlu": "#f47230",         # turuncu
    "geri_izleme": "#00b894",     # su yeşili
    "dp_bellekleme": "#f2a600",   # sarı
    "dp_tablolu": "#ee7fac",      # pembe
}
YONTEM_ISARET = {"kaba_kuvvet": "o", "acgozlu": "s", "geri_izleme": "^", "dp_bellekleme": "D", "dp_tablolu": "v"}
TUR_RENK = {"iliskisiz": "#257de0", "guclu_iliskili": "#f47230"}
TUR_ISARET = {"iliskisiz": "o", "guclu_iliskili": "s"}

# Öngörülen (kuramsal) fonksiyonlar: oran = ölçülen süre / f(n, W)
ONGORULEN = {
    "kaba_kuvvet": ("2^n", lambda n, W: 2.0 ** n),
    "geri_izleme": ("2^n (en kötü)", lambda n, W: 2.0 ** n),
    "acgozlu": ("n·log2 n", lambda n, W: n * math.log2(n)),
    "dp_bellekleme": ("n·W", lambda n, W: float(n * W)),
    "dp_tablolu": ("n·W", lambda n, W: float(n * W)),
}


# --- Veri okuma ve gruplama --------------------------------------------------------------

def olcumleri_oku() -> list[dict]:
    """CSV'yi okur, sayısal sütunları uygun türe çevirir."""
    tamsayi = ("n", "W", "tekrar", "tohum", "deger", "en_iyi_deger",
               "ziyaret_edilen_dugum", "sinir_budamasi", "hesaplanan_durum", "tablo_boyutu")
    satirlar = []
    with open(OLCUM_DOSYASI, encoding="utf-8") as dosya:
        for s in csv.DictReader(dosya):
            for alan in tamsayi:
                s[alan] = int(s[alan]) if s[alan] != "" else None
            s["sure_sn"] = float(s["sure_sn"])
            s["sapma_yuzde"] = float(s["sapma_yuzde"])
            # Gruplama etiketi: W = Σw/2 kuralında her örneğin W'si farklıdır, hepsi tek grupta toplanır
            s["W_etiket"] = "Σw/2" if s["kapasite_kurali"] == "yarim" else s["W"]
            satirlar.append(s)
    return satirlar


def grupla(satirlar: list[dict], *anahtarlar: str) -> dict[tuple, list[dict]]:
    """Satırları verilen sütun değerlerine göre gruplar (sıra korunur)."""
    gruplar: dict[tuple, list[dict]] = defaultdict(list)
    for s in satirlar:
        gruplar[tuple(s[a] for a in anahtarlar)].append(s)
    return gruplar


def ortalama(degerler) -> float:
    """Boş olmayan bir dizinin aritmetik ortalaması (boşsa NaN)."""
    degerler = list(degerler)
    return statistics.fmean(degerler) if degerler else float("nan")


def std(degerler) -> float:
    """Örneklem standart sapması (tek ölçümde 0)."""
    degerler = list(degerler)
    return statistics.stdev(degerler) if len(degerler) > 1 else 0.0


# --- Tablo yazımı ------------------------------------------------------------------------

def tablo_kaydet(ad: str, basliklar: list[str], satirlar: list[list]) -> None:
    """Tabloyu hem CSV hem Markdown olarak sonuclar/tablolar/ altına yazar."""
    TABLO_KLASORU.mkdir(parents=True, exist_ok=True)
    with open(TABLO_KLASORU / f"{ad}.csv", "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(basliklar)
        yazici.writerows(satirlar)

    md = ["| " + " | ".join(basliklar) + " |", "|" + "---|" * len(basliklar)]
    md += ["| " + " | ".join(str(h) for h in satir) + " |" for satir in satirlar]
    (TABLO_KLASORU / f"{ad}.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def g(x: float, basamak: int = 4) -> str:
    """Sayıyı anlamlı basamakla kısa yazar (tablolarda okunurluk için)."""
    return f"{x:.{basamak}g}"


# --- Tablolar ----------------------------------------------------------------------------

def sure_ozeti(satirlar: list[dict]) -> None:
    """Her deney noktası için süre istatistikleri."""
    tablo = []
    for (olcek, yontem, tur, n, W), grup in grupla(
            satirlar, "olcek", "yontem", "tur", "n", "W_etiket").items():
        sureler = [s["sure_sn"] for s in grup]
        tablo.append([olcek, yontem, tur, n, W, len(grup),
                      g(ortalama(sureler)), g(std(sureler)), g(min(sureler)), g(max(sureler))])
    tablo_kaydet("sure_ozeti", ["olcek", "yontem", "tur", "n", "W", "ornek_sayisi",
                                "ortalama_sn", "std_sn", "min_sn", "maks_sn"], tablo)


def w10n_noktalari(satirlar: list[dict]) -> list[dict]:
    """W = 10n kuralıyla alınmış ölçümler (küçük ölçek + büyük ölçek köşegeni)."""
    return [s for s in satirlar if s["kapasite_kurali"] == "10n"]


def oran_tablosu(satirlar: list[dict]) -> dict:
    """Süre / öngörülen fonksiyon oranı (ns cinsinden), W = 10n noktalarında."""
    tablo, veri = [], {}
    for (yontem, tur, n, W), grup in sorted(grupla(w10n_noktalari(satirlar), "yontem", "tur", "n", "W").items(),
                                            key=lambda kv: (list(YONTEMLER).index(kv[0][0]), kv[0][1], kv[0][2])):
        etiket, f = ONGORULEN[yontem]
        sure = ortalama(s["sure_sn"] for s in grup)
        oran_ns = sure / f(n, W) * 1e9
        veri[(yontem, tur, n)] = oran_ns
        tablo.append([YONTEMLER[yontem][1], TUR_ETIKETLERI[tur], n, W, etiket,
                      g(f(n, W)), g(sure), g(oran_ns)])
    tablo_kaydet("oran_tablosu", ["Yöntem", "Girdi türü", "n", "W", "Öngörülen f",
                                  "f değeri", "Ort. süre (s)", "Süre/f (ns)"], tablo)
    return veri


def dp_izgara_orani(satirlar: list[dict]) -> None:
    """Büyük ölçekli n × W ızgarasının tamamında DP süresi / (n·W)."""
    tablo = []
    buyuk = [s for s in satirlar if s["olcek"] == "buyuk" and s["yontem"].startswith("dp_")]
    for (yontem, tur, n, W), grup in sorted(grupla(buyuk, "yontem", "tur", "n", "W").items()):
        sure = ortalama(s["sure_sn"] for s in grup)
        durum = ortalama(s["hesaplanan_durum"] for s in grup) if yontem == "dp_bellekleme" else None
        tablo.append([YONTEMLER[yontem][1], TUR_ETIKETLERI[tur], n, W, n * W, g(sure),
                      g(sure / (n * W) * 1e9),
                      "" if durum is None else f"%{100 * durum / ((n + 1) * (W + 1)):.1f}"])
    tablo_kaydet("dp_izgara_orani", ["Yöntem", "Girdi türü", "n", "W", "n·W", "Ort. süre (s)",
                                     "Süre/(n·W) (ns)", "Hesaplanan durum / tablo"], tablo)


def acgozlu_sapma(satirlar: list[dict]) -> None:
    """Açgözlü çözümün en iyi değerden yüzde sapması."""
    tablo = []
    ac = [s for s in satirlar if s["yontem"] == "acgozlu"]
    for (olcek, tur, n, W), grup in sorted(
            grupla(ac, "olcek", "tur", "n", "W_etiket").items(),
            key=lambda kv: (["kucuk", "buyuk", "ek"].index(kv[0][0]), kv[0][1], kv[0][2], str(kv[0][3]).zfill(6))):
        sapmalar = [s["sapma_yuzde"] for s in grup]
        en_iyi_sayisi = sum(1 for x in sapmalar if x == 0)
        tablo.append([olcek, TUR_ETIKETLERI[tur], n, W,
                      g(ortalama(sapmalar), 3), g(max(sapmalar), 3), f"{en_iyi_sayisi}/{len(grup)}"])
    tablo_kaydet("acgozlu_sapma", ["Ölçek", "Girdi türü", "n", "W", "Ort. sapma (%)",
                                   "Maks. sapma (%)", "En iyiyi buldu"], tablo)


def geri_izleme_dugum(satirlar: list[dict]) -> None:
    """Geri izlemede ziyaret edilen düğüm sayısı; tam karar ağacı 2^(n+1) - 1 düğümdür."""
    tablo = []
    bt = [s for s in satirlar if s["yontem"] == "geri_izleme"]
    for (kural, tur, n), grup in sorted(grupla(bt, "kapasite_kurali", "tur", "n").items()):
        dugumler = [s["ziyaret_edilen_dugum"] for s in grup]
        tam_agac = 2 ** (n + 1) - 1
        tablo.append(["W = 10n" if kural == "10n" else "W = Σw/2", TUR_ETIKETLERI[tur], n, len(grup),
                      g(ortalama(dugumler)), max(dugumler), g(tam_agac), g(ortalama(dugumler) / tam_agac, 3),
                      g(ortalama(s["sure_sn"] for s in grup))])
    tablo_kaydet("geri_izleme_dugum", ["Kapasite", "Girdi türü", "n", "Örnek", "Ort. düğüm", "Maks. düğüm",
                                       "Tam ağaç 2^(n+1)-1", "Ort. düğüm / tam ağaç", "Ort. süre (s)"], tablo)


def dp_bellekleme_durum(satirlar: list[dict]) -> dict:
    """Belleklemenin tablonun ne kadarını hesapladığı ve hesaplanan durum başına süre (W = 10n)."""
    tablo, veri = [], {}
    memo = [s for s in w10n_noktalari(satirlar) if s["yontem"] == "dp_bellekleme"]
    for (tur, n, W), grup in sorted(grupla(memo, "tur", "n", "W").items()):
        durum = ortalama(s["hesaplanan_durum"] for s in grup)
        sure = ortalama(s["sure_sn"] for s in grup)
        tablo_boyu = (n + 1) * (W + 1)
        veri[("dp_bellekleme", tur, n)] = sure / durum * 1e9
        tablo.append([TUR_ETIKETLERI[tur], n, W, tablo_boyu, round(durum), f"%{100 * durum / tablo_boyu:.1f}",
                      g(sure / (n * W) * 1e9), g(sure / durum * 1e9)])
    tablo_kaydet("dp_bellekleme_durum", ["Girdi türü", "n", "W", "Tablo (n+1)(W+1)", "Hesaplanan durum",
                                         "Hesaplanan / tablo", "Süre/(n·W) (ns)", "Süre/durum (ns)"], tablo)
    return veri


def ampirik_us(satirlar: list[dict]) -> None:
    """Log-log doğrusal regresyonla ölçülen büyüme üssünü kuramsal üsle karşılaştırır.

    * Kaba kuvvet : log2(süre) = a + b·n            → b ≈ 1 ise süre her yeni nesnede yaklaşık 2 katına çıkar
    * Açgözlü     : log(süre)  = a + b·log(n·log n)  → b ≈ 1 beklenir (n ≥ 100)
    * DP          : log(süre)  = a + b·log(n·W)      → b ≈ 1 beklenir (16 noktalı ızgara)
    """
    tablo = []

    def egim(xs, ys):
        """En küçük kareler doğrusunun eğimi (log-log büyüme üssü)."""
        return statistics.linear_regression(xs, ys).slope

    for tur in GIRDI_TURLERI:
        # Kaba kuvvet: n = 15..25 (küçük n'de sabit giderler baskın)
        bf = grupla([s for s in satirlar if s["yontem"] == "kaba_kuvvet" and s["tur"] == tur and s["n"] >= 15], "n")
        xs = sorted(k[0] for k in bf)
        b = egim(xs, [math.log2(ortalama(s["sure_sn"] for s in bf[(n,)])) for n in xs])
        tablo.append(["Kaba kuvvet", TUR_ETIKETLERI[tur], f"n = {xs[0]}-{xs[-1]}", "log2 t ~ n",
                      "1 (süre ×2 / nesne)", f"{b:.3f} (süre ×{2 ** b:.2f} / nesne)"])

        # Açgözlü: büyük ölçek, W = 10n
        ac = grupla([s for s in w10n_noktalari(satirlar) if s["yontem"] == "acgozlu" and s["tur"] == tur
                     and s["n"] >= 100], "n")
        xs = sorted(k[0] for k in ac)
        b = egim([math.log(n * math.log2(n)) for n in xs], [math.log(ortalama(s["sure_sn"] for s in ac[(n,)])) for n in xs])
        tablo.append(["Açgözlü", TUR_ETIKETLERI[tur], "n = 100-1.000", "log t ~ log(n log n)", "1", f"{b:.3f}"])

        # DP: büyük ölçekli ızgaranın 16 noktası
        for yontem in ("dp_bellekleme", "dp_tablolu"):
            dp = grupla([s for s in satirlar if s["yontem"] == yontem and s["tur"] == tur and s["olcek"] == "buyuk"],
                        "n", "W")
            anahtarlar = sorted(dp)
            b = egim([math.log(n * W) for n, W in anahtarlar],
                     [math.log(ortalama(s["sure_sn"] for s in dp[k])) for k in anahtarlar])
            tablo.append([YONTEMLER[yontem][1], TUR_ETIKETLERI[tur], "16 (n, W) noktası", "log t ~ log(n·W)",
                          "1", f"{b:.3f}"])
    tablo_kaydet("ampirik_us", ["Yöntem", "Girdi türü", "Veri", "Model", "Kuramsal eğim", "Ölçülen eğim"], tablo)


# --- Grafikler ---------------------------------------------------------------------------

def _matplotlib():
    """Matplotlib'i ekransız (Agg) modda ve ortak stil ayarlarıyla yükler."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "DejaVu Sans",        # Türkçe karakterleri destekler
        "font.size": 10,
        "axes.unicode_minus": False,         # eksen etiketlerinde normal tire (-)
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#888888",
        "axes.grid": True,
        "grid.color": "#e6e6e6",
        "grid.linewidth": 0.8,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "legend.frameon": False,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
    })
    return plt


def _kaydet(plt, sekil, ad: str) -> None:
    """Şekli beyaz zeminle grafikler klasörüne kaydedip belleği boşaltır."""
    GRAFIK_KLASORU.mkdir(parents=True, exist_ok=True)
    sekil.savefig(GRAFIK_KLASORU / ad, facecolor="white")
    plt.close(sekil)


def sure_n_grafikleri(satirlar: list[dict]) -> None:
    """Her girdi türü için süre-n grafiği (log-log), W = 10n, beş yöntem."""
    plt = _matplotlib()
    veri = w10n_noktalari(satirlar)
    for tur in GIRDI_TURLERI:
        sekil, eksen = plt.subplots(figsize=(8.2, 5.2))
        for yontem in YONTEMLER:
            gruplar = grupla([s for s in veri if s["tur"] == tur and s["yontem"] == yontem], "n")
            if not gruplar:
                continue
            nler = sorted(k[0] for k in gruplar)
            ort = [ortalama(s["sure_sn"] for s in gruplar[(n,)]) for n in nler]
            alt = [min(s["sure_sn"] for s in gruplar[(n,)]) for n in nler]
            ust = [max(s["sure_sn"] for s in gruplar[(n,)]) for n in nler]
            renk = YONTEM_RENK[yontem]
            # Ortalama çizgisi + en küçük-en büyük ölçüm bandı (5 farklı örnek)
            eksen.plot(nler, ort, color=renk, marker=YONTEM_ISARET[yontem], markersize=5,
                       linewidth=2, label=YONTEMLER[yontem][1])
            eksen.fill_between(nler, alt, ust, color=renk, alpha=0.15, linewidth=0)

        # Ödevdeki üst sınırlar: kaba kuvvet n = 25, geri izleme n = 50 (yazılar eksenin alt kenarında)
        for sinir, yazi in ((25, "kaba kuvvet sınırı (n = 25)"), (50, "geri izleme sınırı (n = 50)")):
            eksen.axvline(sinir, color="#aaaaaa", linestyle=":", linewidth=1)
            eksen.text(sinir * 1.04, 0.03, yazi, rotation=90, fontsize=8, color="#666666",
                       va="bottom", transform=eksen.get_xaxis_transform(),
                       bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))

        eksen.set_xscale("log")
        eksen.set_yscale("log")
        eksen.set_xlim(4, 2500)
        eksen.set_xlabel("Nesne sayısı n (log ölçek), W = 10·n")
        eksen.set_ylabel("Ortalama süre (saniye, log ölçek)")
        eksen.set_title(f"Süre-n: {TUR_ETIKETLERI[tur]} girdiler")
        eksen.legend(loc="upper left", fontsize=8.5, title="Yöntem (bant: 5 örneğin min-maks)",
                     title_fontsize=8)
        _kaydet(plt, sekil, f"sure_n_{tur}.png")


def oran_grafigi(oranlar: dict, durum_oranlari: dict) -> None:
    """Ölçülen süre / öngörülen fonksiyon oranının n'ye göre değişimi (sabite yakınsa model doğru).

    Dördüncü panel, DP bellekleme süresini n·W yerine GERÇEKTEN hesaplanan durum sayısına böler:
    küçük n'de bellekleme tablonun yalnızca küçük bir kısmına ulaştığından süre/(n·W) yanıltıcı düşer.
    """
    plt = _matplotlib()
    paneller = [
        (oranlar, ("kaba_kuvvet",), "Kaba kuvvet: süre / 2^n", False),
        (oranlar, ("acgozlu",), "Açgözlü: süre / (n·log2 n)", True),
        (oranlar, ("dp_bellekleme", "dp_tablolu"), "DP: süre / (n·W)", True),
        (durum_oranlari, ("dp_bellekleme",), "DP (bellekleme): süre / hesaplanan durum", True),
    ]
    sekil, eksenler = plt.subplots(2, 2, figsize=(12, 8.2))
    for eksen, (kaynak, yontemler, baslik, log_x) in zip(eksenler.flat, paneller):
        for yontem in yontemler:
            for tur in GIRDI_TURLERI:
                nler = sorted(n for (y, t, n) in kaynak if y == yontem and t == tur)
                if not nler:
                    continue
                cizgi = "-" if tur == "iliskisiz" else "--"
                renk = YONTEM_RENK[yontem] if len(yontemler) > 1 else TUR_RENK[tur]
                etiket = TUR_ETIKETLERI[tur] if len(yontemler) == 1 else f"{YONTEMLER[yontem][1]} - {TUR_ETIKETLERI[tur]}"
                eksen.plot(nler, [kaynak[(yontem, tur, n)] for n in nler], cizgi, color=renk,
                           marker=TUR_ISARET[tur], markersize=4, linewidth=1.8, label=etiket)
        if log_x:
            eksen.set_xscale("log")
        eksen.set_ylim(bottom=0)
        eksen.set_title(baslik, fontsize=11)
        eksen.set_xlabel("n (log ölçek), W = 10·n" if log_x else "n, W = 10·n")
        eksen.set_ylabel("nanosaniye / birim")
        eksen.legend(fontsize=8)
    sekil.suptitle("Ölçülen süre / öngörülen fonksiyon - oranın sabitlenmesi kuramsal modeli doğrular",
                   fontsize=12, fontweight="bold")
    sekil.tight_layout()
    _kaydet(plt, sekil, "oran_grafigi.png")


def dp_sure_nW_grafigi(satirlar: list[dict]) -> None:
    """DP süresinin n·W ile doğrusal büyüdüğünü gösterir (tüm ızgara noktaları)."""
    plt = _matplotlib()
    sekil, eksen = plt.subplots(figsize=(7.6, 5))
    dp = [s for s in satirlar if s["yontem"].startswith("dp_") and s["olcek"] == "buyuk"]
    for yontem in ("dp_bellekleme", "dp_tablolu"):
        for tur in GIRDI_TURLERI:
            gruplar = grupla([s for s in dp if s["yontem"] == yontem and s["tur"] == tur], "n", "W")
            noktalar = sorted((n * W, ortalama(s["sure_sn"] for s in grup)) for (n, W), grup in gruplar.items())
            eksen.scatter([x for x, _ in noktalar], [y for _, y in noktalar], s=34,
                          color=YONTEM_RENK[yontem], marker=TUR_ISARET[tur], alpha=0.9,
                          edgecolors="white", linewidths=0.6,
                          label=f"{YONTEMLER[yontem][1]} - {TUR_ETIKETLERI[tur]}")

    # Eğimi 1 olan başvuru doğruları: log-log'da Θ(nW) bu eğimde düz bir çizgidir
    xs = [1e5, 1e7]
    for yontem in ("dp_bellekleme", "dp_tablolu"):
        gruplar = [s for s in dp if s["yontem"] == yontem]
        k = ortalama(s["sure_sn"] / (s["n"] * s["W"]) for s in gruplar)
        eksen.plot(xs, [k * x for x in xs], color=YONTEM_RENK[yontem], linewidth=1, linestyle=":",
                   label=f"eğim 1 başvuru ({YONTEMLER[yontem][1]})")
    eksen.set_xscale("log")
    eksen.set_yscale("log")
    eksen.set_xlabel("n·W (log ölçek)")
    eksen.set_ylabel("Ortalama süre (saniye, log ölçek)")
    eksen.set_title("DP süresi n·W ile doğrusal büyür (16 n×W noktası)")
    eksen.legend(fontsize=8)
    _kaydet(plt, sekil, "dp_sure_nW.png")


def acgozlu_sapma_grafigi(satirlar: list[dict]) -> None:
    """Açgözlü sapmanın n ile değişimi (W = 10n): ortalama ve en büyük sapma."""
    plt = _matplotlib()
    sekil, eksen = plt.subplots(figsize=(7.6, 4.6))
    ac = [s for s in w10n_noktalari(satirlar) if s["yontem"] == "acgozlu"]
    for tur in GIRDI_TURLERI:
        gruplar = grupla([s for s in ac if s["tur"] == tur], "n")
        nler = sorted(k[0] for k in gruplar)
        ort = [ortalama(s["sapma_yuzde"] for s in gruplar[(n,)]) for n in nler]
        mak = [max(s["sapma_yuzde"] for s in gruplar[(n,)]) for n in nler]
        eksen.plot(nler, ort, color=TUR_RENK[tur], marker=TUR_ISARET[tur], linewidth=2,
                   markersize=5, label=f"{TUR_ETIKETLERI[tur]} - ortalama")
        eksen.plot(nler, mak, color=TUR_RENK[tur], linestyle="--", linewidth=1.2,
                   label=f"{TUR_ETIKETLERI[tur]} - en büyük")
    eksen.set_xscale("log")
    eksen.set_ylim(bottom=0)
    eksen.set_xlabel("Nesne sayısı n (log ölçek), W = 10·n")
    eksen.set_ylabel("En iyiden sapma (%)")
    eksen.set_title("Açgözlü çözümün sapması n büyüdükçe azalır")
    eksen.legend(fontsize=8.5)
    _kaydet(plt, sekil, "acgozlu_sapma.png")


def geri_izleme_dugum_grafigi(satirlar: list[dict]) -> None:
    """Geri izlemenin ziyaret ettiği düğüm sayısı ile tam karar ağacının karşılaştırılması."""
    plt = _matplotlib()
    sekil, eksen = plt.subplots(figsize=(7.6, 4.8))
    bt = [s for s in satirlar if s["yontem"] == "geri_izleme"]
    for kural, cizgi in (("10n", "-"), ("yarim", "--")):
        for tur in GIRDI_TURLERI:
            gruplar = grupla([s for s in bt if s["tur"] == tur and s["kapasite_kurali"] == kural], "n")
            if not gruplar:
                continue
            nler = sorted(k[0] for k in gruplar)
            eksen.plot(nler, [ortalama(s["ziyaret_edilen_dugum"] for s in gruplar[(n,)]) for n in nler],
                       cizgi, color=TUR_RENK[tur], marker=TUR_ISARET[tur], markersize=5, linewidth=1.8,
                       label=f"{TUR_ETIKETLERI[tur]}, {'W = 10n' if kural == '10n' else 'W = Σw/2'}")
    nler = list(range(5, 51))
    eksen.plot(nler, [2 ** (n + 1) - 1 for n in nler], color="#999999", linewidth=1.2, linestyle=":",
               label="Tam karar ağacı 2^(n+1) - 1")
    eksen.set_yscale("log")
    eksen.set_xlabel("Nesne sayısı n")
    eksen.set_ylabel("Ortalama ziyaret edilen düğüm (log ölçek)")
    eksen.set_title("Geri izleme: budama ağacın çok küçük bir kısmını gezer")
    eksen.legend(fontsize=8)
    _kaydet(plt, sekil, "geri_izleme_dugum.png")


# --- Giriş noktası -----------------------------------------------------------------------

def analizi_calistir() -> int:
    """Tüm tabloları ve grafikleri üretir."""
    if not OLCUM_DOSYASI.exists():
        print("Ölçüm dosyası bulunamadı. Önce `python main.py deney` çalıştırın.")
        return 1

    satirlar = olcumleri_oku()
    print(f"{len(satirlar)} ölçüm satırı okundu.")

    # Tablolar
    sure_ozeti(satirlar)
    oranlar = oran_tablosu(satirlar)
    dp_izgara_orani(satirlar)
    acgozlu_sapma(satirlar)
    geri_izleme_dugum(satirlar)
    durum_oranlari = dp_bellekleme_durum(satirlar)
    ampirik_us(satirlar)
    print(f"Tablolar yazıldı: {TABLO_KLASORU}")

    # Grafikler (matplotlib gerekir)
    try:
        sure_n_grafikleri(satirlar)
        oran_grafigi(oranlar, durum_oranlari)
        dp_sure_nW_grafigi(satirlar)
        acgozlu_sapma_grafigi(satirlar)
        geri_izleme_dugum_grafigi(satirlar)
        print(f"Grafikler çizildi: {GRAFIK_KLASORU}")
    except ImportError:
        print("matplotlib kurulu değil; grafikler atlandı (pip install -r requirements.txt).")
    return 0
