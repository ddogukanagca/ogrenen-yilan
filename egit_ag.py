"""Sinir ağını eğitir, Q tablosuyla karşılaştırır, ağı yilan_agi.json'a kaydeder.
Çalıştırma:  py egit_ag.py        (yaklaşık yarım dakika)"""

import os
import random

from dqn import DQNAjan
from egitim import degerlendir, ogrenme_adimi
from kayit import ag_kaydet, yukle
from oyun import Oyun

BOLUM_SAYISI = 1000
EPSILON_CARPAN = 0.99
DOSYA = "yilan_agi.json"

ajan = DQNAjan(tohum=1)
rastgele = random.Random(1)
epsilon = 1.0
skorlar = []
for numara in range(BOLUM_SAYISI):
    oyun = Oyun()
    adim = 0
    while not oyun.bitti and adim < 1000:
        ogrenme_adimi(ajan, oyun, epsilon, rastgele)
        adim += 1
    skorlar.append(oyun.skor)
    epsilon = max(0.01, epsilon * EPSILON_CARPAN)
    if (numara + 1) % 200 == 0:
        ort = sum(skorlar[-200:]) / 200
        print(f"Oyun {numara + 1:>5}  son 200 ortalama: {ort:5.1f}  rastgele deneme: {epsilon:.2f}")

ag_kaydet(ajan, DOSYA)
print(f"Kaydedildi: {DOSYA}")

print("\nKarşılaştırma (rastgele denemesiz, aynı 200 oyun):")
print(f"  Sinir ağı : {degerlendir(ajan, 200):.1f}")
if os.path.exists("yilan_beyni.json"):
    print(f"  Q tablosu : {degerlendir(yukle('yilan_beyni.json'), 200):.1f}")
