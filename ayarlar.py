"""Görünümle ilgili ayarlar tek yerde: boyutlar ve renkler (Mürekkep paleti)."""

import os

# Pencere
PENCERE_GENISLIK = 900
PENCERE_YUKSEKLIK = 700
BASLIK = "Öğrenen Yılan"
KARE_HIZI = 60                    # saniyede kaç kez çizilsin

# Oyun alanı (gece göleti)
IZGARA = 20                       # 20 x 20 kare (oyun.py ile aynı olmalı)
HUCRE = 20                        # her kare kaç piksel
ARENA_X = 30                      # alanın pencerede sol üst köşesi
ARENA_Y = 100
ARENA_BOYUT = IZGARA * HUCRE      # 400 piksel

# Renkler (R, G, B)
PENCERE_RENGI = (0x1C, 0x1E, 0x26)    # #1C1E26 zemin
ARENA_ZEMIN = (0x1B, 0x1E, 0x26)      # #1B1E26 göletin dibi
KARO_A = (0x26, 0x2A, 0x35)           # #262A35
KARO_B = (0x24, 0x28, 0x33)           # #242833
TAS = (0x32, 0x38, 0x46)              # #323846 küçük taşlar
SU_IZI = (157, 147, 217, 41)          # soluk lavanta, yarı saydam
NANE = (0x8E, 0xC5, 0xB2)             # #8EC5B2 yılanın başı
LAVANTA = (0x9D, 0x93, 0xD9)          # #9D93D9 yılanın kuyruğu
YILAN_KENAR = (0x0E, 0x10, 0x15)      # #0E1015 koyu kenar
ELMA = (0xE3, 0x9A, 0x9A)             # #E39A9A soluk mercan (elma ve dil)
GOZ_BEYAZ = (0xE6, 0xE7, 0xEE)        # #E6E7EE
GOZ_BEBEK = (0x1A, 0x1D, 0x26)        # #1A1D26

# Yazı (Lexend, ücretsiz açık lisanslı; yazi\ klasöründe)
YAZI_KLASORU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yazi")
YAZI_NORMAL = os.path.join(YAZI_KLASORU, "Lexend-Regular.ttf")
YAZI_KALIN = os.path.join(YAZI_KLASORU, "Lexend-SemiBold.ttf")
YAZI_RENGI = (0xE6, 0xE7, 0xEE)       # #E6E7EE
YAZI_SOLUK = (0x9E, 0xA2, 0xB3)       # #9EA2B3

# Oyun hızı
ADIM_SURESI_MS = 150                  # yılan kaç milisaniyede bir kare ilerlesin
