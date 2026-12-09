"""Eğitim: yılan oynar, Q tablosu öğrenir. Ekran yok: yalnız hesap."""

import random

from oyun import Oyun, YEM_YEDI, CARPTI
from qtablo import QTablo, EYLEMLER

# Ödül kuralları: yılanın "iyi / kötü" bilgisi yalnız buradan gelir.
ODUL_YEM = 10        # yem yedi
ODUL_CARPMA = -10    # duvara ya da kendine çarptı
ODUL_NORMAL = 0      # başka bir şey olmadı

EN_FAZLA_ADIM = 1000   # bir bölümde bu kadar adımdan sonra durdur (sonsuz daireye karşı)


def odul_hesapla(sonuc, yem=ODUL_YEM, carpma=ODUL_CARPMA):
    """adim()'ın sonucunu (NORMAL / YEM_YEDI / CARPTI) ödüle çevirir.
    yem ve carpma ayarlanabilir (ekrandaki kaydırıcılar bunları değiştirir)."""
    if sonuc == YEM_YEDI:
        return yem
    if sonuc == CARPTI:
        return carpma
    return ODUL_NORMAL


def eylem_sec(tablo, durum, epsilon, rastgele):
    """ε-açgözlü seçim: epsilon olasılıkla rastgele dene, yoksa tablodaki en iyiyi yap."""
    if rastgele.random() < epsilon:
        return rastgele.choice(EYLEMLER)
    return tablo.en_iyi_eylem(durum)


def ogrenme_adimi(tablo, oyun, epsilon, rastgele, yem_odulu=ODUL_YEM, carpma_odulu=ODUL_CARPMA):
    """Tek adım: bak, seç, hamle yap, ödülü al, tabloyu güncelle. (eylem, sonuc) döner.
    Ekrandaki canlı eğitim bunu her adımda çağırır."""
    durum = oyun.gorus()
    eylem = eylem_sec(tablo, durum, epsilon, rastgele)
    sonuc = oyun.hamle(eylem)
    odul = odul_hesapla(sonuc, yem_odulu, carpma_odulu)
    tablo.ogren(durum, eylem, odul, oyun.gorus(), oyun.bitti)
    return eylem, sonuc


def bolum_oyna(tablo, epsilon, rastgele, tohum=None, en_fazla_adim=EN_FAZLA_ADIM):
    """Bir oyun baştan sona oynanır, her adımda tablo öğrenir. (skor, adım sayısı) döner."""
    oyun = Oyun(tohum=tohum)
    adim_sayisi = 0
    while not oyun.bitti and adim_sayisi < en_fazla_adim:
        ogrenme_adimi(tablo, oyun, epsilon, rastgele)
        adim_sayisi += 1
    return oyun.skor, adim_sayisi


# ---- Parça 5: çok bölüm ve ε'un azalması ----
EPSILON_BASLA = 1.0     # başta tamamen keşfet
EPSILON_EN_AZ = 0.01    # sonda bile %1 deneme kalsın
EPSILON_CARPAN = 0.995  # her bölümden sonra ε bununla çarpılır


def egit(tablo, bolum_sayisi, tohum=None,
         epsilon_basla=EPSILON_BASLA, epsilon_en_az=EPSILON_EN_AZ,
         epsilon_carpan=EPSILON_CARPAN):
    """Yılanı bolum_sayisi kadar oynatır; her bölümde ε biraz azalır.
    Her bölümün skorunu içeren liste döner (öğrenme eğrisi bunun üstünden çizilir)."""
    rastgele = random.Random(tohum)
    epsilon = epsilon_basla
    skorlar = []
    for _ in range(bolum_sayisi):
        skor, _adim = bolum_oyna(tablo, epsilon, rastgele)
        skorlar.append(skor)
        epsilon = max(epsilon_en_az, epsilon * epsilon_carpan)
    return skorlar


def ortalamalar(skorlar, grup=100):
    """Skorları gruplara böler, her grubun ortalamasını verir (eğriyi düzleştirir)."""
    return [sum(skorlar[i:i + grup]) / len(skorlar[i:i + grup])
            for i in range(0, len(skorlar), grup)]


def degerlendir(beyin, oyun_sayisi=100, tohum_baslangic=1000, en_fazla_adim=EN_FAZLA_ADIM):
    """Beyni rastgele deneme OLMADAN oynatır, öğrenmeden. Ortalama skor döner.
    Aynı tohumlar kullanıldığı için iki beyin adil karşılaştırılır (aynı yem yerleri)."""
    toplam = 0
    for i in range(oyun_sayisi):
        oyun = Oyun(tohum=tohum_baslangic + i)
        adim = 0
        while not oyun.bitti and adim < en_fazla_adim:
            oyun.hamle(beyin.en_iyi_eylem(oyun.gorus()))
            adim += 1
        toplam += oyun.skor
    return toplam / oyun_sayisi
