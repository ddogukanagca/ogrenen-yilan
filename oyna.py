"""Ana dosya: pencereyi açar ve oyun döngüsünü çalıştırır."""

import random

import pygame

import ayarlar
from girdi import TUS_YONU, YonKuyrugu
from gorunum import Goleti, Yazi, YilanCizici, akici_noktalar, elma_ciz
from oyun import Oyun, SOL, DUZ, SAG


def demo_karar(oyun):
    """GEÇİCİ: yılan kendi kendine dolaşsın diye. Öğrenen yapay zeka
    (Ders 3) gelince bunun yerini o alacak."""
    onde, sagda, solda = oyun.gorus()[0:3]
    secenek = []
    if not onde:
        secenek += [DUZ] * 4
    if not sagda:
        secenek.append(SAG)
    if not solda:
        secenek.append(SOL)
    return random.choice(secenek) if secenek else DUZ


def main():
    pygame.init()
    ekran = pygame.display.set_mode(
        (ayarlar.PENCERE_GENISLIK, ayarlar.PENCERE_YUKSEKLIK))
    pygame.display.set_caption(ayarlar.BASLIK)
    saat = pygame.time.Clock()
    goleti = Goleti()
    cizici = YilanCizici()
    yazi = Yazi()
    kuyruk = YonKuyrugu()

    oyun = Oyun(ayarlar.IZGARA)
    onceki = list(oyun.govde)          # bir önceki adımdaki gövde (süzülme için)
    son_adim = pygame.time.get_ticks()
    mod = "demo"                       # "demo": yapay oyuncu, "elle": sen oynuyorsun
    bekliyor = False                   # elle modda ilk tuşu bekliyor mu?

    calisiyor = True
    while calisiyor:
        simdi = pygame.time.get_ticks()

        # 1) Olayları oku: pencereyi kapatma, tuşlar...
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False
            elif olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    calisiyor = False
                elif olay.key in TUS_YONU:
                    if mod == "demo":              # ilk tuş: yeni oyun, sen oynarsın
                        mod = "elle"
                        oyun = Oyun(ayarlar.IZGARA)
                        onceki = list(oyun.govde)
                        kuyruk.temizle()
                        bekliyor = True
                    kuyruk.ekle(TUS_YONU[olay.key], oyun.yon)
                    if bekliyor and kuyruk.liste:  # ilk geçerli tuş oyunu başlatır
                        bekliyor = False
                        son_adim = simdi
                elif olay.key == pygame.K_SPACE and mod == "elle":
                    mod = "demo"                   # yapay oyuncuya dön
                    oyun = Oyun(ayarlar.IZGARA)
                    onceki = list(oyun.govde)
                    kuyruk.temizle()
                    bekliyor = False

        # 2) Oyunu ilerlet: belli aralıkla bir adım
        if not bekliyor and simdi - son_adim >= ayarlar.ADIM_SURESI_MS:
            son_adim = simdi
            onceki = list(oyun.govde)          # adımdan önceki hâli sakla
            if mod == "demo":
                oyun.hamle(demo_karar(oyun))
            else:
                yon = kuyruk.al()
                if yon:
                    oyun.yon_degistir(yon)
                oyun.adim()
            if oyun.bitti:
                oyun = Oyun(ayarlar.IZGARA)    # çarpınca baştan başla
                onceki = list(oyun.govde)
                kuyruk.temizle()
                if mod == "elle":
                    bekliyor = True            # yeni oyun, tuşa basınca başlar

        # Adımın ne kadarı geçti? 0 ile 1 arası. Bununla iki kare arasını dolduruyoruz.
        alpha = min(1.0, (simdi - son_adim) / ayarlar.ADIM_SURESI_MS)

        # 3) Çiz
        ekran.fill(ayarlar.PENCERE_RENGI)
        yazi.yaz(ekran, "Öğrenen Yılan", (30, 28), boy=26, kalin=True)
        yazi.yaz(ekran, "Skor: %d" % oyun.skor, (30, 66), boy=15, renk=ayarlar.YAZI_SOLUK)
        goleti.ciz(ekran, simdi)
        elma_ciz(ekran, oyun.yem, simdi)
        cizici.ciz(ekran, akici_noktalar(onceki, oyun.govde, alpha), simdi)
        if mod == "demo":
            ipucu = "Yapay oyuncu oynuyor. Sen oynamak için bir ok tuşuna bas."
        elif bekliyor:
            ipucu = "Başlamak için bir ok tuşuna bas (ya da W A S D)."
        else:
            ipucu = "Ok tuşları ya da W A S D  ·  Boşluk: yapay oyuncu  ·  Esc: çık"
        yazi.yaz(ekran, ipucu, (ayarlar.ARENA_X, ayarlar.ARENA_Y + ayarlar.ARENA_BOYUT + 14),
                 boy=14, renk=ayarlar.YAZI_SOLUK)
        pygame.display.flip()          # çizileni ekrana ver

        # 4) Hızı sınırla
        saat.tick(ayarlar.KARE_HIZI)

    pygame.quit()


if __name__ == "__main__":
    main()
