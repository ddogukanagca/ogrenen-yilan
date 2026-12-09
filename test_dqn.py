import os
import tempfile
import unittest

import numpy as np

from dqn import DQNAjan
from egitim import degerlendir
from kayit import ag_kaydet, ag_yukle
from qtablo import QTablo

DURUM = [1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0]


class DQNTesti(unittest.TestCase):
    def test_arayuz(self):
        aj = DQNAjan(tohum=1)
        self.assertIn(aj.en_iyi_eylem(DURUM), (0, 1, 2))
        self.assertEqual(len(aj.puanlar(DURUM)), 3)
        self.assertTrue(aj.bos_mu())

    def test_deneyim_tampona_yazilir(self):
        aj = DQNAjan(tohum=1, en_az_deneyim=10 ** 9)
        aj.ogren(DURUM, 2, 10, DURUM, False)
        self.assertEqual(aj.deneyim_sayisi(), 1)
        self.assertEqual(aj.A[0], 2)
        self.assertEqual(aj.R[0], 10)
        self.assertFalse(aj.bos_mu())

    def test_tampon_halka_gibi_doner(self):
        aj = DQNAjan(tohum=1, tampon_boyu=5, en_az_deneyim=10 ** 9)
        for i in range(8):
            aj.ogren(DURUM, 0, float(i), DURUM, False)
        self.assertEqual(aj.deneyim_sayisi(), 5)
        self.assertEqual(aj.R[0], 5.0)          # 6. deneyim (indeks 5) başa dönüp 0'ı ezdi

    def test_yeterli_deneyim_olmadan_ogrenmez(self):
        aj = DQNAjan(tohum=1, en_az_deneyim=50)
        for _ in range(10):
            aj.ogren(DURUM, 1, 10, DURUM, True)
        self.assertIsNone(aj.son_kayip)

    def test_ogrenir_hep_yem_veren_eylemi(self):
        """Bu durumda eylem 1 hep +10 (oyun biter), eylem 0 hep -10: ağ farkı öğrenmeli."""
        aj = DQNAjan(tohum=1, en_az_deneyim=32, hedef_guncelleme=50, ogrenme_hizi=0.01)
        for i in range(1500):
            aj.ogren(DURUM, 1, 10, DURUM, True)
            aj.ogren(DURUM, 0, -10, DURUM, True)
        p = aj.puanlar(DURUM)
        self.assertGreater(p[1], 5)
        self.assertLess(p[0], -5)
        self.assertEqual(aj.en_iyi_eylem(DURUM), 1)

    def test_degerlendir_ogrenmeden_ve_tekrarlanabilir(self):
        aj = DQNAjan(tohum=1)
        a = degerlendir(aj, 5)
        b = degerlendir(aj, 5)
        self.assertEqual(a, b)
        self.assertTrue(aj.bos_mu())            # değerlendirme ağı eğitmez

    def test_qtablo_ortak_arayuz(self):
        t = QTablo(tohum=1)
        self.assertTrue(t.bos_mu())
        self.assertEqual(t.puanlar(DURUM), [0.0, 0.0, 0.0])
        self.assertEqual(t.durum_sayisi(), 0)    # puanlar() satır açmaz
        self.assertIn("Q tablosu", t.ozet())


class AgKayitTesti(unittest.TestCase):
    def test_kaydet_yukle_ayni_cikti(self):
        aj = DQNAjan(tohum=4)
        with tempfile.TemporaryDirectory() as klasor:
            yol = os.path.join(klasor, "ag.json")
            ag_kaydet(aj, yol)
            yeni = ag_yukle(yol)
        x = np.random.default_rng(0).normal(size=(6, 11))
        self.assertTrue(np.allclose(aj.ag.ileri(x), yeni.ag.ileri(x)))
        self.assertFalse(yeni.bos_mu())


if __name__ == "__main__":
    unittest.main()
