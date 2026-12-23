# Kaynaklar ve lisans kapsamı

Aydın ÖZTÜRK'ün özgün kod, belgeler, sözlük ve model ağırlıkları üzerinde sahip olduğu haklar [MIT](LICENSE) kapsamındadır. Üçüncü taraf içeriklerin kendi lisansları geçerlidir. Bu dağıtım kaynak veri kümelerini veya başka bir dil modelinin ağırlıklarını içermez. Veri sağlayıcıları bu çalışmayı onaylamış sayılmaz.

## Eğitim verisi

TÜBİTAK BİLGEM tarafından yayımlanan aşağıdaki sürümler kullanıldı. Metinler filtrelendi, tam kopyaları kontrol edildi ve doğrulama kayıtları ayrıldı. Örgü-88K v2 için ağırlıklı bayt dizileri öğrenildi. Model eğitiminde belgeler tokenlara çevrildi, başlangıç ve bitiş işaretleri eklendi, bloklara ayrılıp karıştırıldı. Blokların bir kısmıyla sıfırdan ön eğitim yapıldı.

- [BILGE-Wiki-Tr-Plus](https://huggingface.co/datasets/BILGEM-AI/BILGE-Wiki-Tr-Plus/tree/ba6cf9c1a2f55575a60edeea3cdd3462ca1657a7) veri kartı [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) belirtir. Kaynağı 20 Kasım 2025 tarihli Türkçe Vikipedi dökümüdür. [Türkçe Vikipedi katkıcılarının](https://tr.wikipedia.org/) metinlerindeki haklar saklıdır. Özgün maddelerin geçmiş sayfaları katkıcıları gösterir. [Wikimedia kullanım koşulları](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) ve ilgili metinlerde [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) dikkate alınmalıdır.
- [BILGE-Synthetic-Web](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Web/tree/9c63cab2f38c74c7654ce40678f6e02c1c6948e8), [BILGE-Synthetic-Math](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Math/tree/365c51f53b4837233f2ecff024575ba9d6d75743) ve [BILGE-Synthetic-Stories](https://huggingface.co/datasets/BILGEM-AI/BILGE-Synthetic-Stories/tree/ab6ba3710a5064b470a43a23f1d1d5705d11a3ab) veri kartları [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) belirtir.

Bu bölüm Örgü-405M Base içindir. Örgü-1B modellerinin kaynakları ve koşulları kendi bildirimlerinde listelenir:

- [Örgü-1B Base v0.1](https://huggingface.co/aydinozturk/Orgu-1B-Base-v0.1/blob/main/NOTICE.md): BİLGEM kümelerine ek olarak Cosmos Turkish Corpus v1.0 ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), FineWeb2-HQ `tur_Latn` ve Mogan Turkish Web ([ODC-By 1.0](https://opendatacommons.org/licenses/by/1-0/)).
- [Örgü-1B Instruct v0.1](https://huggingface.co/aydinozturk/Orgu-1B-Instruct-v0.1/blob/main/NOTICE.md): SFT verisi olarak Aya Dataset'in Türkçe satırları ve `merve/turkish_instructions` satırlarının %30'u (veri kartları [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) belirtir). `merve/turkish_instructions` kökenini açıklamaz ve Alpaca tarzı bir çeviriye benzer; ticari kullanım öncesinde bu kökeni ayrıca değerlendirin.

## Tokenizer

[Örgü-88K v2](https://github.com/aydinozturk/turkce-tokenizer/tree/2a24186c759a4fa903a6b19a1b71d258f60b5561/v2) bağımsız eğitildi. Bu dağıtımda yalnızca v2 kodlayıcısı bulunur. Sözlük ve kök listesi korunmuştur.

**models/lemmas.json** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) ile dağıtılır. Boğaziçi Üniversitesi TABILAB ekibinin [UD Turkish BOUN r2.16](https://github.com/UniversalDependencies/UD_Turkish-BOUN/tree/r2.16) eğitim bölümündeki en az üç harfli alfabetik lemmalar seçildi, tekilleştirildi ve sıralandı. Kaynak metinler Türkçe Ulusal Derlemi'nden gelir. Marşan ve diğerleri, [Enhancements to the BOUN Treebank Reflecting the Agglutinative Nature of Turkish](https://arxiv.org/abs/2207.11782).

## Değerlendirme

[Önceki çalışmanın test kaynakları ve atıfları](https://github.com/aydinozturk/turkce-tokenizer/blob/2a24186c759a4fa903a6b19a1b71d258f60b5561/NOTICE.md) ayrıca geçerlidir. Test derlemlerinin metinleri dağıtılmıyor. IMST için CC BY-NC-SA 4.0 dahil ilgili kaynak koşullarını yeniden değerlendirme öncesinde inceleyin. Model kaynak metinleri tekrar edebilir. Bir çıktının kullanım hakları garanti edilmez.

[Apache 2.0](licenses/Apache-2.0.txt) · [CC BY 4.0](licenses/CC-BY-4.0.txt) · [CC BY-SA 4.0](licenses/CC-BY-SA-4.0.txt)
