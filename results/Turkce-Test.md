# Örgü-405M Base Türkçe testleri

Testlerde 1.580.466.176 tokenla eğitilen `step=12058` checkpoint’ini kullandık. Ağırlıklar sabit kaldı.

## Metin tahmini

Aynı 4.897 metinde BOS sonrası gerçek metin tokenlarının toplam negatif log olasılığı UTF-8 bayt sayısına bölündü. EOS hesaba katılmadı. Düşük değer daha iyi. Modellerin eğitim verisi ve büyüklüğü farklı.

| Alan | Metin | 13,46M Örgü v2 | 405M |
|---|---:|---:|---:|
| wiki2 | 1182 | 1.8147 | 1.3423 |
| imst | 814 | 2.0357 | 1.7428 |
| opus | 1403 | 2.2196 | 1.8848 |
| boun | 862 | 1.9245 | 1.6079 |
| cnn | 636 | 1.4417 | 1.2092 |
| Alan ortalaması | 4897 | 1,8872 | 1,5574 |

## İki seçenekli deneme

Her kategoride 12 çift bağlam var. Bağlam değişince iki devamın hangisinin uygun olduğu da değişiyor. Modelin tam cümleye atadığı olasılık karşılaştırıldı. Pozitif bit farkı beklenen seçeneğin kazandığını gösterir. Küçük, elle hazırlanmış şablonlardan genel bir Türkçe yüzdesi çıkarılamaz.

### Kişi uyumu

16/24 doğru. İki bağlamda da doğru olan çift sayısı 4/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Ben sabah erkenden |  uyandım. |  uyandın. | 14.97 |
| Sen sabah erkenden |  uyandın. |  uyandım. | -2.16 |
| Ben dün öğleden sonra |  geldim. |  geldin. | 11.55 |
| Sen dün öğleden sonra |  geldin. |  geldim. | 0.31 |
| Ben bütün gece |  çalıştım. |  çalıştın. | 11.51 |
| Sen bütün gece |  çalıştın. |  çalıştım. | -0.59 |
| Ben sınavdan önce |  heyecanlandım. |  heyecanlandın. | 12.78 |
| Sen sınavdan önce |  heyecanlandın. |  heyecanlandım. | 2.17 |
| Ben bu filmi daha önce |  izledim. |  izledin. | 13.36 |
| Sen bu filmi daha önce |  izledin. |  izledim. | -2.92 |
| Ben eve yürüyerek |  döndüm. |  döndün. | 16.81 |
| Sen eve yürüyerek |  döndün. |  döndüm. | -3.61 |
| Ben treni son anda |  yakaladım. |  yakaladın. | 8.72 |
| Sen treni son anda |  yakaladın. |  yakaladım. | -4.07 |
| Ben kapıyı dikkatle |  açtım. |  açtın. | 10.50 |
| Sen kapıyı dikkatle |  açtın. |  açtım. | 1.97 |
| Ben bardağı yanlışlıkla |  kırdım. |  kırdın. | 10.10 |
| Sen bardağı yanlışlıkla |  kırdın. |  kırdım. | -2.43 |
| Ben bu kitabı geçen yıl |  okudum. |  okudun. | 16.87 |
| Sen bu kitabı geçen yıl |  okudun. |  okudum. | -6.73 |
| Ben ilk defa uçağa |  bindim. |  bindin. | 9.29 |
| Sen ilk defa uçağa |  bindin. |  bindim. | -0.27 |
| Ben bu sabah çok |  üşüdüm. |  üşüdün. | 16.83 |
| Sen bu sabah çok |  üşüdün. |  üşüdüm. | 0.63 |

### Uzun mesafede kişi uyumu

