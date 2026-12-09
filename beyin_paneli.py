"""Canlı beyin paneli: yılanın o an ne "gördüğünü" ve neye karar verdiğini çizer.

Sinir ağına (Ders 5) kadar burada Q tablosunun puanları görünür: yanan girişler
(gördüğü 11 bilgi) -> Sol / Düz / Sağ puanları."""

import pygame

import ayarlar
from panel import kart_ciz

GIRIS_ADLARI = ["Tehlike önde", "Tehlike sağda", "Tehlike solda",
                "Gidiş yukarı", "Gidiş aşağı", "Gidiş sola", "Gidiş sağa",
                "Yem yukarıda", "Yem aşağıda", "Yem solda", "Yem sağda"]
CIKIS_ADLARI = ["Sol", "Düz", "Sağ"]
EYLEM_YAZISI = ["sola dön", "düz git", "sağa dön"]


def en_iyi_index(puanlar):
    """En yüksek puanın sırası. Hepsi eşitse (tablo bu durumu hiç görmediyse) None."""
    if max(puanlar) == min(puanlar):
        return None
    return puanlar.index(max(puanlar))


def beyin_paneli_ciz(ekran, yazi, durum, puanlar, secilen, secim_notu, durum_sayisi):
    """durum: 11 tane 0/1. puanlar: [Sol, Düz, Sağ]. secilen: 0/1/2 ya da None."""
    kutu = pygame.Rect(ayarlar.PANEL_X, ayarlar.PANEL_Y,
                       ayarlar.PANEL_GENISLIK, ayarlar.PANEL_YUKSEKLIK)
    kart_ciz(ekran, kutu)
    yazi.yaz(ekran, "Canlı beyin", (kutu.x + 18, kutu.y + 14), boy=16, kalin=True)
    yazi.yaz_orta(ekran, "Gördüğü", kutu.x + 140, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)
    yazi.yaz_orta(ekran, "Karar", kutu.x + 346, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)

    giris_x = kutu.x + 190
    cikis_x = kutu.x + 318
    giris_y = [kutu.y + 90 + i * 24 for i in range(11)]
    cikis_y = [kutu.y + 130, kutu.y + 210, kutu.y + 290]

    # Bağlantılar: yanan girişlerden üç çıkışa soluk çizgiler (seçilene daha belirgin)
    katman = pygame.Surface(kutu.size, pygame.SRCALPHA)
    for i, yanik in enumerate(durum):
        if not yanik:
            continue
        for j in range(3):
            alfa, kalinlik = (150, 2) if j == secilen else (35, 1)
            pygame.draw.line(katman, (*ayarlar.NANE, alfa),
                             (giris_x - kutu.x, giris_y[i] - kutu.y),
                             (cikis_x - kutu.x, cikis_y[j] - kutu.y), kalinlik)
    ekran.blit(katman, kutu.topleft)

    for i, ad in enumerate(GIRIS_ADLARI):
        yanik = durum[i]
        yazi.yaz_sag(ekran, ad, giris_x - 14, giris_y[i] - 9, boy=13, kalin=bool(yanik),
                     renk=ayarlar.YAZI_RENGI if yanik else ayarlar.YAZI_SOLUK)
        pygame.draw.circle(ekran, ayarlar.GIRIS_YANIK if yanik else ayarlar.SOLUK_NOKTA,
                           (giris_x, giris_y[i]), 5)

    for j, ad in enumerate(CIKIS_ADLARI):
        secili = (j == secilen)
        pygame.draw.circle(ekran, ayarlar.NANE if secili else ayarlar.SOLUK_NOKTA,
                           (cikis_x, cikis_y[j]), 20 if secili else 12)
        yazi.yaz(ekran, ad, (cikis_x + 26, cikis_y[j] - 17), boy=14, kalin=secili,
                 renk=ayarlar.YAZI_RENGI if secili else ayarlar.YAZI_SOLUK)
        yazi.yaz(ekran, "%.1f" % puanlar[j], (cikis_x + 26, cikis_y[j] + 1), boy=12,
                 renk=ayarlar.YAZI_RENGI if secili else ayarlar.YAZI_SOLUK)

    yazi.yaz_orta(ekran, secim_notu, kutu.centerx, kutu.y + 346, boy=14, kalin=True,
                  renk=ayarlar.NANE)
    yazi.yaz_orta(ekran, "Q tablosu: %d durum" % durum_sayisi, kutu.centerx, kutu.y + 372,
                  boy=11, renk=ayarlar.YAZI_SOLUK)
