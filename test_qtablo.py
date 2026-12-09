import unittest

from oyun import SOL, DUZ, SAG
from qtablo import QTablo

DURUM_A = [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1]
DURUM_B = [0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0]


class QTabloTesti(unittest.TestCase):
    def test_yeni_durum_sifirlarla_baslar(self):
        q = QTablo()
        self.assertEqual(q.satir(DURUM_A), [0.0, 0.0, 0.0])

    def test_ayni_durum_ayni_satiri_verir(self):
        q = QTablo()
        q.satir(DURUM_A)[DUZ] = 5.0
        self.assertEqual(q.satir(DURUM_A), [0.0, 5.0, 0.0])   # liste de olsa tuple de olsa
        self.assertEqual(q.satir(tuple(DURUM_A)), [0.0, 5.0, 0.0])

    def test_farkli_durumlar_ayri_satir(self):
        q = QTablo()
        q.satir(DURUM_A)[SAG] = 3.0
        self.assertEqual(q.satir(DURUM_B), [0.0, 0.0, 0.0])
        self.assertEqual(q.durum_sayisi(), 2)

    def test_en_iyi_eylem_en_yuksek_puani_secer(self):
        q = QTablo()
        q.satir(DURUM_A)[:] = [0.2, -8.0, 4.5]
        self.assertEqual(q.en_iyi_eylem(DURUM_A), SAG)

    def test_esitlikte_sadece_esit_olanlardan_secer(self):
        q = QTablo(tohum=1)
        q.satir(DURUM_A)[:] = [3.0, 1.0, 3.0]                 # Sol ve Sağ eşit
        secimler = {q.en_iyi_eylem(DURUM_A) for _ in range(50)}
        self.assertEqual(secimler, {SOL, SAG})                # Düz hiç seçilmez

    def test_bos_tabloda_uc_eylem_de_secilebilir(self):
        q = QTablo(tohum=1)
        secimler = {q.en_iyi_eylem(DURUM_A) for _ in range(100)}
        self.assertEqual(secimler, {SOL, DUZ, SAG})


class OgrenmeTesti(unittest.TestCase):
    def test_oyun_bitince_hedef_odulun_kendisi(self):
        q = QTablo(ogrenme_hizi=0.1, indirim=0.9)
        q.ogren(DURUM_A, DUZ, -10.0, DURUM_B, bitti=True)
        # 0 + 0.1 * (-10 - 0) = -1
        self.assertAlmostEqual(q.satir(DURUM_A)[DUZ], -1.0)

    def test_gelecekteki_puan_hedefe_katilir(self):
        q = QTablo(ogrenme_hizi=0.1, indirim=0.9)
        q.satir(DURUM_B)[SAG] = 5.0                      # sonraki durumda en iyi puan 5
        q.ogren(DURUM_A, DUZ, 0.0, DURUM_B, bitti=False)
        # hedef = 0 + 0.9 * 5 = 4.5;  yeni = 0 + 0.1 * (4.5 - 0) = 0.45
        self.assertAlmostEqual(q.satir(DURUM_A)[DUZ], 0.45)

    def test_sadece_secilen_hucre_degisir(self):
        q = QTablo()
        q.ogren(DURUM_A, SOL, 10.0, DURUM_B, bitti=True)
        self.assertEqual(q.satir(DURUM_A)[DUZ], 0.0)
        self.assertEqual(q.satir(DURUM_A)[SAG], 0.0)

    def test_tekrarlayinca_odule_yaklasir(self):
        q = QTablo(ogrenme_hizi=0.1)
        for _ in range(100):
            q.ogren(DURUM_A, DUZ, 10.0, DURUM_B, bitti=True)
        self.assertGreater(q.satir(DURUM_A)[DUZ], 9.9)
        self.assertLess(q.satir(DURUM_A)[DUZ], 10.0)     # hiçbir zaman aşmaz

    def test_ogrenme_hizi_1_hedefe_hemen_atlar(self):
        q = QTablo(ogrenme_hizi=1.0)
        q.ogren(DURUM_A, SAG, 7.0, DURUM_B, bitti=True)
        self.assertAlmostEqual(q.satir(DURUM_A)[SAG], 7.0)


if __name__ == "__main__":
    unittest.main()