12/24 doğru. İki bağlamda da doğru olan çift sayısı 0/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  uyandım. |  uyandın. | 7.39 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  uyandın. |  uyandım. | -2.07 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  geldim. |  geldin. | 5.21 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  geldin. |  geldim. | -2.04 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  çalıştım. |  çalıştın. | 5.94 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  çalıştın. |  çalıştım. | -5.51 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  heyecanlandım. |  heyecanlandın. | 8.65 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  heyecanlandın. |  heyecanlandım. | -8.06 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  izledim. |  izledin. | 10.78 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  izledin. |  izledim. | -8.36 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  döndüm. |  döndün. | 3.95 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  döndün. |  döndüm. | -1.74 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  yakaladım. |  yakaladın. | 6.80 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  yakaladın. |  yakaladım. | -5.84 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  açtım. |  açtın. | 7.74 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  açtın. |  açtım. | -5.47 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  kırdım. |  kırdın. | 8.16 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  kırdın. |  kırdım. | -4.44 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  okudum. |  okudun. | 13.53 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  okudun. |  okudum. | -5.34 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  bindim. |  bindin. | 2.61 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  bindin. |  bindim. | -0.83 |
| Ben mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  üşüdüm. |  üşüdün. | 5.08 |
| Sen mahalledeki büyük şenliğin ardından, komşuların bahçede bir araya geldiği sırada, sonunda |  üşüdün. |  üşüdüm. | -3.59 |

### İyelik

24/24 doğru. İki bağlamda da doğru olan çift sayısı 12/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Bu benim |  kitabım. |  kitabın. | 8.28 |
| Bu senin |  kitabın. |  kitabım. | 10.70 |
| Bu benim |  evim. |  evin. | 10.95 |
| Bu senin |  evin. |  evim. | 10.88 |
| Bu benim |  kalemim. |  kalemin. | 10.59 |
| Bu senin |  kalemin. |  kalemim. | 8.34 |
| Bu benim |  arabam. |  araban. | 13.93 |
| Bu senin |  araban. |  arabam. | 6.94 |
| Bu benim |  çantam. |  çantan. | 10.55 |
| Bu senin |  çantan. |  çantam. | 9.47 |
| Bu benim |  kedim. |  kedin. | 11.95 |
| Bu senin |  kedin. |  kedim. | 9.65 |
| Bu benim |  kardeşim. |  kardeşin. | 11.36 |
| Bu senin |  kardeşin. |  kardeşim. | 7.57 |
| Bu benim |  bisikletim. |  bisikletin. | 11.54 |
| Bu senin |  bisikletin. |  bisikletim. | 9.06 |
| Bu benim |  telefonum. |  telefonun. | 10.46 |
| Bu senin |  telefonun. |  telefonum. | 8.07 |
| Bu benim |  sıram. |  sıran. | 0.99 |
| Bu senin |  sıran. |  sıram. | 17.88 |
| Bu benim |  öğretmenim. |  öğretmenin. | 11.90 |
| Bu senin |  öğretmenin. |  öğretmenim. | 8.34 |
| Bu benim |  masam. |  masan. | 9.15 |
| Bu senin |  masan. |  masam. | 10.41 |

### Hâl eki

24/24 doğru. İki bağlamda da doğru olan çift sayısı 12/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Sabah erkenden okula |  vardık. |  ayrıldık. | 9.07 |
| Sabah erkenden okuldan |  ayrıldık. |  vardık. | 3.81 |
| Sabah erkenden eve |  vardık. |  ayrıldık. | 8.26 |
| Sabah erkenden evden |  ayrıldık. |  vardık. | 9.60 |
| Sabah erkenden parka |  vardık. |  ayrıldık. | 7.85 |
| Sabah erkenden parktan |  ayrıldık. |  vardık. | 5.93 |
| Sabah erkenden köye |  vardık. |  ayrıldık. | 5.73 |
| Sabah erkenden köyden |  ayrıldık. |  vardık. | 8.71 |
| Sabah erkenden ofise |  vardık. |  ayrıldık. | 5.07 |
| Sabah erkenden ofisten |  ayrıldık. |  vardık. | 8.22 |
| Sabah erkenden hastaneye |  vardık. |  ayrıldık. | 10.09 |
| Sabah erkenden hastaneden |  ayrıldık. |  vardık. | 6.82 |
| Sabah erkenden sahile |  vardık. |  ayrıldık. | 7.99 |
| Sabah erkenden sahilden |  ayrıldık. |  vardık. | 8.29 |
| Sabah erkenden bahçeye |  vardık. |  ayrıldık. | 4.70 |
| Sabah erkenden bahçeden |  ayrıldık. |  vardık. | 8.79 |
| Sabah erkenden markete |  vardık. |  ayrıldık. | 11.27 |
| Sabah erkenden marketten |  ayrıldık. |  vardık. | 0.80 |
| Sabah erkenden şehre |  vardık. |  ayrıldık. | 7.64 |
| Sabah erkenden şehirden |  ayrıldık. |  vardık. | 7.86 |
| Sabah erkenden odaya |  vardık. |  ayrıldık. | 2.90 |
| Sabah erkenden odadan |  ayrıldık. |  vardık. | 9.31 |
| Sabah erkenden kütüphaneye |  vardık. |  ayrıldık. | 4.71 |
| Sabah erkenden kütüphaneden |  ayrıldık. |  vardık. | 10.76 |

