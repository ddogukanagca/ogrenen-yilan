"""Sinir ağıyla öğrenen yılan beyni (DQN). Q tablosuyla AYNI arayüzü taşır:
en_iyi_eylem(durum) ve ogren(durum, eylem, odul, sonraki_durum, bitti).
Bu yüzden egitim.py'deki ogrenme_adimi her ikisiyle de çalışır."""

import numpy as np

from ag import Ag

GIRIS = 11
EYLEM_SAYISI = 3


class DQNAjan:
    def __init__(self, tohum=None, boyutlar=(11, 8, 8, 3), ogrenme_hizi=0.005,
                 indirim=0.9, tampon_boyu=20000, parti=64, hedef_guncelleme=200,
                 en_az_deneyim=500, her_n_adimda=1):
        self.ag = Ag(boyutlar, tohum)
        self.hedef_ag = self.ag.kopya()          # yavaş değişen "hedef" kopya (kararlılık için)
        self.rng = np.random.default_rng(tohum)
        self.ogrenme_hizi = ogrenme_hizi
        self.indirim = indirim
        self.parti = parti
        self.hedef_guncelleme = hedef_guncelleme
        self.en_az_deneyim = en_az_deneyim
        self.her_n_adimda = her_n_adimda
        # Deneyim tamponu: son tampon_boyu hamlenin kaydı (dönen halka)
        self.tampon_boyu = tampon_boyu
        self.S = np.zeros((tampon_boyu, GIRIS))      # durum
        self.A = np.zeros(tampon_boyu, dtype=int)    # eylem
        self.R = np.zeros(tampon_boyu)               # ödül
        self.S2 = np.zeros((tampon_boyu, GIRIS))     # sonraki durum
        self.D = np.zeros(tampon_boyu)               # oyun bitti mi (1/0)
        self.yazilan = 0                             # toplam kaç deneyim yazıldı
        self.adim_sayaci = 0
        self.son_kayip = None
        self.yuklendi = False                        # dosyadan yüklendiyse sıfır değil

    # ---------- Q tablosuyla ortak arayüz ----------
    def puanlar(self, durum):
        return [float(p) for p in self.ag.ileri(durum)]

    def en_iyi_eylem(self, durum):
        return int(np.argmax(self.ag.ileri(durum)))

    def bos_mu(self):
        """Hiç eğitilmemiş, rastgele ağırlıklı mı?"""
        return self.adim_sayaci == 0 and not self.yuklendi

    def deneyim_sayisi(self):
        return min(self.yazilan, self.tampon_boyu)

    def ozet(self):
        return "Sinir ağı: %d ağırlık · %d deneyim" % (self.ag.parametre_sayisi(),
                                                     self.deneyim_sayisi())

    def ogren(self, durum, eylem, odul, sonraki_durum, bitti):
        """Deneyimi tampona yazar; yeterince birikmişse tampondan rastgele bir parti çekip öğrenir."""
        i = self.yazilan % self.tampon_boyu
        self.S[i], self.A[i], self.R[i] = durum, eylem, odul
        self.S2[i], self.D[i] = sonraki_durum, 1.0 if bitti else 0.0
        self.yazilan += 1
        self.adim_sayaci += 1
        if self.deneyim_sayisi() >= self.en_az_deneyim and self.adim_sayaci % self.her_n_adimda == 0:
            self._partiden_ogren()
        if self.adim_sayaci % self.hedef_guncelleme == 0:
            self.hedef_ag = self.ag.kopya()

    def _partiden_ogren(self):
        sec = self.rng.integers(0, self.deneyim_sayisi(), self.parti)
        gelecek = np.max(self.hedef_ag.ileri(self.S2[sec]), axis=1)
        hedef = self.R[sec] + self.indirim * gelecek * (1.0 - self.D[sec])
        self.son_kayip = self.ag.egit_adimi(self.S[sec], self.A[sec], hedef, self.ogrenme_hizi)
