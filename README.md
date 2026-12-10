# 0/1 Sırt Çantası Problemi - Dört Tasarım Paradigması

Algoritma Analizi dersi proje çalışması (Konu 2). 0/1 sırt çantası problemi
**kaba kuvvet**, **açgözlü**, **budamalı geri izleme** ve **dinamik programlama**
(yukarıdan aşağı bellekleme + aşağıdan yukarı tablo) ile çözülür; yaklaşımlar
kuramsal ve deneysel olarak karşılaştırılır.

| Yaklaşım | Zaman | Ek bellek | En iyiyi garanti eder mi? |
|---|---|---|---|
| Kaba kuvvet (Gray kodu) | Θ(2^n) | Θ(n) | Evet |
| Açgözlü (değer/ağırlık) | Θ(n log n) | Θ(n) | Hayır |
| Geri izleme (kesirli üst sınır) | En kötü O(2^n log n) | Θ(n) | Evet |
| DP - bellekleme | O(nW) | Θ(nW) | Evet |
| DP - tablolu | Θ(nW) | Θ(nW) | Evet |

---

## Hızlı başlangıç: tek tıkla çalıştırma

Python 3.10+ kuruluysa başka bir şey yapmanıza gerek yoktur:

| İşletim sistemi | Yapılacak |
|---|---|
| **macOS** | Finder'da `Calistir.command` dosyasına çift tıklayın. (İlk seferde macOS izin isterse: sağ tık → **Aç**.) |
| **Windows** | Gezgin'de `Calistir.bat` dosyasına çift tıklayın. |
| Terminal | `python main.py` (argümansız çalıştırınca aynı menü açılır) |

Başlatıcı, gerekli paketler (matplotlib, scipy) kurulu değilse ilk çalıştırmada bunları projeye özel
`.venv` klasörüne kurar, ardından numaralı menüyü açar:

```
  1) Otomatik testleri çalıştır                    (yaklaşık 5 sn)
  2) Açgözlü karşı örneklerini göster              (anında)
  3) Bir rastgele örneği beş yöntemle çöz          (yaklaşık 1 sn)
  4) Sprint planlama uygulamasını çalıştır         (yaklaşık 2 sn)
  5) Hızlı deney + analiz (kurulum kontrolü)       (yaklaşık 30 sn)
  6) Tam deney + analiz (ödevdeki ölçümler)        (yaklaşık 6-10 dk)
  7) Mevcut ölçümlerden tablo ve grafikleri üret   (yaklaşık 5 sn)
  8) Sonuç klasörünü aç
  0) Çıkış
```

5, 6 ve 7 numaralı seçenekler `sonuclar/` klasöründeki ölçümlerin üzerine yazdığı için önce onay ister.
Başlatıcılar yalnızca Python'u hazırlayıp `main.py`'yi çağırır; algoritmaların tamamı Python'dadır.

---

## 1. Gereksinimler

- **Python 3.10 veya üstü** (3.11+ önerilir). Sürümü kontrol etmek için:
  ```bash
  python --version        # Windows'ta "python" çalışmazsa:  py --version
  ```
- Algoritmalar yalnızca standart kütüphaneyi kullanır. `matplotlib` grafikler,
  `scipy` ise **yalnızca sonuç doğrulama** için gerekir (scipy yoksa ilgili test atlanır).
- Bellek: en büyük DP örneği (n = 1.000, W = 10.000) yaklaşık 250 MB kullanır.

## 2. Kurulum (adım adım)

**Adım 1 - Repoyu klonlayın ve klasörüne girin:**
```bash
git clone <repo-adresi> knapsack-analysis
cd knapsack-analysis
```

