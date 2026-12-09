"""Q tablosu: yılanın "bu durumda şunu yaparsam kaç puan alırım?" defteri.

Ekranı ve oyunu bilmez. Veri alır, veri döndürür."""

import random

from oyun import SOL, DUZ, SAG

EYLEMLER = [SOL, DUZ, SAG]      # 0, 1, 2: puan listesinde sıraları da bunlar


class QTablo:
    def __init__(self, tohum=None, ogrenme_hizi=0.1, indirim=0.9):
        # Sözlük: durum -> [Sol puanı, Düz puanı, Sağ puanı]
        self.puan = {}
        self.rastgele = random.Random(tohum)
        self.ogrenme_hizi = ogrenme_hizi   # alfa: her seferinde hedefe ne kadar yaklaşılır
        self.indirim = indirim             # gama: gelecekteki puan ne kadar değerli

    def satir(self, durum):
        """Bir durumun satırını verir. Durum ilk kez görülüyorsa sıfırlarla açar.

        durum: oyun.gorus() listesi (11 tane 0/1). Listeler sözlük anahtarı
        olamaz, o yüzden önce tuple'a (değişmez listeye) çeviriyoruz."""
        anahtar = tuple(durum)
        if anahtar not in self.puan:
            self.puan[anahtar] = [0.0, 0.0, 0.0]
        return self.puan[anahtar]

    def en_iyi_eylem(self, durum):
        """Bu durumda puanı en yüksek eylemi verir. Eşitlik varsa eşit olanlardan
        rastgele seçer (tablo boşken hepsi 0'dır, hep 'Sol' demek haksızlık olur)."""
        satir = self.satir(durum)
        en_yuksek = max(satir)
        adaylar = [e for e in EYLEMLER if satir[e] == en_yuksek]
        return self.rastgele.choice(adaylar)

    def ogren(self, durum, eylem, odul, sonraki_durum, bitti):
        """Tek bir deneyimden öğrenir: 'bu durumda bu eylemi yaptım, bu ödülü aldım,
        şu duruma geçtim'. Tablodaki ilgili hücreyi hedefe doğru biraz çeker.

        hedef = odul + indirim * (sonraki durumdaki en iyi puan)
        yeni  = eski + ogrenme_hizi * (hedef - eski)

        Oyun bittiyse gelecek yoktur: hedef = odul."""
        satir = self.satir(durum)
        if bitti:
            hedef = odul
        else:
            hedef = odul + self.indirim * max(self.satir(sonraki_durum))
        satir[eylem] += self.ogrenme_hizi * (hedef - satir[eylem])

    def durum_sayisi(self):
        """Şimdiye kadar kaç farklı durum görüldü?"""
        return len(self.puan)

    # ---- ekran ve karşılaştırma için ortak arayüz (sinir ağıyla aynı isimler) ----
    def puanlar(self, durum):
        """Durumun puanları; durum görülmemişse tabloya satır AÇMADAN sıfırlar döner."""
        return list(self.puan.get(tuple(durum), [0.0, 0.0, 0.0]))

    def bos_mu(self):
        return not self.puan

    def ozet(self):
        return "Q tablosu: %d durum" % self.durum_sayisi()
