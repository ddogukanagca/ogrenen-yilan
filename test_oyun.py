import unittest

from oyun import (Oyun, YUKARI, ASAGI, SOLA, SAGA, SOL, DUZ, SAG,
                  NORMAL, YEM_YEDI, CARPTI)


class BaslangicTesti(unittest.TestCase):
    def test_baslangic_durumu(self):
        oyun = Oyun(20)
        self.assertEqual(len(oyun.govde), 3)        # 3 kare uzunlukta
        self.assertEqual(oyun.govde[0], (10, 10))   # baş ortada
        self.assertEqual(oyun.yon, SAGA)            # sağa gidiyor

    def test_govde_izgara_icinde(self):
        oyun = Oyun(20)
        for x, y in oyun.govde:
            self.assertTrue(0 <= x < 20 and 0 <= y < 20)


class HareketTesti(unittest.TestCase):
    def test_adim_ilerler_uzunluk_ayni(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)                       # yem uzakta
        self.assertEqual(oyun.adim(), NORMAL)
        self.assertEqual(oyun.govde, [(11, 10), (10, 10), (9, 10)])

    def test_yon_degistirince_o_yone_gider(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)
        oyun.yon_degistir(YUKARI)
        oyun.adim()
        self.assertEqual(oyun.govde[0], (10, 9))

    def test_geriye_donemez(self):
        oyun = Oyun(20)
        oyun.yon_degistir(SOLA)                 # sağa giderken sola: yok sayılır
        self.assertEqual(oyun.yon, SAGA)


class YemTesti(unittest.TestCase):
    def test_yem_yilanin_ustunde_degil(self):
        for tohum in range(50):
            oyun = Oyun(20, tohum=tohum)
            self.assertNotIn(oyun.yem, oyun.govde)

    def test_yem_yeyince_uzar_ve_skor_artar(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (11, 10)
        self.assertEqual(oyun.adim(), YEM_YEDI)
        self.assertEqual(len(oyun.govde), 4)
        self.assertEqual(oyun.skor, 1)
        self.assertNotEqual(oyun.yem, (11, 10))  # yeni yem başka yerde
        self.assertNotIn(oyun.yem, oyun.govde)


class CarpmaTesti(unittest.TestCase):
    def test_duvara_carpinca_biter(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)
        sonuc = NORMAL
        for _ in range(20):
            sonuc = oyun.adim()
            if sonuc == CARPTI:
                break
        self.assertEqual(sonuc, CARPTI)
        self.assertTrue(oyun.bitti)

    def test_kendine_carpinca_biter(self):
        oyun = Oyun(20, tohum=1)
        oyun.govde = [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4), (5, 4)]
        oyun.yon = YUKARI
        oyun.yem = (0, 0)
        oyun.yon_degistir(SAGA)                 # baş (5,5) -> (6,5): gövde
        self.assertEqual(oyun.adim(), CARPTI)
        self.assertTrue(oyun.bitti)

    def test_kuyruga_girmek_serbest(self):
        oyun = Oyun(20, tohum=1)
        oyun.govde = [(5, 5), (6, 5), (6, 6), (5, 6)]   # kuyruk (5,6)
        oyun.yon = ASAGI
        oyun.yem = (0, 0)
        self.assertEqual(oyun.adim(), NORMAL)   # (5,6) kuyruğu çekilince boşalır

    def test_bittikten_sonra_adim_atmaz(self):
        oyun = Oyun(20)
        oyun.bitti = True
        oyun.adim()
        self.assertEqual(oyun.govde[0], (10, 10))


class HamleTesti(unittest.TestCase):
    def test_sola_don(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)
        oyun.hamle(SOL)                         # sağa bakarken sol = yukarı
        self.assertEqual(oyun.yon, YUKARI)
        self.assertEqual(oyun.govde[0], (10, 9))

    def test_saga_don(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)
        oyun.hamle(SAG)                         # sağa bakarken sağ = aşağı
        self.assertEqual(oyun.yon, ASAGI)

    def test_duz_yonu_degistirmez(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (0, 0)
        oyun.hamle(DUZ)
        self.assertEqual(oyun.yon, SAGA)

    def test_dort_kere_sola_donunce_basa_doner(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (10, 17)                     # yol üstünde yem yok
        for _ in range(4):
            oyun.hamle(SOL)
        self.assertEqual(oyun.yon, SAGA)


class GorusTesti(unittest.TestCase):
    def test_11_bilgi_ve_hepsi_0_ya_1(self):
        oyun = Oyun(20, tohum=3)
        g = oyun.gorus()
        self.assertEqual(len(g), 11)
        self.assertTrue(all(b in (0, 1) for b in g))

    def test_duvar_onunde_tehlike(self):
        oyun = Oyun(20, tohum=1)
        oyun.govde = [(19, 10), (18, 10), (17, 10)]   # sağ duvara dayalı
        oyun.yem = (0, 0)
        g = oyun.gorus()
        self.assertEqual(g[0], 1)               # önde duvar
        self.assertEqual(g[1], 0)               # sağında (aşağı) boş
        self.assertEqual(g[2], 0)               # solunda (yukarı) boş

    def test_gidis_ve_yem_yonu(self):
        oyun = Oyun(20, tohum=1)
        oyun.yem = (15, 3)                      # yukarıda ve sağda
        g = oyun.gorus()
        self.assertEqual(g[3:7], [0, 0, 0, 1])  # gidiş: sağa
        self.assertEqual(g[7:11], [1, 0, 0, 1])  # yem: yukarıda ve sağda


if __name__ == "__main__":
    unittest.main()
