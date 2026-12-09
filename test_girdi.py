import unittest

from girdi import YonKuyrugu
from oyun import YUKARI, ASAGI, SOLA, SAGA


class YonKuyruguTesti(unittest.TestCase):
    def test_geriye_donus_yok_sayilir(self):
        k = YonKuyrugu()
        k.ekle(SOLA, SAGA)                 # sağa giderken sola: olmaz
        self.assertIsNone(k.al())

    def test_ayni_yon_tekrar_eklenmez(self):
        k = YonKuyrugu()
        k.ekle(SAGA, SAGA)
        self.assertIsNone(k.al())

    def test_hizli_iki_tus_sirayla_uygulanir(self):
        k = YonKuyrugu()
        k.ekle(YUKARI, SAGA)
        k.ekle(SOLA, SAGA)                 # yukarıdan sonra sola: geçerli
        self.assertEqual(k.al(), YUKARI)
        self.assertEqual(k.al(), SOLA)
        self.assertIsNone(k.al())

    def test_kuyrukta_geri_donus_da_yok_sayilir(self):
        k = YonKuyrugu()
        k.ekle(YUKARI, SAGA)
        k.ekle(ASAGI, SAGA)                # kuyruktaki yukarının tersi
        self.assertEqual(k.al(), YUKARI)
        self.assertIsNone(k.al())

    def test_en_fazla_iki_yon(self):
        k = YonKuyrugu()
        k.ekle(YUKARI, SAGA)
        k.ekle(SOLA, SAGA)
        k.ekle(ASAGI, SAGA)                # üçüncüsü sığmaz
        self.assertEqual(len(k.liste), 2)


if __name__ == "__main__":
    unittest.main()
