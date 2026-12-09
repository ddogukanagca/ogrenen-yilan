"""Oyun sonuçlarının sayımı: rekor, oyun sayısı, ortalama. Ekranı bilmez."""


class Istatistik:
    def __init__(self, son_n=20):
        self.son_n = son_n          # "son kaç oyunun ortalaması" gösterilsin
        self.skorlar = []           # biten her oyunun skoru
        self.rekor = 0

    def oyun_bitti(self, skor):
        self.skorlar.append(skor)
        self.rekor = max(self.rekor, skor)

    def oyun_sayisi(self):
        return len(self.skorlar)

    def son_ortalama(self):
        """Son son_n oyunun ortalaması (hiç oyun yoksa 0)."""
        son = self.skorlar[-self.son_n:]
        return sum(son) / len(son) if son else 0.0

    def sifirla(self):
        self.skorlar = []
        self.rekor = 0
