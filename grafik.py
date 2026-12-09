"""Skor grafiği. Nokta hesabı ayrı (grafik_noktalari), çizim ayrı (grafik_ciz)."""

import pygame

import ayarlar


def grafik_noktalari(skorlar, en_cok=60):
    """Skor listesi uzunsa gruplara bölüp her grubun ortalamasını verir ki en_cok noktayı
    geçmesin. Kısa listede skorlar olduğu gibi döner."""
    if len(skorlar) <= en_cok:
        return list(skorlar)
    grup = -(-len(skorlar) // en_cok)          # yukarı yuvarlanmış bölme
    return [sum(skorlar[i:i + grup]) / len(skorlar[i:i + grup])
            for i in range(0, len(skorlar), grup)]


def grafik_ciz(ekran, yazi, kutu, skorlar):
    """kutu (pygame.Rect) içine skor eğrisini çizer."""
    yazi.yaz(ekran, "Skor grafiği", (kutu.x + 14, kutu.y + 10), boy=14, kalin=True)
    nokta = grafik_noktalari(skorlar)
    alan = pygame.Rect(kutu.x + 14, kutu.y + 38, kutu.width - 28, kutu.height - 54)
    if len(nokta) < 2:
        yazi.yaz(ekran, "Henüz veri yok", (alan.x, alan.centery - 8), boy=12,
                 renk=ayarlar.YAZI_SOLUK)
        return
    en_yuksek = max(max(nokta), 1)
    xler = [alan.x + i * alan.width / (len(nokta) - 1) for i in range(len(nokta))]
    yler = [alan.bottom - d / en_yuksek * alan.height for d in nokta]
    cizgi = list(zip(xler, yler))
    # Eğrinin altını soluk doldur
    dolgu = pygame.Surface(kutu.size, pygame.SRCALPHA)
    gorece = [(x - kutu.x, y - kutu.y) for x, y in cizgi]
    pygame.draw.polygon(dolgu, (*ayarlar.NANE, 35),
                        gorece + [(gorece[-1][0], alan.bottom - kutu.y),
                                  (gorece[0][0], alan.bottom - kutu.y)])
    ekran.blit(dolgu, kutu.topleft)
    pygame.draw.lines(ekran, ayarlar.NANE, False, cizgi, 2)
    yazi.yaz_sag(ekran, "en çok %d" % round(en_yuksek), kutu.right - 14, kutu.y + 12,
                 boy=11, renk=ayarlar.YAZI_SOLUK)
