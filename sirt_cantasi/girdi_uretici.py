"""
Girdi üreteci
=============

Ödevde tanımlanan iki girdi türünü üretir:

* İlişkisiz (uncorrelated): ağırlık ve değer birbirinden bağımsız seçilir.
      w_i ~ U{1..100},   v_i ~ U{1..1000}
* Güçlü ilişkili (strongly correlated): değer ağırlığa sıkı sıkıya bağlıdır.
      w_i ~ U{1..100},   v_i = w_i + 10

Her örnek bir tohum (seed) ile üretilir; aynı tohum her zaman aynı örneği verir.
Bu sayede ölçümler ve testler tekrarlanabilir.
"""

from __future__ import annotations

import random

from .modeller import Problem

# --- Ödevde verilen girdi aralıkları -------------------------------------------------
AGIRLIK_ALT, AGIRLIK_UST = 1, 100      # Tamsayı ağırlıklar: 1-100
DEGER_ALT, DEGER_UST = 1, 1000         # Tamsayı değerler: 1-1.000 (ilişkisiz tür)
GUCLU_ILISKI_FARKI = 10                # Güçlü ilişkili türde: değer = ağırlık + 10

# Küçük ölçekli deneylerde kapasite kuralı: ödevdeki (n, W) çiftlerinde W/n = 10'dur
# (100→1.000, 250→2.500, 500→5.000, 1.000→10.000). Aynı oran küçük n için de korunur.
KAPASITE_ORANI = 10


def varsayilan_kapasite(n: int) -> int:
    """Ödevdeki (n, W) eşleşmesiyle tutarlı kapasite: W = 10·n."""
    return KAPASITE_ORANI * n


def iliskisiz_uret(n: int, kapasite: int, tohum: int) -> Problem:
    """Ağırlık ve değerin bağımsız seçildiği örnek üretir."""
    rastgele = random.Random(tohum)  # Yerel üreteç: genel random durumunu etkilemez
    agirliklar = [rastgele.randint(AGIRLIK_ALT, AGIRLIK_UST) for _ in range(n)]
    degerler = [rastgele.randint(DEGER_ALT, DEGER_UST) for _ in range(n)]
    return Problem(agirliklar, degerler, kapasite, tur="iliskisiz", tohum=tohum)


def guclu_iliskili_uret(n: int, kapasite: int, tohum: int) -> Problem:
    """Değerin ağırlık + 10 olduğu (güçlü ilişkili) örnek üretir."""
    rastgele = random.Random(tohum)
    agirliklar = [rastgele.randint(AGIRLIK_ALT, AGIRLIK_UST) for _ in range(n)]
    degerler = [a + GUCLU_ILISKI_FARKI for a in agirliklar]
    return Problem(agirliklar, degerler, kapasite, tur="guclu_iliskili", tohum=tohum)


# Tür adından üretici fonksiyona eşleme: deneyler türleri döngüyle gezebilsin
GIRDI_TURLERI = {
    "iliskisiz": iliskisiz_uret,
    "guclu_iliskili": guclu_iliskili_uret,
}

# Grafik ve tablolarda gösterilecek okunur adlar
TUR_ETIKETLERI = {
    "iliskisiz": "İlişkisiz",
    "guclu_iliskili": "Güçlü ilişkili",
}


def ornek_uret(tur: str, n: int, kapasite: int | None = None, tohum: int = 0) -> Problem:
    """Verilen türde örnek üretir. Kapasite verilmezse W = 10·n kullanılır."""
    if tur not in GIRDI_TURLERI:
        raise ValueError(f"Bilinmeyen girdi türü: {tur!r}. Seçenekler: {list(GIRDI_TURLERI)}")
    if kapasite is None:
        kapasite = varsayilan_kapasite(n)
    return GIRDI_TURLERI[tur](n, kapasite, tohum)
