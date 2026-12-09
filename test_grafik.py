import unittest

from grafik import grafik_noktalari
from beyin_paneli import en_iyi_index


class GrafikTesti(unittest.TestCase):
    def test_kisa_liste_aynen_doner(self):
        self.assertEqual(grafik_noktalari([1, 2, 3], en_cok=10), [1, 2, 3])

    def test_uzun_liste_gruplanir(self):
        nokta = grafik_noktalari(list(range(100)), en_cok=10)
        self.assertLessEqual(len(nokta), 10)
        self.assertEqual(nokta[0], 4.5)        # 0..9 ortalaması

    def test_bos_liste(self):
        self.assertEqual(grafik_noktalari([]), [])


class EnIyiIndexTesti(unittest.TestCase):
    def test_en_yuksek(self):
        self.assertEqual(en_iyi_index([0.0, 2.0, 1.0]), 1)

    def test_hepsi_esitse_yok(self):
        self.assertIsNone(en_iyi_index([0.0, 0.0, 0.0]))


if __name__ == "__main__":
    unittest.main()
