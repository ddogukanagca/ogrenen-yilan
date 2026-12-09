import unittest

from gorunum import akici_noktalar, egri_noktalari


class AkiciNoktalarTesti(unittest.TestCase):
    def setUp(self):
        self.onceki = [(5, 5), (4, 5), (3, 5)]
        self.simdi = [(6, 5), (5, 5), (4, 5)]      # bir kare sağa ilerledi

    def test_alpha_0_eski_yer(self):
        self.assertEqual(akici_noktalar(self.onceki, self.simdi, 0), self.onceki)

    def test_alpha_1_yeni_yer(self):
        self.assertEqual(akici_noktalar(self.onceki, self.simdi, 1), self.simdi)

    def test_alpha_yarim_arada(self):
        self.assertEqual(akici_noktalar(self.onceki, self.simdi, 0.5),
                         [(5.5, 5), (4.5, 5), (3.5, 5)])

    def test_yem_yenince_uzayan_nokta_kuyrukta_durur(self):
        simdi = [(6, 5), (5, 5), (4, 5), (3, 5)]    # 4 nokta: uzadı
        yarim = akici_noktalar(self.onceki, simdi, 0.5)
        self.assertEqual(len(yarim), 4)
        self.assertEqual(yarim[3], (3, 5))          # yeni nokta oynamaz


class EgriTesti(unittest.TestCase):
    def test_bas_ve_son_noktadan_gecer(self):
        yol = egri_noktalari([(0, 0), (10, 0), (10, 10), (20, 10)])
        self.assertEqual(yol[0], (0, 0))
        self.assertEqual(yol[-1], (20, 10))

    def test_iki_nokta_oldugu_gibi_kalir(self):
        self.assertEqual(egri_noktalari([(0, 0), (5, 5)]), [(0, 0), (5, 5)])


if __name__ == "__main__":
    unittest.main()
