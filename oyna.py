"""Ana dosya: pencereyi açar, parçaları birbirine bağlar ve oyun döngüsünü çalıştırır.

Üç mod var:
  "yz"   : yapay zeka öğrendiği tabloyla oynar (keşif yok, öğrenme yok)
  "egit" : yapay zeka oynarken öğrenir (rastgele deneme + tablo güncelleme)
  "elle" : sen oynarsın
"""

import os
import random

import pygame

import ayarlar
from arayuz import Dugme, IpucuYoneticisi, Kaydirici, ipucu_ciz
from beyin_paneli import EYLEM_YAZISI, beyin_paneli_ciz, en_iyi_index
from egitim import ODUL_CARPMA, ODUL_YEM, ogrenme_adimi
from girdi import TUS_YONU, YonKuyrugu
from gorunum import Goleti, Yazi, YilanCizici, akici_noktalar, elma_ciz
from grafik import grafik_ciz
from istatistik import Istatistik
from dqn import DQNAjan
from kayit import ag_kaydet, ag_yukle, kaydet, yukle
from oyun import Oyun
from panel import kart_ciz, ust_serit_ciz
from qtablo import QTablo


def beyin_yolu(tur="tablo"):
    dosya = ayarlar.AG_DOSYASI if tur == "ag" else ayarlar.BEYIN_DOSYASI
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), dosya)


def beyin_kur(tur):
    """Kayıt dosyası varsa ondan, yoksa boş bir beyin kurar."""
    yol = beyin_yolu(tur)
    var = os.path.exists(yol)
    if tur == "ag":
        return ag_yukle(yol) if var else DQNAjan()
    return yukle(yol) if var else QTablo()


