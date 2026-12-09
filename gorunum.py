"""Çizim işleri. Oyunun kurallarını bilmez; yalnız ekrana çizer."""

import math

import pygame
from pygame import gfxdraw      # kenarı pürüzsüz daire ve çokgen çizimi

import ayarlar


def karisim(renk_a, renk_b, t):
    """İki rengi karıştırır: t=0 tam renk_a, t=1 tam renk_b."""
    return tuple(round(a + (b - a) * t) for a, b in zip(renk_a, renk_b))


def kare_rect(x, y, kenar_payi):
    """Izgara karesinin pencerede kapladığı dikdörtgen; kenar_payi kadar içeriden."""
    c = ayarlar.HUCRE
    return pygame.Rect(ayarlar.ARENA_X + x * c + kenar_payi,
                       ayarlar.ARENA_Y + y * c + kenar_payi,
                       c - 2 * kenar_payi, c - 2 * kenar_payi)


class Yazi:
    """Lexend yazısını yazan küçük yardımcı. Aynı boy bir kere yüklenir, saklanır."""

    def __init__(self):
        self.fontlar = {}

    def font(self, boy, kalin=False):
        anahtar = (boy, kalin)
        if anahtar not in self.fontlar:
            dosya = ayarlar.YAZI_KALIN if kalin else ayarlar.YAZI_NORMAL
            self.fontlar[anahtar] = pygame.font.Font(dosya, boy)
        return self.fontlar[anahtar]

    def yaz(self, ekran, metin, konum, boy=16, kalin=False, renk=ayarlar.YAZI_RENGI):
        ekran.blit(self.font(boy, kalin).render(metin, True, renk), konum)

    def yaz_sag(self, ekran, metin, sag_x, y, boy=16, kalin=False, renk=ayarlar.YAZI_RENGI):
        """Yazının SAĞ kenarı sag_x'e gelecek biçimde yazar."""
        yuzey = self.font(boy, kalin).render(metin, True, renk)
        ekran.blit(yuzey, (sag_x - yuzey.get_width(), y))

    def yaz_orta(self, ekran, metin, orta_x, y, boy=16, kalin=False, renk=ayarlar.YAZI_RENGI):
        """Yazıyı orta_x etrafında ortalayarak yazar."""
        yuzey = self.font(boy, kalin).render(metin, True, renk)
        ekran.blit(yuzey, (orta_x - yuzey.get_width() // 2, y))


def akici_noktalar(onceki, simdi, alpha):
    """Yılanın gövde noktalarını iki adım arasında ara değerler.

    onceki: bir önceki adımdaki gövde, simdi: şimdiki gövde.
    alpha: 0 = adım yeni başladı (eski yer), 1 = adım bitti (yeni yer).
    Her nokta eski yerinden yeni yerine süzülür. Yeni gövdede her nokta
    (baş hariç) eski gövdede bir öndeki noktanın yerine gider; yem
    yendiyse fazladan olan son nokta kuyruğun olduğu yerde durur."""
    sonuc = []
    for i, (bx, by) in enumerate(simdi):
        ax, ay = onceki[i] if i < len(onceki) else onceki[-1]
        sonuc.append((ax + (bx - ax) * alpha, ay + (by - ay) * alpha))
    return sonuc


def egri_noktalari(noktalar, adim_sayisi=12):
    """Noktalardan geçen yumuşak bir eğri üretir (ikinci derece Bézier zinciri).

    Her gerçek nokta eğrinin 'kontrol noktası' olur; eğri iki nokta arasının
    ortasından ortasına akar. Böylece köşeler yuvarlanır."""
    n = len(noktalar)
    if n < 3:
        return list(noktalar)

    def orta(a, b):
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

    yol = [noktalar[0]]
    bas = noktalar[0]
    for i in range(1, n - 1):
        kontrol = noktalar[i]
        son = orta(noktalar[i], noktalar[i + 1]) if i < n - 2 else noktalar[-1]
        for k in range(1, adim_sayisi + 1):
            t = k / adim_sayisi
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t ** 2
            yol.append((a * bas[0] + b * kontrol[0] + c * son[0],
                        a * bas[1] + b * kontrol[1] + c * son[1]))
        bas = son
    return yol


class YilanCizici:
    """Yılanı yumuşak bir gövde olarak çizer: kuyruğa doğru incelir, renk geçer."""

    KATLAMA = 2        # 2 kat büyük çizip küçültürüz: kenarlar pürüzsüz çıkar

    def __init__(self):
        k = self.KATLAMA
        self.yuzey = pygame.Surface((ayarlar.ARENA_BOYUT * k, ayarlar.ARENA_BOYUT * k),
                                    pygame.SRCALPHA)

    def ciz(self, ekran, noktalar, zaman_ms=0):
        c = ayarlar.HUCRE
        k = self.KATLAMA
        self.yuzey.fill((0, 0, 0, 0))
        # Kare sırasını piksele çevir (karenin ortası).
        piksel = [((x + 0.5) * c, (y + 0.5) * c) for x, y in noktalar]
        yol = egri_noktalari(piksel)
        m = len(yol)
        # Önce hepsinin koyu kenarı, sonra renkli iç kısmı; kuyruktan başa doğru.
        for kenar in (True, False):
            for i in range(m - 1, -1, -1):
                u = i / (m - 1) if m > 1 else 0        # 0 = baş, 1 = kuyruk
                yaricap = c * 0.44 * (1 - 0.5 * u)     # kuyruğa doğru incelir
                renk = ayarlar.YILAN_KENAR if kenar else karisim(
                    ayarlar.NANE, ayarlar.LAVANTA, u)
                if kenar:
                    yaricap += 1.5
                x, y = yol[i]
                pygame.draw.circle(self.yuzey, renk, (x * k, y * k), yaricap * k)
        # Sırtta koyu benekler (yoldaki her 10. noktada, baştan biraz sonra).
        for i in range(8, m, 10):
            u = i / (m - 1)
            renk = karisim(karisim(ayarlar.NANE, ayarlar.LAVANTA, u), ayarlar.YILAN_KENAR, 0.35)
            x, y = yol[i]
            pygame.draw.circle(self.yuzey, renk, (x * k, y * k), c * 0.11 * (1 - 0.5 * u) * k + k * 0.5)
        if m >= 2:
            self.bas_ciz(yol, zaman_ms)
        kucuk = pygame.transform.smoothscale(
            self.yuzey, (ayarlar.ARENA_BOYUT, ayarlar.ARENA_BOYUT))
        ekran.blit(kucuk, (ayarlar.ARENA_X, ayarlar.ARENA_Y))

    def bas_ciz(self, yol, zaman_ms):
        """Gözler ve ara sıra çıkan çatal dil."""
        c = ayarlar.HUCRE
        k = self.KATLAMA
        bx, by = yol[0]
        # Baş hangi yöne bakıyor? Başın, yoldaki biraz gerisindeki noktaya göre yönü.
        gx, gy = yol[min(4, len(yol) - 1)]
        dx, dy = bx - gx, by - gy
        uzun = (dx * dx + dy * dy) ** 0.5
        if uzun < 1e-6:
            return
        dx, dy = dx / uzun, dy / uzun           # birim yön
        px, py = -dy, dx                        # yöne dik (göz yanları)
        r = c * 0.44                            # baş yarıçapı

        # Dil: her 2.5 saniyede bir, 0.45 saniye boyunca uzar ve geri çekilir.
        faz = (zaman_ms % 2500) / 450
        if faz < 1:
            boy = c * 0.75 * (faz * 2 if faz < 0.5 else (1 - faz) * 2)
            bas_x, bas_y = bx + dx * r * 0.8, by + dy * r * 0.8
            uc_x, uc_y = bas_x + dx * boy, bas_y + dy * boy
            kalinlik = max(1, round(1.3 * k))
            pygame.draw.line(self.yuzey, ayarlar.ELMA, (bas_x * k, bas_y * k),
                             (uc_x * k, uc_y * k), kalinlik)
            for yan in (-1, 1):                 # çatalın iki ucu
                cx = uc_x + (dx * 0.8 + px * 0.6 * yan) * boy * 0.35
                cy = uc_y + (dy * 0.8 + py * 0.6 * yan) * boy * 0.35
                pygame.draw.line(self.yuzey, ayarlar.ELMA, (uc_x * k, uc_y * k),
                                 (cx * k, cy * k), kalinlik)

        # Gözler: baş merkezinden biraz öne, iki yana. Bebekler gidilen yöne kayar.
        for yan in (-1, 1):
            ex = bx + dx * r * 0.25 + px * r * 0.55 * yan
            ey = by + dy * r * 0.25 + py * r * 0.55 * yan
            pygame.draw.circle(self.yuzey, ayarlar.GOZ_BEYAZ, (ex * k, ey * k), c * 0.2 * k)
            pygame.draw.circle(self.yuzey, ayarlar.GOZ_BEBEK,
                               ((ex + dx * 1.2) * k, (ey + dy * 1.2) * k), c * 0.1 * k)


def elma_ciz(ekran, yem, zaman_ms=0):
    """Elma: soluk mercan, nane yaprak, hafif nabız gibi büyüyüp küçülür."""
    if yem is None:
        return
    c = ayarlar.HUCRE
    cx = ayarlar.ARENA_X + int((yem[0] + 0.5) * c)
    cy = ayarlar.ARENA_Y + int((yem[1] + 0.5) * c) + 1
    r = round(c * 0.33 * (1 + 0.07 * math.sin(zaman_ms / 250)))
    gfxdraw.filled_circle(ekran, cx, cy, r, ayarlar.ELMA)
    gfxdraw.aacircle(ekran, cx, cy, r, ayarlar.ELMA)
    parlak = karisim(ayarlar.ELMA, (255, 255, 255), 0.35)       # küçük parlama
    gfxdraw.filled_circle(ekran, cx - r // 3, cy - r // 3, max(1, r // 4), parlak)
    yaprak = [(cx, cy - r + 1), (cx + 3, cy - r - 3), (cx + 7, cy - r - 2), (cx + 4, cy - r + 1)]
    gfxdraw.filled_polygon(ekran, yaprak, ayarlar.NANE)
    gfxdraw.aapolygon(ekran, yaprak, ayarlar.NANE)


class Goleti:
    """Gece göleti zemini: yuvarlak karolar, küçük taşlar, halkalanan su izleri."""

    def __init__(self):
        c = ayarlar.HUCRE
        boyut = ayarlar.ARENA_BOYUT
        # Değişmeyen kısmı bir kere çizip saklarız (her karede yeniden çizmek boşuna).
        self.sabit = pygame.Surface((boyut, boyut))
        self.sabit.fill(ayarlar.ARENA_ZEMIN)
        self.su_izi_yeri = []          # su izi olacak kareler
        for y in range(ayarlar.IZGARA):
            for x in range(ayarlar.IZGARA):
                renk = ayarlar.KARO_A if (x + y) % 2 else ayarlar.KARO_B
                karo = pygame.Rect(x * c + 1, y * c + 1, c - 2, c - 2)   # 2 px boşluk
                pygame.draw.rect(self.sabit, renk, karo, border_radius=6)
                h = (x * 11 + y * 5) % 13          # her kare için sabit "rastgele" sayı
                if h in (0, 6):                    # bazı karelere küçük taş
                    tas = pygame.Rect(0, 0, 8, 5)
                    tas.center = (x * c + 7 + h, y * c + c - 6)
                    pygame.draw.ellipse(self.sabit, ayarlar.TAS, tas)
                if h == 3:                         # bazılarında su izi
                    self.su_izi_yeri.append((x, y))
        # Su izleri yarı saydam olduğu için ayrı, saydam bir katmana çizilir.
        self.katman = pygame.Surface((boyut, boyut), pygame.SRCALPHA)

    def ciz(self, ekran, zaman_ms):
        c = ayarlar.HUCRE
        self.katman.fill((0, 0, 0, 0))             # katmanı temizle
        for x, y in self.su_izi_yeri:
            genislik = 5 + ((zaman_ms / 400 + x + y) % 3)   # halka büyüyüp küçülür
            halka = pygame.Rect(0, 0, genislik * 2, 6)
            halka.center = (x * c + c // 2, y * c + c // 2)
            pygame.draw.ellipse(self.katman, ayarlar.SU_IZI, halka, 1)
        konum = (ayarlar.ARENA_X, ayarlar.ARENA_Y)
        ekran.blit(self.sabit, konum)
        ekran.blit(self.katman, konum)
