"""Küçük sinir ağı (NumPy ile elle). Ekranı ve oyunu bilmez: sayı alır, sayı verir.

Yapı: 11 giriş -> 8 nöron -> 8 nöron -> 3 çıkış.
Her katman:  çıkış = giriş @ ağırlık + sapma   (gizli katmanlarda negatifler ReLU ile 0'lanır)
Çıkıştaki 3 sayı, Q tablosundaki gibi Sol / Düz / Sağ puanlarıdır."""

import numpy as np


class Ag:
    def __init__(self, boyutlar=(11, 8, 8, 3), tohum=None):
        self.boyutlar = tuple(boyutlar)
        rastgele = np.random.default_rng(tohum)
        self.w = []        # ağırlıklar: her katman için (giriş sayısı x çıkış sayısı) matris
        self.b = []        # sapmalar: her katman için çıkış sayısı kadar sayı
        for giris, cikis in zip(self.boyutlar[:-1], self.boyutlar[1:]):
            # "He başlatma": ReLU'lu ağlarda başlangıç ağırlıkları bu ölçekte seçilir
            self.w.append(rastgele.normal(0.0, np.sqrt(2.0 / giris), (giris, cikis)))
            self.b.append(np.zeros(cikis))

    # ---------- ileri geçiş: ağ "düşünür" ----------
    def ileri_ayrintili(self, x):
        """Her katmanın çıkışını liste olarak verir: [giriş, gizli1, gizli2, çıkış].
        Canlı beyin çizimi gizli katmanları buradan okur."""
        a = np.asarray(x, dtype=float)
        katmanlar = [a]
        son = len(self.w) - 1
        for i, (w, b) in enumerate(zip(self.w, self.b)):
            z = a @ w + b
            a = z if i == son else np.maximum(z, 0.0)     # son katmanda ReLU yok
            katmanlar.append(a)
        return katmanlar

    def ileri(self, x):
        """Giriş (11,) ya da (N, 11); çıkış (3,) ya da (N, 3)."""
        return self.ileri_ayrintili(x)[-1]

    # ---------- geri yayılım: ağ hatasından öğrenir ----------
    def egit_adimi(self, x, eylemler, hedefler, ogrenme_hizi=0.005, kirpma=5.0):
        """Bir parti örnekten öğrenir. Her örnekte yalnız YAPILAN eylemin çıkışı
        hedefe yaklaştırılır (Q-learning'deki gibi). Ortalama kayıp döner.

        x: (N,11)   eylemler: (N,) 0/1/2   hedefler: (N,) olması gereken puan"""
        x = np.atleast_2d(np.asarray(x, dtype=float))
        eylemler = np.asarray(eylemler, dtype=int)
        hedefler = np.asarray(hedefler, dtype=float)
        n = len(x)
        sira = np.arange(n)

        katmanlar = self.ileri_ayrintili(x)
        tahmin = katmanlar[-1]
        hata = tahmin[sira, eylemler] - hedefler              # tahmin - hedef
        kayip = 0.5 * np.mean(hata ** 2)

        # Çıkıştaki "suçlama": yalnız seçilen eylemin sütunu dolu
        delta = np.zeros_like(tahmin)
        delta[sira, eylemler] = hata / n

        for i in reversed(range(len(self.w))):
            gw = katmanlar[i].T @ delta                       # bu katmanın ağırlık eğimi
            gb = delta.sum(axis=0)
            if i > 0:                                         # suçu bir önceki katmana ilet
                delta = (delta @ self.w[i].T) * (katmanlar[i] > 0)   # ReLU türevi
            self.w[i] -= ogrenme_hizi * np.clip(gw, -kirpma, kirpma)
            self.b[i] -= ogrenme_hizi * np.clip(gb, -kirpma, kirpma)
        return float(kayip)

    # ---------- yardımcılar ----------
    def kopya(self):
        yeni = Ag(self.boyutlar)
        yeni.w = [w.copy() for w in self.w]
        yeni.b = [b.copy() for b in self.b]
        return yeni

    def parametre_sayisi(self):
        return sum(w.size for w in self.w) + sum(b.size for b in self.b)
