"""Q tablosunu JSON dosyasına yazar / dosyadan okur. Ekran ve oyun yok."""

import json

from qtablo import QTablo

SURUM = 1   # dosya biçimi değişirse bu sayı artar, eski dosyalar tanınır


def kaydet(tablo, yol):
    """Tabloyu okunaklı bir JSON dosyasına yazar.

    JSON'da anahtar yalnız yazı olabilir; (0,1,0,...) tuple'ını "010..." yazısına çeviriyoruz."""
    veri = {
        "surum": SURUM,
        "ogrenme_hizi": tablo.ogrenme_hizi,
        "indirim": tablo.indirim,
        "puan": {"".join(str(b) for b in durum): puanlar
                 for durum, puanlar in tablo.puan.items()},
    }
    with open(yol, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, indent=1)


def yukle(yol, tohum=None):
    """Dosyadan yeni bir QTablo kurar."""
    with open(yol, encoding="utf-8") as dosya:
        veri = json.load(dosya)
    tablo = QTablo(tohum=tohum,
                   ogrenme_hizi=veri.get("ogrenme_hizi", 0.1),
                   indirim=veri.get("indirim", 0.9))
    for yazi, puanlar in veri["puan"].items():
        durum = tuple(int(harf) for harf in yazi)
        tablo.puan[durum] = [float(p) for p in puanlar]
    return tablo
