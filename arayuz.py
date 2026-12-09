"""Tıklanabilir arayüz parçaları: kaydırıcı ve düğme. Oyunu bilmezler."""

import pygame

import ayarlar


class Kaydirici:
    """Fareyle sürüklenen ayar çubuğu: etiket, çubuk, sağda değer.

    log=True ise çubuk logaritmik gider (hız gibi çok geniş aralıklar için).
    tam=True ise değer tam sayıya yuvarlanır."""

    ETIKET_GENISLIGI = 116
    DEGER_GENISLIGI = 56

    def __init__(self, x, y, genislik, etiket, en_az, en_cok, deger,
                 bicim=str, log=False, tam=False):
        self.x, self.y, self.genislik = x, y, genislik
        self.etiket = etiket
        self.en_az, self.en_cok = en_az, en_cok
        self.bicim, self.log, self.tam = bicim, log, tam
        self.surukluyor = False
        self.deger = deger
        # Çubuğun başladığı ve bittiği x
        self.cubuk_sol = x + self.ETIKET_GENISLIGI
        self.cubuk_sag = x + genislik - self.DEGER_GENISLIGI
        self.tutma_alani = pygame.Rect(self.cubuk_sol - 8, y - 10,
                                       self.cubuk_sag - self.cubuk_sol + 16, 28)
        # Açıklama balonu için: etiket ve değer dahil tüm satır
        self.alan = pygame.Rect(x - 4, y - 8, genislik + 8, 26)

    # ---- değer <-> konum (0 ile 1 arası) ----
    def konumdan_deger(self, t):
        t = min(1.0, max(0.0, t))
        if self.log:
            d = self.en_az * (self.en_cok / self.en_az) ** t
        else:
            d = self.en_az + t * (self.en_cok - self.en_az)
        return round(d) if self.tam else d

    def degerden_konum(self, d):
        d = min(self.en_cok, max(self.en_az, d))
        if self.log:
            import math
            return math.log(d / self.en_az) / math.log(self.en_cok / self.en_az)
        return (d - self.en_az) / (self.en_cok - self.en_az)

    @property
    def deger(self):
        return self._deger

    @deger.setter
    def deger(self, d):
        d = min(self.en_cok, max(self.en_az, d))
        self._deger = round(d) if self.tam else d

    # ---- fare ----
    def _fareden(self, fare_x):
        t = (fare_x - self.cubuk_sol) / (self.cubuk_sag - self.cubuk_sol)
        self.deger = self.konumdan_deger(t)

    def olay(self, olay):
        """Fare olayını işler. Değer değiştiyse True döner."""
        if olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
            if self.tutma_alani.collidepoint(olay.pos):
                self.surukluyor = True
                self._fareden(olay.pos[0])
                return True
        elif olay.type == pygame.MOUSEMOTION and self.surukluyor:
            self._fareden(olay.pos[0])
            return True
        elif olay.type == pygame.MOUSEBUTTONUP and olay.button == 1:
            self.surukluyor = False
        return False

    def ciz(self, ekran, yazi):
        yazi.yaz(ekran, self.etiket, (self.x, self.y - 2), boy=13,
                 renk=ayarlar.YAZI_SOLUK)
        orta_y = self.y + 7
        cubuk = pygame.Rect(self.cubuk_sol, orta_y - 3, self.cubuk_sag - self.cubuk_sol, 6)
        pygame.draw.rect(ekran, ayarlar.SOLUK_NOKTA, cubuk, border_radius=3)
        t = self.degerden_konum(self.deger)
        topuz_x = int(self.cubuk_sol + t * (self.cubuk_sag - self.cubuk_sol))
        dolu = pygame.Rect(self.cubuk_sol, orta_y - 3, topuz_x - self.cubuk_sol, 6)
        pygame.draw.rect(ekran, ayarlar.LAVANTA, dolu, border_radius=3)
        pygame.draw.circle(ekran, ayarlar.LAVANTA, (topuz_x, orta_y), 8)
        pygame.draw.circle(ekran, ayarlar.KART_RENGI, (topuz_x, orta_y), 3)
        yazi.yaz_sag(ekran, self.bicim(self.deger), self.x + self.genislik, self.y - 2,
                     boy=13, kalin=True)


