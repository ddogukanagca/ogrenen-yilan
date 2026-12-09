"""Ekranın üstündeki şerit: yalnız çizer. Hesabı istatistik.py yapar."""

import pygame

import ayarlar
from morpik import morpik_ciz


def ust_serit_ciz(ekran, yazi, ogeler):
    """Solda Morpik ve oyunun adı, sağda (etiket, değer) çiftleri.

    ogeler: [("Oyun", 240), ("Skor", 1), ...]. Sağ kenardan başlayıp sola dizilir."""
    morpik_ciz(ekran, (30, 20), piksel=3)
    yazi.yaz(ekran, "Öğrenen Yılan", (90, 22), boy=26, kalin=True)

    sag = ayarlar.PENCERE_GENISLIK - 30
    y = 34
    for etiket, deger in reversed(ogeler):
        deger_yuzey = yazi.font(15, True).render(str(deger), True, ayarlar.YAZI_RENGI)
        etiket_yuzey = yazi.font(15).render(etiket, True, ayarlar.YAZI_SOLUK)
        ekran.blit(deger_yuzey, (sag - deger_yuzey.get_width(), y))
        sag -= deger_yuzey.get_width() + 6
        ekran.blit(etiket_yuzey, (sag - etiket_yuzey.get_width(), y))
        sag -= etiket_yuzey.get_width() + 24


def kart_ciz(ekran, kutu, baslik=None, yazi=None):
    """Yuvarlak köşeli, ince çerçeveli kart (Mürekkep teması)."""
    pygame.draw.rect(ekran, ayarlar.KART_RENGI, kutu, border_radius=14)
    pygame.draw.rect(ekran, ayarlar.CIZGI_RENGI, kutu, width=1, border_radius=14)
    if baslik and yazi:
        yazi.yaz(ekran, baslik, (kutu.x + 18, kutu.y + 12), boy=14, kalin=True)
