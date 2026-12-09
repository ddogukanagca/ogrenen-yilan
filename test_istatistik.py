import unittest

from istatistik import Istatistik


class IstatistikTesti(unittest.TestCase):
    def test_baslangic(self):
        i = Istatistik()
        self.assertEqual((i.rekor, i.oyun_sayisi(), i.son_ortalama()), (0, 0, 0.0))

    def test_rekor_ve_sayi(self):
        i = Istatistik()
        for s in (3, 10, 4):
            i.oyun_bitti(s)
        self.assertEqual(i.rekor, 10)
        self.assertEqual(i.oyun_sayisi(), 3)

    def test_son_ortalama_yalniz_son_n(self):
        i = Istatistik(son_n=2)
        for s in (100, 2, 4):
            i.oyun_bitti(s)
        self.assertEqual(i.son_ortalama(), 3.0)

    def test_sifirla(self):
        i = Istatistik()
        i.oyun_bitti(7)
        i.sifirla()
        self.assertEqual((i.rekor, i.oyun_sayisi()), (0, 0))


if __name__ == "__main__":
    unittest.main()