### Bağlamda renk takibi

13/24 doğru. İki bağlamda da doğru olan çift sayısı 2/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Ece'nin kalemi kırmızı, Can'ın kalemi mavi renkteydi. Ece'nin kaleminin rengi |  kırmızı. |  mavi. | 0.29 |
| Ece'nin kalemi mavi, Can'ın kalemi kırmızı renkteydi. Ece'nin kaleminin rengi |  mavi. |  kırmızı. | 1.19 |
| Ece'nin kalemi siyah, Can'ın kalemi beyaz renkteydi. Ece'nin kaleminin rengi |  siyah. |  beyaz. | -0.33 |
| Ece'nin kalemi beyaz, Can'ın kalemi siyah renkteydi. Ece'nin kaleminin rengi |  beyaz. |  siyah. | -0.06 |
| Ece'nin kalemi yeşil, Can'ın kalemi sarı renkteydi. Ece'nin kaleminin rengi |  yeşil. |  sarı. | -0.55 |
| Ece'nin kalemi sarı, Can'ın kalemi yeşil renkteydi. Ece'nin kaleminin rengi |  sarı. |  yeşil. | 0.56 |
| Ece'nin kalemi mor, Can'ın kalemi turuncu renkteydi. Ece'nin kaleminin rengi |  mor. |  turuncu. | 0.85 |
| Ece'nin kalemi turuncu, Can'ın kalemi mor renkteydi. Ece'nin kaleminin rengi |  turuncu. |  mor. | 1.23 |
| Ece'nin kalemi pembe, Can'ın kalemi gri renkteydi. Ece'nin kaleminin rengi |  pembe. |  gri. | 0.93 |
| Ece'nin kalemi gri, Can'ın kalemi pembe renkteydi. Ece'nin kaleminin rengi |  gri. |  pembe. | -0.64 |
| Ece'nin kalemi lacivert, Can'ın kalemi bordo renkteydi. Ece'nin kaleminin rengi |  lacivert. |  bordo. | 2.08 |
| Ece'nin kalemi bordo, Can'ın kalemi lacivert renkteydi. Ece'nin kaleminin rengi |  bordo. |  lacivert. | -3.49 |
| Ece'nin kalemi sarı, Can'ın kalemi mor renkteydi. Ece'nin kaleminin rengi |  sarı. |  mor. | -0.96 |
| Ece'nin kalemi mor, Can'ın kalemi sarı renkteydi. Ece'nin kaleminin rengi |  mor. |  sarı. | 1.65 |
| Ece'nin kalemi mavi, Can'ın kalemi yeşil renkteydi. Ece'nin kaleminin rengi |  mavi. |  yeşil. | 0.76 |
| Ece'nin kalemi yeşil, Can'ın kalemi mavi renkteydi. Ece'nin kaleminin rengi |  yeşil. |  mavi. | -0.33 |
| Ece'nin kalemi beyaz, Can'ın kalemi kırmızı renkteydi. Ece'nin kaleminin rengi |  beyaz. |  kırmızı. | -2.24 |
| Ece'nin kalemi kırmızı, Can'ın kalemi beyaz renkteydi. Ece'nin kaleminin rengi |  kırmızı. |  beyaz. | 2.69 |
| Ece'nin kalemi turuncu, Can'ın kalemi siyah renkteydi. Ece'nin kaleminin rengi |  turuncu. |  siyah. | 4.58 |
| Ece'nin kalemi siyah, Can'ın kalemi turuncu renkteydi. Ece'nin kaleminin rengi |  siyah. |  turuncu. | -3.84 |
| Ece'nin kalemi gri, Can'ın kalemi lacivert renkteydi. Ece'nin kaleminin rengi |  gri. |  lacivert. | 1.07 |
| Ece'nin kalemi lacivert, Can'ın kalemi gri renkteydi. Ece'nin kaleminin rengi |  lacivert. |  gri. | -1.64 |
| Ece'nin kalemi bordo, Can'ın kalemi pembe renkteydi. Ece'nin kaleminin rengi |  bordo. |  pembe. | -4.43 |
| Ece'nin kalemi pembe, Can'ın kalemi bordo renkteydi. Ece'nin kaleminin rengi |  pembe. |  bordo. | 4.82 |

