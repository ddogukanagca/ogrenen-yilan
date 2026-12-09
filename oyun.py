"""Yılan oyununun kuralları. Ekran yok: yalnız hesap."""

import random

# Yönler: (x, y). x sağa doğru artar, y aşağı doğru artar.
YUKARI = (0, -1)
ASAGI = (0, 1)
SOLA = (-1, 0)
SAGA = (1, 0)

# Yapay zekanın vereceği üç karar (yılanın kendi açısından).
SOL, DUZ, SAG = 0, 1, 2

# adim() her çağrıda bunlardan birini döndürür.
NORMAL, YEM_YEDI, CARPTI = "normal", "yem", "carpti"


def sola_don(yon):
    """Yılanın kendi soluna dönmüş yön. Örnek: sağa bakarken sol = yukarı."""
    x, y = yon
    return (y, -x)


def saga_don(yon):
    """Yılanın kendi sağına dönmüş yön. Örnek: sağa bakarken sağ = aşağı."""
    x, y = yon
    return (-y, x)


def ters_mi(a, b):
    """İki yön birbirinin tam tersi mi?"""
    return a[0] == -b[0] and a[1] == -b[1]


class Oyun:
    def __init__(self, boyut=20, tohum=None):
        self.boyut = boyut                 # ızgara boyut x boyut kare
        self.rastgele = random.Random(tohum)   # aynı tohum = aynı oyun (test için)
        orta = boyut // 2
        # Gövde bir liste; ilk eleman yılanın başı.
        self.govde = [(orta, orta), (orta - 1, orta), (orta - 2, orta)]
        self.yon = SAGA                    # başlangıçta sağa gider
        self.skor = 0
        self.bitti = False
        self.yem = None
        self.yem_koy()

    # ---- Parça 4: yem ----
    def yem_koy(self):
        """Yemi yılanın üstünde olmayan rastgele bir kareye koyar."""
        bos = [(x, y)
               for x in range(self.boyut) for y in range(self.boyut)
               if (x, y) not in self.govde]
        if bos:
            self.yem = self.rastgele.choice(bos)
        else:
            self.yem = None                # tahta doldu, oyun kazanıldı
            self.bitti = True

    # ---- Parça 3: yön değiştirme ----
    def yon_degistir(self, yeni_yon):
        """Yön verir; geriye (tam tersine) dönmeye izin vermez."""
        if not ters_mi(yeni_yon, self.yon):
            self.yon = yeni_yon

    # ---- Parça 6: Sol / Düz / Sağ ----
    def hamle(self, karar):
        """Kararı (SOL, DUZ, SAG) yöne çevirir ve bir adım atar."""
        if karar == SOL:
            self.yon = sola_don(self.yon)
        elif karar == SAG:
            self.yon = saga_don(self.yon)
        return self.adim()

    # ---- Parça 2 ve 5: hareket ve çarpma ----
    def disarida_mi(self, kare):
        x, y = kare
        return not (0 <= x < self.boyut and 0 <= y < self.boyut)

    def adim(self):
        """Yılan bir kare ilerler. Ne olduğunu döndürür: NORMAL, YEM_YEDI, CARPTI."""
        if self.bitti:
            return CARPTI
        bas_x, bas_y = self.govde[0]
        yon_x, yon_y = self.yon
        yeni_bas = (bas_x + yon_x, bas_y + yon_y)

        yem_yiyecek = (yeni_bas == self.yem)
        # Yem yemiyorsa kuyruk bu adımda çekilir, o kareye girmek serbest.
        engeller = self.govde if yem_yiyecek else self.govde[:-1]
        if self.disarida_mi(yeni_bas) or yeni_bas in engeller:
            self.bitti = True
            return CARPTI

        self.govde.insert(0, yeni_bas)     # yeni baş listenin başına eklenir
        if yem_yiyecek:
            self.skor += 1                 # kuyruk çekilmez: yılan uzar
            self.yem_koy()
            return YEM_YEDI
        self.govde.pop()                   # kuyruğun son karesi atılır
        return NORMAL

    # ---- Parça 7: yılanın "gördüğü" 11 bilgi ----
    def tehlikeli_mi(self, kare):
        return self.disarida_mi(kare) or kare in self.govde[:-1]

    def gorus(self):
        """Ağın girişi: 11 tane 0 ya da 1.
        [tehlike önde, sağda, solda,
         gidiş yukarı, aşağı, sola, sağa,
         yem yukarıda, aşağıda, solda, sağda]"""
        bas_x, bas_y = self.govde[0]

        def komsu(yon):
            return (bas_x + yon[0], bas_y + yon[1])

        on = self.yon
        tehlike = [
            self.tehlikeli_mi(komsu(on)),
            self.tehlikeli_mi(komsu(saga_don(on))),
            self.tehlikeli_mi(komsu(sola_don(on))),
        ]
        gidis = [on == YUKARI, on == ASAGI, on == SOLA, on == SAGA]
        yem_x, yem_y = self.yem if self.yem else (bas_x, bas_y)
        yem = [yem_y < bas_y, yem_y > bas_y, yem_x < bas_x, yem_x > bas_x]
        return [int(b) for b in tehlike + gidis + yem]
