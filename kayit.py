"""Q tablosunu JSON dosyasına yazar / dosyadan okur. Ekran ve oyun yok."""

import json

from dqn import DQNAjan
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


def ag_kaydet(ajan, yol):
    """Sinir ağının ağırlıklarını JSON'a yazar (deneyim tamponu yazılmaz, yalnız ağ)."""
    veri = {
        "surum": SURUM,
        "boyutlar": list(ajan.ag.boyutlar),
        "ogrenme_hizi": ajan.ogrenme_hizi,
        "indirim": ajan.indirim,
        "agirliklar": [w.tolist() for w in ajan.ag.w],
        "sapmalar": [b.tolist() for b in ajan.ag.b],
    }
    with open(yol, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya)


def ag_yukle(yol, tohum=None):
    """Dosyadan yeni bir DQNAjan kurar; ağırlıklar dosyadakiler olur."""
    import numpy as np
    with open(yol, encoding="utf-8") as dosya:
        veri = json.load(dosya)
    ajan = DQNAjan(tohum=tohum, boyutlar=tuple(veri["boyutlar"]),
                   ogrenme_hizi=veri.get("ogrenme_hizi", 0.005),
                   indirim=veri.get("indirim", 0.9))
    ajan.ag.w = [np.array(w, dtype=float) for w in veri["agirliklar"]]
    ajan.ag.b = [np.array(b, dtype=float) for b in veri["sapmalar"]]
    ajan.hedef_ag = ajan.ag.kopya()
    ajan.yuklendi = True
    return ajan