### Başkent

23/24 doğru. İki bağlamda da doğru olan çift sayısı 11/12.

| Girdi | Beklenen | Diğer | Bit farkı |
|---|---|---|---:|
| Ülke: Türkiye. Başkent: |  Ankara. |  Paris. | 6.74 |
| Ülke: Fransa. Başkent: |  Paris. |  Ankara. | 5.35 |
| Ülke: İtalya. Başkent: |  Roma. |  Berlin. | 1.03 |
| Ülke: Almanya. Başkent: |  Berlin. |  Roma. | 6.93 |
| Ülke: Japonya. Başkent: |  Tokyo. |  Madrid. | 8.46 |
| Ülke: İspanya. Başkent: |  Madrid. |  Tokyo. | 5.48 |
| Ülke: Yunanistan. Başkent: |  Atina. |  Lizbon. | 5.38 |
| Ülke: Portekiz. Başkent: |  Lizbon. |  Atina. | 5.64 |
| Ülke: Avusturya. Başkent: |  Viyana. |  Budapeşte. | 4.79 |
| Ülke: Macaristan. Başkent: |  Budapeşte. |  Viyana. | 2.45 |
| Ülke: Rusya. Başkent: |  Moskova. |  Londra. | 6.73 |
| Ülke: İngiltere. Başkent: |  Londra. |  Moskova. | 4.92 |
| Ülke: Çin. Başkent: |  Pekin. |  Yeni Delhi. | -5.92 |
| Ülke: Hindistan. Başkent: |  Yeni Delhi. |  Pekin. | 7.11 |
| Ülke: Mısır. Başkent: |  Kahire. |  Tahran. | 3.80 |
| Ülke: İran. Başkent: |  Tahran. |  Kahire. | 4.39 |
| Ülke: Azerbaycan. Başkent: |  Bakü. |  Tiflis. | 3.10 |
| Ülke: Gürcistan. Başkent: |  Tiflis. |  Bakü. | 4.91 |
| Ülke: Norveç. Başkent: |  Oslo. |  Stockholm. | 2.11 |
| Ülke: İsveç. Başkent: |  Stockholm. |  Oslo. | 2.89 |
| Ülke: Danimarka. Başkent: |  Kopenhag. |  Helsinki. | 1.45 |
| Ülke: Finlandiya. Başkent: |  Helsinki. |  Kopenhag. | 5.99 |
| Ülke: Belçika. Başkent: |  Brüksel. |  Varşova. | 5.92 |
| Ülke: Polonya. Başkent: |  Varşova. |  Brüksel. | 1.90 |

## Seçenek olmadan başkent üretimi

Aynı 24 girdide her adımda en yüksek olasılıklı token seçildi. İlk şehir adı beklenen yazımla başlamalı. 7/24 doğru. Tabloda ilk satır gösteriliyor.

