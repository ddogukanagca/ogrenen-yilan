"""Yılanı eğitir, öğrenme eğrisini yazdırır, beynini yilan_beyni.json'a kaydeder.
Çalıştırma:  py egit_calistir.py"""

from qtablo import QTablo
from egitim import egit, ortalamalar
from kayit import kaydet

BOLUM_SAYISI = 3000
DOSYA = "yilan_beyni.json"

tablo = QTablo(tohum=1)
skorlar = egit(tablo, BOLUM_SAYISI, tohum=1)
for i, ort in enumerate(ortalamalar(skorlar, 300)):
    print(f"Oyun {i * 300 + 1:>5}-{i * 300 + 300:<5} ortalama skor: {ort:5.1f}")
print(f"Tabloda {tablo.durum_sayisi()} durum var.")
kaydet(tablo, DOSYA)
print(f"Kaydedildi: {DOSYA}")
