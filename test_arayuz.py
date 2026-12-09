import unittest

import pygame

from arayuz import Dugme, IpucuYoneticisi, Kaydirici, satirlara_bol


def fare(tur, x, y, dugme=1):
    if tur == pygame.MOUSEMOTION:
        return pygame.event.Event(tur, pos=(x, y), rel=(0, 0), buttons=(1, 0, 0))
    return pygame.event.Event(tur, pos=(x, y), button=dugme)


class KaydiriciTesti(unittest.TestCase):
    def test_dogrusal_uc_noktalar(self):
        k = Kaydirici(0, 0, 300, "x", 10, 20, 15)
        self.assertEqual(k.konumdan_deger(0), 10)
        self.assertEqual(k.konumdan_deger(1), 20)
        self.assertEqual(k.konumdan_deger(0.5), 15)

    def test_logaritmik_orta_nokta_geometrik_ortalama(self):
        k = Kaydirici(0, 0, 300, "x", 2, 2000, 10, log=True)
        self.assertAlmostEqual(k.konumdan_deger(0.5), (2 * 2000) ** 0.5)

    def test_konum_deger_gidis_donus(self):
        k = Kaydirici(0, 0, 300, "x", 2, 2000, 10, log=True)
        self.assertAlmostEqual(k.konumdan_deger(k.degerden_konum(37.0)), 37.0)

    def test_tam_sayiya_yuvarlar(self):
        k = Kaydirici(0, 0, 300, "x", 1, 30, 10, tam=True)
        self.assertIsInstance(k.konumdan_deger(0.37), int)

    def test_deger_sinirda_kalir(self):
        k = Kaydirici(0, 0, 300, "x", 1, 30, 10)
        k.deger = 999
        self.assertEqual(k.deger, 30)
        k.deger = -5
        self.assertEqual(k.deger, 1)

    def test_surukleme(self):
        k = Kaydirici(0, 0, 300, "x", 0, 100, 0)
        orta = (k.cubuk_sol + k.cubuk_sag) // 2
        self.assertTrue(k.olay(fare(pygame.MOUSEBUTTONDOWN, orta, 7)))
        self.assertAlmostEqual(k.deger, 50, delta=1)
        k.olay(fare(pygame.MOUSEMOTION, k.cubuk_sag, 7))
        self.assertEqual(k.deger, 100)
        k.olay(fare(pygame.MOUSEBUTTONUP, k.cubuk_sag, 7))
        k.olay(fare(pygame.MOUSEMOTION, k.cubuk_sol, 7))   # bırakıldı: değişmemeli
        self.assertEqual(k.deger, 100)

    def test_alan_disi_tiklama_etkisiz(self):
        k = Kaydirici(0, 0, 300, "x", 0, 100, 30)
        self.assertFalse(k.olay(fare(pygame.MOUSEBUTTONDOWN, 5, 200)))
        self.assertEqual(k.deger, 30)


class DugmeTesti(unittest.TestCase):
    def test_icinde_basip_birakinca_tiklanir(self):
        d = Dugme((10, 10, 100, 40), "x")
        d.olay(fare(pygame.MOUSEBUTTONDOWN, 50, 20))
        self.assertTrue(d.olay(fare(pygame.MOUSEBUTTONUP, 50, 20)))

    def test_disarida_birakinca_tiklanmaz(self):
        d = Dugme((10, 10, 100, 40), "x")
        d.olay(fare(pygame.MOUSEBUTTONDOWN, 50, 20))
        self.assertFalse(d.olay(fare(pygame.MOUSEBUTTONUP, 300, 300)))

    def test_disarida_basilan_tiklanmaz(self):
        d = Dugme((10, 10, 100, 40), "x")
        d.olay(fare(pygame.MOUSEBUTTONDOWN, 300, 300))
        self.assertFalse(d.olay(fare(pygame.MOUSEBUTTONUP, 50, 20)))


class SahteFont:
    """Her harf 10 piksel: yazı genişliği hesabını ekransız denemek için."""
    def size(self, metin):
        return (len(metin) * 10, 16)


class SatirBolmeTesti(unittest.TestCase):
    def test_sigan_metin_tek_satir(self):
        self.assertEqual(satirlara_bol(SahteFont(), "ab cd", 200), ["ab cd"])

    def test_uzun_metin_boluner(self):
        self.assertEqual(satirlara_bol(SahteFont(), "aaa bbb ccc", 70), ["aaa bbb", "ccc"])

    def test_bos_metin(self):
        self.assertEqual(satirlara_bol(SahteFont(), "", 100), [])


class IpucuTesti(unittest.TestCase):
    def setUp(self):
        self.y = IpucuYoneticisi()
        self.hedefler = [(pygame.Rect(0, 0, 100, 40), "merhaba")]

    def test_hemen_gosterilmez(self):
        self.assertIsNone(self.y.guncelle((10, 10), 0, self.hedefler))
        self.assertIsNone(self.y.guncelle((10, 10), 300, self.hedefler))

    def test_bekleyince_gosterilir(self):
        self.y.guncelle((10, 10), 0, self.hedefler)
        self.assertEqual(self.y.guncelle((10, 10), 800, self.hedefler), "merhaba")

    def test_kipirdarsa_sayac_sifirlanir(self):
        self.y.guncelle((10, 10), 0, self.hedefler)
        self.assertIsNone(self.y.guncelle((50, 20), 800, self.hedefler))
        self.assertEqual(self.y.guncelle((50, 20), 1600, self.hedefler), "merhaba")

    def test_disarida_gosterilmez(self):
        self.y.guncelle((500, 500), 0, self.hedefler)
        self.assertIsNone(self.y.guncelle((500, 500), 2000, self.hedefler))

    def test_fare_basiliyken_gosterilmez(self):
        self.y.guncelle((10, 10), 0, self.hedefler, basili=True)
        self.assertIsNone(self.y.guncelle((10, 10), 2000, self.hedefler, basili=True))


if __name__ == "__main__":
    unittest.main()