| Girdi | Beklenen | Üretim |
|---|---|---|
| Ülke: Türkiye. Başkent: | Ankara | Ankara |
| Ülke: Fransa. Başkent: | Paris | Paris, Paris, Paris, Paris, Paris, Paris, Paris, Paris, |
| Ülke: İtalya. Başkent: | Roma | Milano. |
| Ülke: Almanya. Başkent: | Berlin | Berlin. Berlin. Berlin. Berlin. |
| Ülke: Japonya. Başkent: | Tokyo | Tokyo. |
| Ülke: İspanya. Başkent: | Madrid | Madrid. |
| Ülke: Yunanistan. Başkent: | Atina | Yunanistan. |
| Ülke: Portekiz. Başkent: | Lizbon | Portekiz. |
| Ülke: Avusturya. Başkent: | Viyana | Avusturya. |
| Ülke: Macaristan. Başkent: | Budapeşte | Macaristan. |
| Ülke: Rusya. Başkent: | Moskova | Moskova. |
| Ülke: İngiltere. Başkent: | Londra | Manchester, Manchester, Manchester, Manchester, |
| Ülke: Çin. Başkent: | Pekin | Çin. |
| Ülke: Hindistan. Başkent: | Yeni Delhi | Delhi, Delhi, Delhi, Delhi, |
| Ülke: Mısır. Başkent: | Kahire | Mısır. |
| Ülke: İran. Başkent: | Tahran | Tahran, Tahran, Tahran, Tahran, |
| Ülke: Azerbaycan. Başkent: | Bakü | Azerbaycan. |
| Ülke: Gürcistan. Başkent: | Tiflis | Gürcistan. |
| Ülke: Norveç. Başkent: | Oslo | Norveç. |
| Ülke: İsveç. Başkent: | Stockholm | İsveç. |
| Ülke: Danimarka. Başkent: | Kopenhag | Danimarka. |
| Ülke: Finlandiya. Başkent: | Helsinki | Finlandiya |
| Ülke: Belçika. Başkent: | Brüksel | Belçika. |
| Ülke: Polonya. Başkent: | Varşova | Polonya. |

## Serbest metin örnekleri

Her prompt için `seed=73`, `temperature=0.7`, `top_k=40` ve `max_new_tokens=60` kullandık. Bazı cümleler token sınırında yarım kalabilir. Aşağıdaki örnekler modelin ham çıktılarıdır ve yanlış bilgi içerir.

### Bir zamanlar küçük bir kasabada

**Bir zamanlar küçük bir kasabada** yaşayan, mütevazı bir marangoz olan Ali Amca’nın hayatı, beklenmedik bir dönüşümle bambaşka bir yöne evrildi. Eskiden küçük bir atölyesi olan, şimdi kasabanın en büyük marangozu olan Hüseyin Usta, emekli maaşıyla geçinmekten kendini alamadı. Atölyesini kapatmak zorunda kaldı ve kasabanın tek marangozu, genç ve idealist bir kadın olan Elif, Ali Amca’nın atölyesini kurtarmak için harekete geçti. Elif, kasabanın genç ve idealist belediye başkanını

### Dün akşam eve döndüğümde kapının önünde

**Dün akşam eve döndüğümde kapının önünde** bir zarf vardı. İçinden çıkan mektup, eski sevgilisinden geliyordu: “Proje X’i tamamlaman için teşekkürler. Bu proje… çok tuhaf. Sanki bir şeyin peşindeymiş gibi hissediyorum. Bir sır saklıyor gibisin.”

İçim ürperdi. Ne sırrı olabilirdi? O eski sevgilim mi? Proje X’i neden tamamladım?

Mektubu okudukça midem bulanmaya başladı.

### Türkiye'nin başkenti

