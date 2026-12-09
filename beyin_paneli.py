"""Canlı beyin paneli: yılanın o an ne "gördüğünü" ve neye karar verdiğini çizer.

İki görünüm:
  * Q tablosu: yanan girişler -> Sol / Düz / Sağ puanları
  * Sinir ağı: giriş -> gizli katman 1 -> gizli katman 2 -> Sol / Düz / Sağ
    (gizli nöronların parlaklığı gerçek hesaptan gelir; ağ bir şey "düşündükçe" yanıp söner)"""

import pygame

import ayarlar
from panel import kart_ciz

GIRIS_ADLARI = ["Tehlike önde", "Tehlike sağda", "Tehlike solda",
                "Gidiş yukarı", "Gidiş aşağı", "Gidiş sola", "Gidiş sağa",
                "Yem yukarıda", "Yem aşağıda", "Yem solda", "Yem sağda"]
CIKIS_ADLARI = ["Sol", "Düz", "Sağ"]
EYLEM_YAZISI = ["sola dön", "düz git", "sağa dön"]
NEGATIF = (0xE3, 0x9A, 0x9A)          # eksi ağırlıklar soluk mercan


def en_iyi_index(puanlar):
    """En yüksek puanın sırası. Hepsi eşitse (tablo bu durumu hiç görmediyse) None."""
    if max(puanlar) == min(puanlar):
        return None
    return list(puanlar).index(max(puanlar))


def karisim(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _baglantilar(katman, kaynak_y, kaynak_x, hedef_y, hedef_x, w, kaynak_etki, kutu):
    """Kaynak nöronlardan hedeflere çizgi çizer. Yalnız etkin (>0) kaynaklar çizilir;
    çizginin belirginliği |ağırlık x etki| ile orantılı, eksi ağırlıklar mercan renkte."""
    gucler = [[abs(w[i, j]) * kaynak_etki[i] for j in range(w.shape[1])]
              for i in range(w.shape[0])]
    en_cok = max((g for satir in gucler for g in satir), default=0) or 1.0
    for i in range(w.shape[0]):
        if kaynak_etki[i] <= 0:
            continue
        for j in range(w.shape[1]):
            alfa = int(18 + 140 * gucler[i][j] / en_cok)
            renk = ayarlar.NANE if w[i, j] >= 0 else NEGATIF
            pygame.draw.line(katman, (*renk, alfa),
                             (kaynak_x - kutu.x, kaynak_y[i] - kutu.y),
                             (hedef_x - kutu.x, hedef_y[j] - kutu.y), 1)


def beyin_paneli_ciz(ekran, yazi, durum, puanlar, secilen, secim_notu, alt_yazi, ag=None):
    """durum: 11 tane 0/1. puanlar: [Sol, Düz, Sağ]. secilen: 0/1/2 ya da None.
    ag verilirse (Ag nesnesi) sinir ağı görünümü, verilmezse Q tablosu görünümü çizilir."""
    kutu = pygame.Rect(ayarlar.PANEL_X, ayarlar.PANEL_Y,
                       ayarlar.PANEL_GENISLIK, ayarlar.PANEL_YUKSEKLIK)
    kart_ciz(ekran, kutu)
    yazi.yaz(ekran, "Canlı beyin", (kutu.x + 18, kutu.y + 14), boy=16, kalin=True)

    if ag is None:
        giris_x, cikis_x = kutu.x + 190, kutu.x + 318
        yazi.yaz_orta(ekran, "Gördüğü", kutu.x + 140, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)
        yazi.yaz_orta(ekran, "Karar", kutu.x + 346, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)
    else:
        giris_x, h1_x, h2_x, cikis_x = kutu.x + 150, kutu.x + 214, kutu.x + 262, kutu.x + 318
        yazi.yaz_orta(ekran, "Gördüğü", kutu.x + 90, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)
        yazi.yaz_orta(ekran, "Düşündüğü", (h1_x + h2_x) // 2, kutu.y + 52, boy=12,
                      renk=ayarlar.YAZI_SOLUK)
        yazi.yaz_orta(ekran, "Karar", kutu.x + 350, kutu.y + 52, boy=12, renk=ayarlar.YAZI_SOLUK)

    giris_y = [kutu.y + 90 + i * 24 for i in range(11)]
    cikis_y = [kutu.y + 130, kutu.y + 210, kutu.y + 290]
    katman = pygame.Surface(kutu.size, pygame.SRCALPHA)

    if ag is None:
        # Q tablosu: yanan girişlerden üç çıkışa soluk çizgiler (seçilene daha belirgin)
        for i, yanik in enumerate(durum):
            if not yanik:
                continue
            for j in range(3):
                alfa, kalinlik = (150, 2) if j == secilen else (35, 1)
                pygame.draw.line(katman, (*ayarlar.NANE, alfa),
                                 (giris_x - kutu.x, giris_y[i] - kutu.y),
                                 (cikis_x - kutu.x, cikis_y[j] - kutu.y), kalinlik)
        gizli = []
    else:
        katmanlar = ag.ileri_ayrintili(durum)
        h1, h2 = katmanlar[1], katmanlar[2]
        h_y = [kutu.y + 210 + int((j - 3.5) * 26) for j in range(8)]
        _baglantilar(katman, giris_y, giris_x, h_y, h1_x, ag.w[0], [float(d) for d in durum], kutu)
        _baglantilar(katman, h_y, h1_x, h_y, h2_x, ag.w[1], [float(a) for a in h1], kutu)
        _baglantilar(katman, h_y, h2_x, cikis_y, cikis_x, ag.w[2], [float(a) for a in h2], kutu)
        gizli = [(h1, h1_x, h_y), (h2, h2_x, h_y)]
    ekran.blit(katman, kutu.topleft)

    for i, ad in enumerate(GIRIS_ADLARI):
        yanik = durum[i]
        yazi.yaz_sag(ekran, ad, giris_x - 14, giris_y[i] - 9, boy=13, kalin=bool(yanik),
                     renk=ayarlar.YAZI_RENGI if yanik else ayarlar.YAZI_SOLUK)
        pygame.draw.circle(ekran, ayarlar.GIRIS_YANIK if yanik else ayarlar.SOLUK_NOKTA,
                           (giris_x, giris_y[i]), 5)

    for etkiler, x, ys in gizli:                 # gizli nöronlar: etkinliğe göre parlar
        en_cok = max(max(etkiler), 1e-9)
        for a, y in zip(etkiler, ys):
            renk = karisim(ayarlar.SOLUK_NOKTA, ayarlar.NANE, a / en_cok) if a > 0 else ayarlar.SOLUK_NOKTA
            pygame.draw.circle(ekran, renk, (x, y), 6)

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
    yazi.yaz_orta(ekran, alt_yazi, kutu.centerx, kutu.y + 372, boy=11, renk=ayarlar.YAZI_SOLUK)
