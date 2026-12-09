import random
import unittest

from oyun import Oyun, NORMAL, YEM_YEDI, CARPTI, SOL, DUZ, SAG
from qtablo import QTablo
from egitim import (odul_hesapla, eylem_sec, bolum_oyna, egit, ortalamalar, ogrenme_adimi,
                    ODUL_YEM, ODUL_CARPMA, ODUL_NORMAL)

DURUM = [0] * 11


class OdulTesti(unittest.TestCase):
    def test_yem(self):
        self.assertEqual(odul_hesapla(YEM_YEDI), ODUL_YEM)

    def test_carpma(self):
        self.assertEqual(odul_hesapla(CARPTI), ODUL_CARPMA)

    def test_normal(self):
        self.assertEqual(odul_hesapla(NORMAL), ODUL_NORMAL)


class EylemSecTesti(unittest.TestCase):
    def test_epsilon_sifirsa_hep_en_iyi(self):
        tablo = QTablo(tohum=1)
        tablo.satir(DURUM)[:] = [0.0, 5.0, 1.0]
        rastgele = random.Random(1)
        for _ in range(50):
            self.assertEqual(eylem_sec(tablo, DURUM, 0.0, rastgele), DUZ)

    def test_epsilon_bir_ise_hepsi_denenir(self):
        tablo = QTablo(tohum=1)
        tablo.satir(DURUM)[:] = [0.0, 5.0, 1.0]
        rastgele = random.Random(1)
        secilen = {eylem_sec(tablo, DURUM, 1.0, rastgele) for _ in range(200)}
        self.assertEqual(secilen, {SOL, DUZ, SAG})


class BolumTesti(unittest.TestCase):
    def test_bolum_biter_ve_tablo_dolar(self):
        tablo = QTablo(tohum=1)
        skor, adim = bolum_oyna(tablo, 1.0, random.Random(1), tohum=1)
        self.assertGreater(adim, 0)
        self.assertGreater(tablo.durum_sayisi(), 0)

    def test_adim_siniri_isler(self):
        tablo = QTablo(tohum=1)
        _, adim = bolum_oyna(tablo, 1.0, random.Random(1), tohum=1, en_fazla_adim=3)
        self.assertLessEqual(adim, 3)

    def test_ayni_tohum_ayni_sonuc(self):
        a = bolum_oyna(QTablo(tohum=2), 0.5, random.Random(2), tohum=2)
        b = bolum_oyna(QTablo(tohum=2), 0.5, random.Random(2), tohum=2)
        self.assertEqual(a, b)


class CokBolumTesti(unittest.TestCase):
    def test_skor_listesi_uzunlugu(self):
        skorlar = egit(QTablo(tohum=1), 20, tohum=1)
        self.assertEqual(len(skorlar), 20)

    def test_ortalamalar(self):
        self.assertEqual(ortalamalar([1, 3, 5, 7], grup=2), [2.0, 6.0])

    def test_yilan_gercekten_ogrenir(self):
        skorlar = egit(QTablo(tohum=1), 1500, tohum=1)
        ilk = sum(skorlar[:100]) / 100
        son = sum(skorlar[-100:]) / 100
        self.assertGreater(son, ilk + 5)


class OgrenmeAdimiTesti(unittest.TestCase):
    def test_ozel_odul_tabloya_islenir(self):
        # Yem hemen önünde: düz giderse yer. Yem ödülü 30 ise hücre 0.1*30 = 3.0 olur.
        for tohum in range(50):                # düz seçilene kadar farklı zarlarla dene
            oyun = Oyun(tohum=1)
            oyun.yem = (oyun.govde[0][0] + 1, oyun.govde[0][1])
            tablo = QTablo(tohum=1)
            durum = oyun.gorus()
            eylem, sonuc = ogrenme_adimi(tablo, oyun, 1.0, random.Random(tohum),
                                         yem_odulu=30, carpma_odulu=-5)
            if sonuc == YEM_YEDI:
                self.assertAlmostEqual(tablo.satir(durum)[eylem], 3.0)
                return
        self.fail("Hiçbir denemede yem yenmedi")

    def test_ozel_odul_hesabi(self):
        self.assertEqual(odul_hesapla(YEM_YEDI, yem=25), 25)
        self.assertEqual(odul_hesapla(CARPTI, carpma=-3), -3)


if __name__ == "__main__":
    unittest.main()