class Dugme:
    """Tıklanan düğme. birincil=True ise nane renkle dolu (Eğit / Durdur gibi)."""

    def __init__(self, rect, metin, birincil=False, boy=15, ust=11):
        self.rect = pygame.Rect(rect)
        self.metin = metin
        self.birincil = birincil
        self.boy, self.ust = boy, ust      # yazı boyu ve düğmenin üstünden uzaklığı
        self.basili = False

    def olay(self, olay):
        """Düğmeye tıklandıysa (basıp aynı düğmenin üstünde bırakınca) True döner."""
        if olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
            self.basili = self.rect.collidepoint(olay.pos)
        elif olay.type == pygame.MOUSEBUTTONUP and olay.button == 1:
            tiklandi = self.basili and self.rect.collidepoint(olay.pos)
            self.basili = False
            return tiklandi
        return False

    def ciz(self, ekran, yazi, fare_konumu=(-1, -1)):
        ustunde = self.rect.collidepoint(fare_konumu)
        if self.birincil:
            renk = ayarlar.NANE if not ustunde else (0x9C, 0xD0, 0xBD)
            pygame.draw.rect(ekran, renk, self.rect, border_radius=10)
            yazi_rengi = ayarlar.GOZ_BEBEK
        else:
            renk = ayarlar.KART_RENGI if not ustunde else (0x2C, 0x30, 0x3D)
            pygame.draw.rect(ekran, renk, self.rect, border_radius=10)
            pygame.draw.rect(ekran, ayarlar.CIZGI_RENGI, self.rect, width=1, border_radius=10)
            yazi_rengi = ayarlar.YAZI_RENGI
        yazi.yaz_orta(ekran, self.metin, self.rect.centerx, self.rect.y + self.ust,
                      boy=self.boy, kalin=True, renk=yazi_rengi)


# ---------- Üstüne gelince çıkan açıklama balonu ----------
def satirlara_bol(font, metin, en_fazla):
    """Metni kelime kelime ekleyerek en_fazla piksel genişliği aşmayan satırlara böler."""
    satirlar, simdiki = [], ""
    for kelime in metin.split():
        deneme = (simdiki + " " + kelime).strip()
        if simdiki and font.size(deneme)[0] > en_fazla:
            satirlar.append(simdiki)
            simdiki = kelime
        else:
            simdiki = deneme
    if simdiki:
        satirlar.append(simdiki)
    return satirlar


class IpucuYoneticisi:
    """Fare bir şeyin üstünde kıpırdamadan BEKLEME_MS durursa o şeyin açıklamasını verir."""

    BEKLEME_MS = 700
    OYNAMA_PX = 4            # bu kadar kıpırdama "duruyor" sayılır

    def __init__(self):
        self.hedef = None
        self.baslangic = 0
        self.son_konum = (-100, -100)

    def guncelle(self, fare, simdi, hedefler, basili=False):
        """hedefler: [(pygame.Rect, metin), ...]. Balon gösterilecekse metni, yoksa None döner."""
        bulunan = None
        for rect, metin in hedefler:
            if rect.collidepoint(fare):
                bulunan = metin
                break
        oynadi = (abs(fare[0] - self.son_konum[0]) > self.OYNAMA_PX or
                  abs(fare[1] - self.son_konum[1]) > self.OYNAMA_PX)
        if bulunan != self.hedef or oynadi or basili:
            self.hedef = bulunan
            self.baslangic = simdi
            self.son_konum = fare
        if bulunan and not basili and simdi - self.baslangic >= self.BEKLEME_MS:
            return bulunan
        return None


def ipucu_ciz(ekran, yazi, metin, fare):
    """Fare imlecinin yanına açıklama balonu çizer (pencerenin dışına taşmaz)."""
    font = yazi.font(13)
    satirlar = satirlara_bol(font, metin, 260)
    genislik = max(font.size(s)[0] for s in satirlar) + 24
    yukseklik = len(satirlar) * 19 + 18
    x = min(fare[0] + 14, ayarlar.PENCERE_GENISLIK - genislik - 8)
    y = fare[1] + 24
    if y + yukseklik > ayarlar.PENCERE_YUKSEKLIK - 8:       # altta yer yoksa imlecin üstüne
        y = fare[1] - yukseklik - 10
    kutu = pygame.Rect(x, y, genislik, yukseklik)
    pygame.draw.rect(ekran, (0x2F, 0x33, 0x42), kutu, border_radius=10)
    pygame.draw.rect(ekran, ayarlar.LAVANTA, kutu, width=1, border_radius=10)
    for i, satir in enumerate(satirlar):
        yazi.yaz(ekran, satir, (kutu.x + 12, kutu.y + 9 + i * 19), boy=13)