**Adım 2 - Sanal ortam oluşturun ve etkinleştirin** (önerilir, zorunlu değil):
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```
> PowerShell "betik çalıştırma devre dışı" hatası verirse bir kez şunu çalıştırın:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**Adım 3 - Bağımlılıkları kurun:**
```bash
pip install -r requirements.txt
```

## 3. Çalıştırma

Bütün işlemler `main.py` üzerinden yapılır. Önerilen sıra:

| # | Komut | Ne yapar? | Süre |
|---|---|---|---|
| 1 | `python main.py test` | 18 otomatik test: n ≤ 20 olan 200 rastgele örnekte geri izleme ve iki DP sürümünü kaba kuvvetle karşılaştırır; uç durumlar, karşı örnekler, MILP doğrulaması | yaklaşık 5 sn |
| 2 | `python main.py karsi-ornek` | Açgözlü seçimin en iyiyi bulamadığı iki örneği adım adım gösterir | anında |
| 3 | `python main.py coz --n 20 --tur guclu_iliskili` | Rastgele bir örneği beş yöntemle çözer, süre/değer/sapma tablosu yazar | yaklaşık 1 sn |
| 4 | `python main.py deney --hizli` | Kısa deney (kurulumun çalıştığını görmek için) | yaklaşık 30 sn |
| 5 | `python main.py deney` | **Ödevin istediği tam deney** (5 tekrar, n = 5…1.000) → `sonuclar/olcumler.csv` | yaklaşık 10 dk |
| 6 | `python main.py analiz` | Oran tablolarını ve grafikleri üretir → `sonuclar/tablolar/`, `sonuclar/grafikler/` | yaklaşık 5 sn |
| 7 | `python main.py uygulama` | Gerçek seçim problemi (sprint planlama, 36 iş): en iyi vs açgözlü | yaklaşık 2 sn |
| - | `python main.py hepsi` | 1, 5, 6 ve 7'yi sırayla çalıştırır | yaklaşık 10 dk |

`coz` komutunun seçenekleri:
```bash
python main.py coz --tur iliskisiz --n 25 --W 300 --tohum 7
#   --tur    iliskisiz | guclu_iliskili
#   --n      nesne sayısı (kaba kuvvet n ≤ 25, geri izleme n ≤ 50 için çalışır)
#   --W      kapasite (verilmezse 10·n)
#   --tohum  rastgele tohum (aynı tohum = aynı örnek)
```

Uygulamada farklı sprint kapasitesi denemek için:
```bash
python main.py uygulama --kapasite 200
```

Testleri `main.py` olmadan doğrudan da çalıştırabilirsiniz:
```bash
python -m unittest discover -s testler -t . -v
```

**VS Code / PyCharm:** Klasörü açın, alt paneldeki terminalde yukarıdaki komutları aynen yazın.
Proje kökü (`main.py`'nin olduğu klasör) çalışma dizini olmalıdır.

## 4. Çıktılar

| Dosya | İçerik |
|---|---|
| `sonuclar/olcumler.csv` | Ham ölçümler: her satır = bir yöntemin bir örnek üzerindeki süresi, değeri, sapması |
| `sonuclar/ortam.txt` | Ölçümlerin alındığı Python sürümü, işletim sistemi, tarih |
| `sonuclar/tablolar/oran_tablosu.md` | Ölçülen süre / öngörülen fonksiyon (2^n, n·log n, n·W) |
| `sonuclar/tablolar/dp_izgara_orani.md` | DP süresi / (n·W), 16 noktalı n × W ızgarası |
| `sonuclar/tablolar/acgozlu_sapma.md` | Açgözlü çözümün en iyiden yüzde sapması |
| `sonuclar/tablolar/geri_izleme_dugum.md` | Geri izlemede ziyaret edilen düğüm sayısı |
| `sonuclar/tablolar/sure_ozeti.md` | Her deney noktası için ortalama / std / min / maks süre |
| `sonuclar/grafikler/sure_n_*.png` | Her girdi türü için süre-n grafiği |
| `sonuclar/grafikler/oran_grafigi.png` | Süre / öngörülen fonksiyon grafiği |
| `sonuclar/grafikler/dp_sure_nW.png` | DP süresinin n·W ile doğrusal büyümesi |
| `sonuclar/grafikler/acgozlu_sapma.png` | Açgözlü sapmanın n ile değişimi |
| `sonuclar/grafikler/geri_izleme_dugum.png` | Geri izleme düğüm sayısı ve tam karar ağacı |
| `sonuclar/uygulama/` | Sprint planlama: seçimler, kapasite taraması, grafik |

> Not: Mutlak süreler bilgisayara göre değişir; büyüme biçimleri ve yöntemlerin sıralaması değişmez.
> `deney` komutu `sonuclar/olcumler.csv` dosyasının üzerine yazar.

## 5. Proje yapısı

```
knapsack-analysis/
├── main.py                       Komut satırı arayüzü ve numaralı menü
├── Calistir.command              Tek tıkla çalıştırma (macOS)
├── Calistir.bat                  Tek tıkla çalıştırma (Windows)
├── requirements.txt
├── sirt_cantasi/                 Çekirdek kütüphane
│   ├── modeller.py               Problem ve Cozum veri sınıfları
│   ├── girdi_uretici.py          İlişkisiz / güçlü ilişkili örnek üretimi (tohumlu)
│   ├── karsi_ornekler.py         Açgözlü karşı örnekleri
│   ├── yardimcilar.py            Süre ölçümü, derin özyineleme, tablo yazdırma
│   └── algoritmalar/
│       ├── kaba_kuvvet.py        Gray kodu sırasıyla tüm alt kümeler - Θ(2^n)
│       ├── acgozlu.py            Oran sıralı açgözlü + kesirli sırt çantası
│       ├── geri_izleme.py        Kesirli üst sınırla budamalı geri izleme
│       └── dinamik_programlama.py  Bellekleme (top-down) ve tablolu (bottom-up) DP
├── testler/
│   ├── test_dogruluk.py          200 rastgele örnek (n ≤ 20) + uç durumlar + MILP doğrulaması
│   ├── test_acgozlu_karsi_ornek.py
│   └── test_girdi_uretici.py
├── deneyler/
│   ├── ayarlar.py                Deney parametreleri (n, W, tekrar sayısı)
│   ├── olcum_deneyi.py           Süre ve sapma ölçümleri → CSV
│   └── analiz.py                 Oran tabloları ve grafikler
├── uygulama/
│   ├── sprint_planlama.py        Gerçek seçim problemi (Next Release Problem)
│   └── veri/fresh_drop_backlog.csv  36 aday iş: efor (saat), değer puanı
└── sonuclar/                     Üretilen tüm çıktılar
```

## 6. Kendi örneğinizi çözmek

```python
from sirt_cantasi import Problem
from sirt_cantasi.algoritmalar import dp_tablolu, acgozlu

problem = Problem(agirliklar=[6, 5, 5], degerler=[9, 7, 7], kapasite=10)
print(dp_tablolu(problem))   # toplam_deger=14, secilenler=(1, 2)
print(acgozlu(problem))      # toplam_deger=9,  secilenler=(0,)
```

Uygulamadaki işleri değiştirmek için `uygulama/veri/fresh_drop_backlog.csv`
dosyasını düzenleyip `python main.py uygulama` çalıştırmanız yeterlidir.

## 7. Sık karşılaşılan sorunlar

| Sorun | Çözüm |
|---|---|
| `python` komutu bulunamadı | Windows'ta `py main.py test` deneyin; ya da Python'u "Add to PATH" seçeneğiyle yeniden kurun |
| `ModuleNotFoundError: sirt_cantasi` | Komutu `main.py`'nin bulunduğu klasörde çalıştırın |
| `ModuleNotFoundError: matplotlib` | `pip install -r requirements.txt` (sanal ortam etkinken) |
| Konsolda Türkçe karakterler bozuk | Windows Terminal kullanın ya da `chcp 65001` çalıştırın |
| `ValueError: Kaba kuvvet n ≤ 25 ...` | Ödevdeki üst sınır; daha büyük n için geri izleme veya DP kullanın |