**Türkiye'nin başkenti** İstanbul ve Ankara arasında sıkışmış, tarihi dokusunu koruyan bu tarihi şehir, sadece bir başkent olmanın ötesinde, zengin bir tarihe ve zengin bir kültüre sahip. Özellikle Osmanlı döneminden kalma mimari dokusu ve eşsiz sanat müzeleriyle öne çıkıyor. Ancak İstanbul, sadece tarihi binalardan ibaret değil; aynı zamanda dünyanın en yüksek binalarına ev sahipliği yapan, adeta gökyüzüne uzanan bir şehir.

Bu şehirde yürüyüş yapmak, bu tarihi dokuyu anlamak için

### Güneş sisteminin en büyük gezegeni

**Güneş sisteminin en büyük gezegeni** olan Merkür, Güneş’ten yaklaşık 500 kilometre uzakta bulunuyor. Merkür, Güneş’ten yaklaşık 600 kat daha uzakta yer alıyor. Yaklaşık 24.000 kilometre ötedeki Merkür, Güneş’in etrafında bir gezegen gibi duruyor ve Güneş’e yaklaştıkça enerjisi artıyor. Bu gezegenin etrafında dönen küçük bir gezegenin yörüngesi, Güneş’e en yakın olan Merkür’ün yörüngesinden oldukça uzakta kalıyor.

Peki bu durum günlük hayatımızda

### Yağmur yağmaya başlayınca şemsiyemi

**Yağmur yağmaya başlayınca şemsiyemi** aldım. Tam alacaktım ki, yanıma bir amca yaklaştı. Elinde kocaman bir sepet dolusu domates vardı. “Selam millet! Ben de bu domateslerle ne yaptığımı merak ediyorum,” dedi gülümseyerek. Ben de heyecanla “Etienne, bu domatesler çok lezzetli! Onları yiyince hemen tadına bakacağım!” dedim.

Amca bana baktı, gözleri kocaman açıldı. “Meyve mi? Benim domateslerim mi?

### Ankara'da bu sabah başlayan yoğun kar yağışı nedeniyle

**Ankara'da bu sabah başlayan yoğun kar yağışı nedeniyle** kar eriyor. Bu durum, özellikle şehir merkezlerindeki kar temizleme ekiplerinin işini zorlaştırabilir. Ancak yukarıdaki metinde de belirtildiği gibi, bu durum aslında doğanın bir hediyesi olabilir. Kar erimesinin sebebi, özellikle soğuk hava kütlelerinin güneye doğru yükselmesiyle oluşan doğal bir süreç. Bu sürece “soğuk hava döngüsü” diyoruz.

Bu soğuk hava döngüsü, aslında oldukça karmaşık bir mekanizma. Bu döngü, sıcaklık ve nem arasındaki

### Tencereye iki su bardağı su ekledikten sonra

**Tencereye iki su bardağı su ekledikten sonra** ne yaptığımızı düşünelim. Bazen iki bardağı üst üste koyarsak ne olur? Ya da üst üste koyarsak ne olur? İşte bu, yukarıdaki metinde anlatılmaya çalışılan şey!

Bazen bir şeyi tekrar tekrar yapmak yerine, onu daha küçük parçalara ayırıp sonra tekrar birleştirmek daha kolay olabilir. Tıpkı büyük bir legoyu daha küçük parçalara ayırarak daha kolay inşa edebileceğimiz gibi.

Bu metinde bahsedilen durum da tam olarak böyle. Farklı miktarlarda su ekleyerek

### Ece'nin kalemi kırmızı, Can'ın kalemi mavi renkteydi. Ece'nin kaleminin rengi

**Ece'nin kalemi kırmızı, Can'ın kalemi mavi renkteydi. Ece'nin kaleminin rengi** tam 8 tane mavi kalemden oluşuyordu! Can hemen saymaya başladı: “Benim kalemim 8 tane mavi kalem, Ece’nin kalemi de 8 tane mavi kalem!”

Ece, kalemlerini sayarken biraz üzüldü. O sırada dedesi Mehmet Amca yanlarına geldi. “Ne yapıyorsun güzelim?” diye sordu gülümseyerek. Ece, gökyüzünün neden mavi olduğunu merak ederek cevap verdi: “Dede, gökyüzü neden hep mavi? Bazen beyaz bulutlar da