class Uygulama:
    def __init__(self):
        pygame.init()
        self.ekran = pygame.display.set_mode(
            (ayarlar.PENCERE_GENISLIK, ayarlar.PENCERE_YUKSEKLIK))
        pygame.display.set_caption(ayarlar.BASLIK)
        self.saat = pygame.time.Clock()
        self.goleti = Goleti()
        self.cizici = YilanCizici()
        self.yazi = Yazi()
        self.kuyruk = YonKuyrugu()
        self.istatistikler = {"tablo": Istatistik(), "ag": Istatistik()}   # her beynin kendi skorları
        self.rastgele = random.Random()
        self.ipucu = IpucuYoneticisi()

        self.beyinler = {"tablo": beyin_kur("tablo"), "ag": beyin_kur("ag")}
        self.beyin_turu = "tablo"      # ekranda hangi beyin çalışıyor: "tablo" ya da "ag"

        self.mod = "yz"
        self.bekliyor = False          # elle modda ilk tuşu bekliyor mu?
        self.birikim = 0.0             # biriken "adım hakkı" (hız bununla ilerler)
        self.son_zaman = pygame.time.get_ticks()
        self.son_eylem = None          # yapay zekanın son seçtiği Sol/Düz/Sağ
        self.mesaj = ("", 0)           # (yazı, bitiş zamanı) kısa süre görünen bilgi
        self.yeni_oyun()
        self.arayuz_kur()

    @property
    def beyin(self):
        return self.beyinler[self.beyin_turu]

    @property
    def istatistik(self):
        return self.istatistikler[self.beyin_turu]

    def beyin_sec(self, tur):
        if tur != self.beyin_turu:
            self.beyin_turu = tur
            self.mod_degistir("yz" if self.mod == "egit" else self.mod)   # eğitim durur, oyun baştan

    # ---------- kurulum ----------
    def arayuz_kur(self):
        x1 = ayarlar.AYAR_X + 20
        x2 = x1 + 295
        genislik = 285
        y1 = ayarlar.ALT_Y + 46
        y2 = ayarlar.ALT_Y + 80
        self.hiz_k = Kaydirici(x1, y1, genislik, "Hız", ayarlar.HIZ_EN_AZ, ayarlar.HIZ_EN_COK,
                               1000 / ayarlar.ADIM_SURESI_MS, log=True,
                               bicim=lambda d: ("%d/sn" % d) if d >= 100 else ("%.1f/sn" % d))
        self.yem_k = Kaydirici(x1, y2, genislik, "Yem ödülü", 1, 30, ODUL_YEM, tam=True,
                               bicim=lambda d: "+%d" % d)
        self.carpma_k = Kaydirici(x2, y1, genislik, "Çarpma cezası", 1, 30, -ODUL_CARPMA,
                                  tam=True, bicim=lambda d: "-%d" % d)
        self.eps_k = Kaydirici(x2, y2, genislik, "Rastgele deneme", 0.0, 1.0, 0.1,
                               bicim=lambda d: "%d%%" % round(d * 100))
        self.kaydiricilar = [self.hiz_k, self.yem_k, self.carpma_k, self.eps_k]

        gen = (ayarlar.PENCERE_GENISLIK - 60 - 3 * 12) // 4

        def kutu(i):
            return (30 + i * (gen + 12), ayarlar.DUGME_Y, gen, ayarlar.DUGME_YUKSEKLIK)

        px = ayarlar.PANEL_X + ayarlar.PANEL_GENISLIK
        self.tablo_d = Dugme((px - 168, ayarlar.PANEL_Y + 10, 72, 26), "Tablo", boy=13, ust=4)
        self.ag_d = Dugme((px - 90, ayarlar.PANEL_Y + 10, 72, 26), "Ağ", boy=13, ust=4)
        self.egit_d = Dugme(kutu(0), "Eğit", birincil=True)
        self.elle_d = Dugme(kutu(1), "Sen de oyna")
        self.kaydet_d = Dugme(kutu(2), "Kaydet")
        self.yukle_d = Dugme(kutu(3), "Yükle")

    # ---------- oyun yönetimi ----------
    def yeni_oyun(self):
        self.oyun = Oyun(ayarlar.IZGARA)
        self.onceki = list(self.oyun.govde)    # bir önceki adımdaki gövde (süzülme için)
        self.kuyruk.temizle()
        self.birikim = 0.0
        self.son_eylem = None

    def mod_degistir(self, yeni):
        self.mod = yeni
        self.bekliyor = (yeni == "elle")
        self.yeni_oyun()
        if yeni == "egit" and self.beyin.bos_mu():
            self.eps_k.deger = 1.0             # boş tabloyla başlıyorsak baştan keşfet

    def bilgi(self, yazi):
        self.mesaj = (yazi, pygame.time.get_ticks() + 3000)

    def etkin_hiz(self):
        h = self.hiz_k.deger
        return min(h, ayarlar.ELLE_EN_COK_HIZ) if self.mod == "elle" else h

    def bir_adim(self):
        self.onceki = list(self.oyun.govde)    # adımdan önceki hâli sakla
        if self.mod == "elle":
            yon = self.kuyruk.al()
            if yon:
                self.oyun.yon_degistir(yon)
            self.oyun.adim()
            self.son_eylem = None
        elif self.mod == "egit":
            self.son_eylem, _ = ogrenme_adimi(
                self.beyin, self.oyun, self.eps_k.deger, self.rastgele,
                self.yem_k.deger, -self.carpma_k.deger)
        else:
            eylem = self.beyin.en_iyi_eylem(self.oyun.gorus())
            self.oyun.hamle(eylem)
            self.son_eylem = eylem
        if self.oyun.bitti:
            self.oyun_bitti()

    def oyun_bitti(self):
        if self.mod != "elle":                 # yalnız yapay zekanın oyunları sayılır
            self.istatistik.oyun_bitti(self.oyun.skor)
        if self.mod == "egit":                 # her oyundan sonra biraz daha az rastgele
            self.eps_k.deger = max(ayarlar.EPSILON_ALT_SINIR,
                                   self.eps_k.deger * ayarlar.EPSILON_CARPAN)
        self.yeni_oyun()
        if self.mod == "elle":
            self.bekliyor = True               # yeni oyun, tuşa basınca başlar

    # ---------- olaylar ----------
    def olaylari_isle(self):
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                return False
            if olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_ESCAPE:
                    return False
                self.tus(olay.key)
            for k in self.kaydiricilar:
                k.olay(olay)
            if self.tablo_d.olay(olay):
                self.beyin_sec("tablo")
            if self.ag_d.olay(olay):
                self.beyin_sec("ag")
            if self.egit_d.olay(olay):
                self.mod_degistir("yz" if self.mod == "egit" else "egit")
            if self.elle_d.olay(olay):
                self.mod_degistir("yz" if self.mod == "elle" else "elle")
            if self.kaydet_d.olay(olay):
                if self.beyin_turu == "ag":
                    ag_kaydet(self.beyin, beyin_yolu("ag"))
                else:
                    kaydet(self.beyin, beyin_yolu("tablo"))
                self.bilgi("Beyin kaydedildi (%s)" % self.beyin.ozet())
            if self.yukle_d.olay(olay):
                yol = beyin_yolu(self.beyin_turu)
                if os.path.exists(yol):
                    self.beyinler[self.beyin_turu] = beyin_kur(self.beyin_turu)
                    self.bilgi("Beyin yüklendi (%s)" % self.beyin.ozet())
                else:
                    self.bilgi("Kayıtlı beyin dosyası yok")
        return True

    def tus(self, tus):
        if tus in TUS_YONU:
            if self.mod != "elle":             # ilk ok tuşu: yeni oyun, sen oynarsın
                self.mod_degistir("elle")
            self.kuyruk.ekle(TUS_YONU[tus], self.oyun.yon)
            if self.bekliyor and self.kuyruk.liste:
                self.bekliyor = False          # ilk geçerli tuş oyunu başlatır
                self.birikim = 0.0
        elif tus == pygame.K_SPACE and self.mod == "elle":
            self.mod_degistir("yz")
        elif tus in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
            self.hiz_k.deger = self.hiz_k.deger * ayarlar.HIZ_CARPAN
        elif tus in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.hiz_k.deger = self.hiz_k.deger / ayarlar.HIZ_CARPAN

    # ---------- ilerletme ----------
    def ilerlet(self, simdi):
        gecen = min(simdi - self.son_zaman, 100)   # pencere donarsa patlamasın
        self.son_zaman = simdi
        if self.bekliyor:
            return
        self.birikim += gecen / 1000 * self.etkin_hiz()
        baslangic = pygame.time.get_ticks()
        adet = 0
        while self.birikim >= 1 and adet < 2000:
            self.birikim -= 1
            self.bir_adim()
            adet += 1
            if pygame.time.get_ticks() - baslangic > 14:   # kare süresini aşma: ekran donmasın
                self.birikim = min(self.birikim, 1.0)
                break

    # ---------- çizim ----------
    def secim_bilgisi(self, puanlar):
        """Panelin altındaki yazı ve vurgulanacak çıkış: şu anki durumda en yüksek puanlı hamle.
        Yapay zeka modunda yılan tam olarak bunu yapar; eğitimde (rastgele deneme olabilir)
        ve elle oynarken bu yalnızca beynin önerisidir."""
        oneri = en_iyi_index(puanlar)
        if oneri is None:
            return None, "Beynin önerisi yok (bu durumu hiç görmedi)"
        onek = "Seçilen: " if self.mod == "yz" else "Beynin önerisi: "
        return oneri, onek + EYLEM_YAZISI[oneri]

    def ciz(self, simdi):
        ekran, yazi = self.ekran, self.yazi
        ekran.fill(ayarlar.PENCERE_RENGI)
        ist = self.istatistik
        ust_serit_ciz(ekran, yazi, [
            ("Oyun", ist.oyun_sayisi() + 1),
            ("Skor", self.oyun.skor),
            ("Rekor", ist.rekor),
            ("Son %d oyun ort." % ist.son_n, "%.1f" % ist.son_ortalama()),
        ])
        mod_adi = {"yz": "Yapay zeka", "egit": "Eğitim", "elle": "Sen oynuyorsun"}[self.mod]
        beyin_adi = "Sinir ağı" if self.beyin_turu == "ag" else "Q tablosu"
        yazi.yaz(ekran, "Mod: %s  ·  Beyin: %s" % (mod_adi, beyin_adi), (90, 66), boy=13,
                 renk=ayarlar.LAVANTA)

        # Oyun alanı
        alpha = 1.0 if self.bekliyor else min(1.0, self.birikim)
        self.goleti.ciz(ekran, simdi)
        elma_ciz(ekran, self.oyun.yem, simdi)
        self.cizici.ciz(ekran, akici_noktalar(self.onceki, self.oyun.govde, alpha), simdi)

        # Canlı beyin
        durum = self.oyun.gorus()
        puanlar = self.beyin.puanlar(durum)
        secilen, secim_notu = self.secim_bilgisi(puanlar)
        beyin_paneli_ciz(ekran, yazi, durum, puanlar, secilen, secim_notu, self.beyin.ozet(),
                         ag=self.beyin.ag if self.beyin_turu == "ag" else None)
        self.tablo_d.birincil = (self.beyin_turu == "tablo")
        self.ag_d.birincil = (self.beyin_turu == "ag")
        fare = pygame.mouse.get_pos()
        self.tablo_d.ciz(ekran, yazi, fare)
        self.ag_d.ciz(ekran, yazi, fare)

        # Alt satır: skor grafiği ve ayarlar
        yuk = ayarlar.ALT_YUKSEKLIK
        grafik_kutu = pygame.Rect(ayarlar.GRAFIK_X, ayarlar.ALT_Y, ayarlar.GRAFIK_GENISLIK, yuk)
        kart_ciz(ekran, grafik_kutu)
        grafik_ciz(ekran, yazi, grafik_kutu, ist.skorlar)
        ayar_kutu = pygame.Rect(ayarlar.AYAR_X, ayarlar.ALT_Y, ayarlar.AYAR_GENISLIK, yuk)
        kart_ciz(ekran, ayar_kutu, "Ayarlar", yazi)
        for k in self.kaydiricilar:
            k.ciz(ekran, yazi)

        # Düğmeler
        self.egit_d.metin = "Durdur" if self.mod == "egit" else "Eğit"
        self.elle_d.metin = "Yapay zekaya dön" if self.mod == "elle" else "Sen de oyna"
        for d in (self.egit_d, self.elle_d, self.kaydet_d, self.yukle_d):
            d.ciz(ekran, yazi, fare)

        # İpucu satırı
        if self.mesaj[0] and simdi < self.mesaj[1]:
            ipucu, renk = self.mesaj[0], ayarlar.NANE
        else:
            renk = ayarlar.YAZI_SOLUK
            if self.mod == "egit":
                ipucu = "Eğitim sürüyor: yılan deneyip tabloyu güncelliyor. Hızı kaydırıcıdan artırabilirsin."
            elif self.mod == "elle":
                ipucu = ("Başlamak için bir ok tuşuna bas." if self.bekliyor else
                         "Ok tuşları / WASD  ·  Boşluk: yapay zeka  ·  Esc: çık")
            else:
                ipucu = "Yapay zeka oynuyor. Ok tuşuna basıp sen oynayabilirsin  ·  + / -: hız  ·  Esc: çık"
        yazi.yaz(ekran, ipucu, (30, ayarlar.IPUCU_Y), boy=13, renk=renk)
        self.ipucu_goster(simdi, fare)
        pygame.display.flip()

    def ipucu_hedefleri(self):
        """Üstüne gelince açıklaması çıkacak yerler: (alan, metin)."""
        egit_metni = ("Eğitimi durdurur; yılan öğrendiğiyle oynamaya döner." if self.mod == "egit"
                      else "Yılan oynarken öğrenir: deneyip sonucuna göre tabloyu günceller. "
                           "Tekrar basınca durur.")
        return [
            (self.tablo_d.rect, "Yılanın beyni bir Q tablosu: her durum için 3 puan yazılı bir defter. "
                                "Gördüğü durumları ezberler."),
            (self.ag_d.rect, "Yılanın beyni küçük bir sinir ağı (11, 8, 8, 3 nöron). Ezberlemez, "
                             "durumlar arasındaki benzerliği öğrenir. Eğitmek için Eğit'e bas."),
            (self.egit_d.rect, egit_metni),
            (self.elle_d.rect, "Yılanı sen yönetirsin (ok tuşları ya da WASD). "
                               "Tekrar basınca yapay zeka devralır."),
            (self.kaydet_d.rect, "Seçili beyni dosyaya yazar (tablo: yilan_beyni.json, ağ: yilan_agi.json). "
                                 "Program kapanınca öğrenilenler kaybolmasın diye."),
            (self.yukle_d.rect, "Kayıtlı beyni dosyadan geri yükler. Eğitime kaldığın yerden "
                                "devam edebilirsin."),
            (self.hiz_k.alan, "Yılan saniyede kaç adım atsın. Eğitimi hızlandırmak için sağa çek. "
                              "(+ ve - tuşları da çalışır)"),
            (self.yem_k.alan, "Yem yiyince yılana verilen puan. Büyütürsen yılan yemi daha çok ister. "
                              "Yalnız eğitimde etkili."),
            (self.carpma_k.alan, "Duvara ya da kendine çarpınca verilen ceza. Büyütürsen yılan "
                                 "çarpmaktan daha çok kaçınır. Yalnız eğitimde etkili."),
            (self.eps_k.alan, "Yılanın her adımda bu ihtimalle rastgele bir hamle denemesi (keşfetmesi). "
                              "Eğitimde oyun arttıkça kendiliğinden azalır."),
            (pygame.Rect(ayarlar.GRAFIK_X, ayarlar.ALT_Y, ayarlar.GRAFIK_GENISLIK, ayarlar.ALT_YUKSEKLIK),
             "Biten oyunların skoru. Eğri yükseliyorsa yılan öğreniyor demektir."),
            (pygame.Rect(ayarlar.PANEL_X, ayarlar.PANEL_Y, ayarlar.PANEL_GENISLIK, ayarlar.PANEL_YUKSEKLIK),
             "Yılanın beyni. Solda gördüğü 11 bilgi (yananlar 1), sağda her hamlenin puanı. "
             "En yüksek puanlı hamle seçilir. Ağ görünümünde ortadaki nöronlar o an ne kadar etkin."),
            (pygame.Rect(440, 20, 440, 50),
             "Oyun: kaçıncı oyun. Skor: bu oyunda yenen yem. Rekor: en yüksek skor. "
             "Son 20 oyun ort.: yapay zekanın son 20 oyununun ortalaması."),
        ]

    def ipucu_goster(self, simdi, fare):
        basili = pygame.mouse.get_pressed()[0]
        metin = self.ipucu.guncelle(fare, simdi, self.ipucu_hedefleri(), basili)
        if metin:
            ipucu_ciz(self.ekran, self.yazi, metin, fare)

    # ---------- ana döngü ----------
    def calistir(self):
        calisiyor = True
        while calisiyor:
            simdi = pygame.time.get_ticks()
            calisiyor = self.olaylari_isle()
            self.ilerlet(simdi)
            self.ciz(simdi)
            self.saat.tick(ayarlar.KARE_HIZI)
        pygame.quit()


def main():
    Uygulama().calistir()


if __name__ == "__main__":
    main()
