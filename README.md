# Öğrenen Yılan

Yılan oyununu **kendi kendine oynamayı öğrenen** küçük bir yapay zekâ projesi. Yılana kural öğretilmez; yalnızca "yem yedin: +10", "çarptın: −10" denir. Gerisini deneyerek kendisi çıkarır. İki farklı beyinle:

- **Q tablosu:** her durum için "Sol / Düz / Sağ hamlesi kaç puan getirir?" yazan bir defter.
- **Sinir ağı:** aynı işi 11 → 8 → 8 → 3 nöronluk küçük bir ağla yapar. NumPy ile **elle yazıldı** (geri yayılım dahil), hazır yapay zekâ kütüphanesi kullanılmadı.

Yılanın "beynini" canlı izleyebilirsin: hangi bilgiyi gördüğü, ağın ortasındaki nöronların o an ne kadar yandığı ve hangi hamleyi seçtiği ekranda görünür.

![Sinir ağı görünümü](ekran/sinir-agi.png)

## Çalıştırma

Python 3 gerekir (Windows'ta `py` komutu ile denendi, Python 3.14).

```
py -m pip install -r requirements.txt
py oyna.py
```

Kayıtlı beyinler (`yilan_beyni.json`, `yilan_agi.json`) projeyle birlikte geldiği için program açılır açılmaz **eğitimli** yılan oynar.

### Ekranda neler var

| Yer | Ne işe yarar |
|---|---|
| **Canlı beyin** (sağ üst) | Yılanın gördüğü 11 bilgi, ağın ortası ve karar puanları. **Tablo / Ağ** düğmesiyle beyin değişir. |
| **Skor grafiği** | Biten oyunların skoru; eğri yükseliyorsa yılan öğreniyor |
| **Ayarlar** | Hız, yem ödülü, çarpma cezası, rastgele deneme oranı |
| **Eğit / Durdur** | Yılan oynarken öğrenir (hızı artırıp eğitimi izleyebilirsin) |
| **Sen de oyna** | Yılanı sen yönetirsin (ok tuşları ya da WASD) |
| **Kaydet / Yükle** | Seçili beyni dosyaya yazar / dosyadan okur |

Kısayollar: `+` / `-` hızı değiştirir, ok tuşuna basmak yapay zekâdan oyunu devralır, `Boşluk` geri verir, `Esc` çıkış. Bir düğmenin ya da kaydırıcının üstünde kısa süre kıpırdamadan durursan ne işe yaradığını anlatan bir balon çıkar.

## Yılan neyi görüyor?

Yılan tahtayı görmez, yalnızca **11 sayı** (0 ya da 1) görür:

- Önünde / sağında / solunda tehlike (duvar ya da kendi gövdesi) var mı? (3)
- Hangi yöne gidiyor? (4)
- Yem hangi yönde: yukarı, aşağı, sol, sağ? (4)

Hamlesi de yılanın **kendi açısından** üç seçenekten biridir: sola dön, düz git, sağa dön.

## Nasıl öğreniyor?

1. **Q tablosu.** Yılan bir durumda bir hamle yapar, sonucu görür ve tablodaki o hücreyi düzeltir:
   `yeni = eski + 0,1 × (hedef − eski)`, `hedef = ödül + 0,9 × (sonraki durumdaki en iyi puan)`.
   Ödül önce yemden gelir, sonra geriye doğru yayılır: yeme giden yoldaki her adım biraz artı puan alır.
2. **Keşfetme (ε-açgözlü).** Başta yılan çoğunlukla rastgele hamle dener, öğrendikçe bu oran düşer. Yoksa hiç denemediği hamlelerin iyi olup olmadığını asla öğrenemez.
3. **Sinir ağı.** Tablo yerine ağırlıklar öğrenilir. Ağ yanılınca hata **geri yayılımla** çıkıştan girişe taşınıp ağırlıklar düzeltilir. İki yardımcı fikir kullanıldı: **deneyim tamponu** (geçmiş hamlelerden rastgele örnek alıp öğrenmek) ve **hedef ağ** (öğrenmeyi kararlı tutan yavaş değişen kopya).

## Sonuçlar

Rastgele deneme olmadan, aynı 200 oyunda (aynı yem yerleriyle):

| Beyin | Ortalama skor | Eğitim |
|---|---|---|
| Q tablosu | 26,9 | ~3000 oyun |
| Sinir ağı | 25,2 | ~1000 oyun |

İkisi de ~25–30 civarında tıkanıyor. Sebep beyin türü değil, **yılanın görüşü**: yalnız bitişik karelere bakıyor, kendi gövdesinin uzağını ve kapalı bir cebe girdiğini göremiyor. Sinir ağı daha az deneyimle aynı seviyeye geliyor ama bu sınırı tek başına aşamıyor.

## Dosyalar

| Dosya | İş |
|---|---|
| `oyun.py` | Oyunun kuralları (ekransız); yılanın gördüğü 11 bilgi |
| `qtablo.py` | Q tablosu ve öğrenme formülü |
| `ag.py` | NumPy ile elle yazılmış sinir ağı (ileri geçiş + geri yayılım) |
| `dqn.py` | Sinir ağıyla öğrenen ajan (deneyim tamponu, hedef ağ) |
| `egitim.py` | Ödül kuralları, rastgele deneme, bir oyunluk eğitim, değerlendirme |
| `kayit.py` | Beyinleri JSON dosyasına yazma / okuma |
| `oyna.py` | Ana dosya: pencere, modlar, her parçayı birbirine bağlar |
| `gorunum.py`, `morpik.py`, `panel.py`, `beyin_paneli.py`, `grafik.py`, `arayuz.py` | Çizim: gölet, yılan, paneller, canlı beyin, kaydırıcılar, balonlar |
| `istatistik.py`, `girdi.py`, `ayarlar.py` | Skor sayımı, klavye, tüm ayarlar |
| `egit_calistir.py`, `egit_ag.py` | Beyni baştan eğitip kaydeden betikler |
| `test_*.py` | Testler |

Hesaplama dosyaları ekranı bilmez (veri alır, veri döndürür); çizim dosyaları hesap yapmaz. Bu yüzden oyunun kuralları ve öğrenme kodu ekransız test edilebiliyor.

## Beyni baştan eğitmek

```
py egit_calistir.py     # Q tablosu, ~3000 oyun, yilan_beyni.json'u yazar
py egit_ag.py           # sinir ağı, ~1000 oyun (~30 sn), yilan_agi.json'u yazar ve iki beyni karşılaştırır
```

## Testler

```
py -m unittest
```

Geri yayılım, sayısal türevle (ağırlığı azıcık oynatıp hataya bakarak) da sınanır.

## Sınırlar ve fikirler

- Yılan 11 bilgiyle çalıştığı için tahtayı doldurması mümkün değil (en iyi oyunlar 60'lara çıkıyor, ortalama ~25).
- **İleride:** yılanın çevresini daha geniş görmesi (5×5 alan, gövde kareleri), "serbest alan" bilgisi, yeme yaklaşmaya küçük ödül ve daha büyük ağ. Bunlar mevcut kodu bozmadan yeni bir görüş fonksiyonu eklenerek yapılabilir.
- Aynı ağı PyTorch ile kurup elle yazılanla karşılaştırmak.

## Yazı tipi

Lexend (SIL Open Font License), `yazi/OFL.txt`.
