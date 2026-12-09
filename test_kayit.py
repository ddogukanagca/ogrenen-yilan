import os
import tempfile
import unittest

from qtablo import QTablo
from kayit import kaydet, yukle

DURUM = [1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1]


class KayitTesti(unittest.TestCase):
    def setUp(self):
        self.klasor = tempfile.TemporaryDirectory()
        self.yol = os.path.join(self.klasor.name, "beyin.json")

    def tearDown(self):
        self.klasor.cleanup()

    def test_kaydet_yukle_ayni_tablo(self):
        tablo = QTablo(ogrenme_hizi=0.2, indirim=0.8)
        tablo.satir(DURUM)[:] = [1.5, -2.0, 0.25]
        tablo.satir([0] * 11)
        kaydet(tablo, self.yol)
        yeni = yukle(self.yol)
        self.assertEqual(yeni.puan, tablo.puan)
        self.assertEqual(yeni.ogrenme_hizi, 0.2)
        self.assertEqual(yeni.indirim, 0.8)

    def test_yuklenen_tablo_ogrenmeye_devam_eder(self):
        tablo = QTablo()
        tablo.satir(DURUM)[:] = [0.0, 5.0, 0.0]
        kaydet(tablo, self.yol)
        yeni = yukle(self.yol)
        self.assertEqual(yeni.en_iyi_eylem(DURUM), 1)

    def test_bos_tablo(self):
        kaydet(QTablo(), self.yol)
        self.assertEqual(yukle(self.yol).durum_sayisi(), 0)


if __name__ == "__main__":
    unittest.main()
