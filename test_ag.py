import unittest

import numpy as np

from ag import Ag


class AgTesti(unittest.TestCase):
    def test_sekiller(self):
        ag = Ag(tohum=1)
        self.assertEqual([w.shape for w in ag.w], [(11, 8), (8, 8), (8, 3)])
        self.assertEqual(ag.ileri(np.zeros(11)).shape, (3,))
        self.assertEqual(ag.ileri(np.zeros((5, 11))).shape, (5, 3))

    def test_ayni_tohum_ayni_ag(self):
        a, b = Ag(tohum=3), Ag(tohum=3)
        self.assertTrue(all(np.array_equal(x, y) for x, y in zip(a.w, b.w)))

    def test_relu_gizli_katmanda_negatifi_sifirlar(self):
        ag = Ag(tohum=1)
        katmanlar = ag.ileri_ayrintili(np.ones(11))
        self.assertTrue((katmanlar[1] >= 0).all() and (katmanlar[2] >= 0).all())

    def test_elle_hesap(self):
        # 2 giriş -> 2 gizli -> 1 çıkış, ağırlıkları elle verip sonucu elle hesapla
        ag = Ag((2, 2, 1), tohum=1)
        ag.w = [np.array([[1.0, -1.0], [2.0, 0.5]]), np.array([[3.0], [4.0]])]
        ag.b = [np.array([0.0, 1.0]), np.array([0.5])]
        # gizli: [1*1+1*2, -1*1+1*0.5+1] = [3, 0.5]  (ikisi de pozitif)
        # çıkış: 3*3 + 0.5*4 + 0.5 = 11.5
        self.assertAlmostEqual(float(ag.ileri(np.array([1.0, 1.0]))[0]), 11.5)

    def test_relu_negatif_kesilir(self):
        ag = Ag((1, 1, 1), tohum=1)
        ag.w = [np.array([[1.0]]), np.array([[1.0]])]
        ag.b = [np.array([0.0]), np.array([0.0])]
        self.assertEqual(float(ag.ileri(np.array([-5.0]))[0]), 0.0)   # -5 -> ReLU -> 0
        self.assertEqual(float(ag.ileri(np.array([2.0]))[0]), 2.0)

    def test_geri_yayilim_sayisal_turevle_uyusur(self):
        """Elle yazdığımız eğim, sonlu farklarla (w'yi azıcık oynatıp kayba bakarak) bulunana eşit mi?"""
        x = np.random.default_rng(0).normal(size=(4, 11))
        eylem = np.array([0, 1, 2, 1])
        hedef = np.array([1.0, -2.0, 0.5, 3.0])

        def kayip(ag):
            q = ag.ileri(x)
            return 0.5 * np.mean((q[np.arange(4), eylem] - hedef) ** 2)

        ag = Ag(tohum=5)
        for kat, (i, j) in [(0, (3, 2)), (1, (4, 5)), (2, (6, 1))]:
            ag = Ag(tohum=5)
            eps = 1e-6
            ag.w[kat][i, j] += eps
            ust = kayip(ag)
            ag.w[kat][i, j] -= 2 * eps
            alt = kayip(ag)
            sayisal = (ust - alt) / (2 * eps)
            ag.w[kat][i, j] += eps
            onceki = ag.w[kat][i, j]
            lr = 1e-9
            ag.egit_adimi(x, eylem, hedef, ogrenme_hizi=lr, kirpma=1e9)
            analitik = (onceki - ag.w[kat][i, j]) / lr
            self.assertAlmostEqual(sayisal, analitik, places=3)

    def test_egitim_kaybi_azaltir(self):
        ag = Ag(tohum=2)
        x = np.random.default_rng(1).integers(0, 2, size=(32, 11)).astype(float)
        eylem = np.random.default_rng(2).integers(0, 3, size=32)
        hedef = x[:, 0] * 5 - x[:, 1] * 3
        ilk = ag.egit_adimi(x, eylem, hedef, ogrenme_hizi=0.02)
        for _ in range(300):
            son = ag.egit_adimi(x, eylem, hedef, ogrenme_hizi=0.02)
        self.assertLess(son, ilk * 0.2)

    def test_yalniz_secilen_eylem_ogrenilir(self):
        ag = Ag(tohum=2)
        x = np.ones((1, 11))
        once = ag.ileri(x)[0].copy()
        for _ in range(200):
            ag.egit_adimi(x, [1], [10.0], ogrenme_hizi=0.01)
        sonra = ag.ileri(x)[0]
        self.assertAlmostEqual(sonra[1], 10.0, delta=0.5)

    def test_kopya_bagimsiz(self):
        ag = Ag(tohum=1)
        k = ag.kopya()
        ag.w[0][0, 0] += 100
        self.assertNotEqual(k.w[0][0, 0], ag.w[0][0, 0])

    def test_parametre_sayisi(self):
        self.assertEqual(Ag().parametre_sayisi(), 11 * 8 + 8 + 8 * 8 + 8 + 8 * 3 + 3)


if __name__ == "__main__":
    unittest.main()
