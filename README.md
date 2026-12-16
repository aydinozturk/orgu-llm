# Örgü-405M Base v0.1

Örgü, Türkçe metinlerin devamını tahmin etmek için sıfırdan eğitilmiş deneysel bir dil modelidir. **v0.1 bir erken ön eğitim kaydıdır.** Hazırlanan 9,14 milyar tokenın %17,3'ü işlendi. Sohbet, talimat izleme ve araç çağırma eğitimi yapılmadı.

[Model ağırlıkları](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1) · [Eğitim kodu](https://github.com/aydinozturk/orgu-llm/tree/main/lm/pretrain) · [Türkçe testleri](https://github.com/aydinozturk/orgu-llm/blob/main/results/Turkce-Test.md) · [Tokenizer araştırması](https://github.com/aydinozturk/turkce-tokenizer/tree/main/v2)

## Hızlı başlangıç

Python 3.12 ile CPU veya CUDA üzerinde çalıştırın. İlk kullanımda model ağırlıkları Hugging Face üzerinden indirilir. Örgü-88K v2 için depodaki `orgu.py` ve `models/` birlikte kullanılır. Standart `AutoTokenizer` bu özel bölümleme yöntemini desteklemez.

```sh
git clone https://github.com/aydinozturk/orgu-llm.git
cd orgu-llm
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate.py "Bir zamanlar küçük bir kasabada" --tokens 48
```

Örnek bir MLX üretimi, tohum 73 ve sıcaklık 0,7 ile şöyle başladı.

> Bir zamanlar küçük bir kasabada yaşayan, mütevazı bir marangoz olan Ali Amca’nın hayatı, beklenmedik bir dönüşümle bambaşka bir yöne evrildi.

## Model ve eğitim

| Özellik | Değer |
|---|---|
| Parametre | 405.387.520 |
| Mimari | Llama uyumlu, nedensel Transformer, RoPE, RMSNorm, SwiGLU |
| Katman ve genişlik | 18 katman, 1.280 gizli boyut, 3.168 ara boyut |
| Dikkat | 20 sorgu, 5 anahtar/değer başı |
| Sözlük | Örgü-88K v2, paylaşılan girdi ve çıktı ağırlıkları |
| Bağlam | 2.048 token |
| BOS / EOS / PAD | 87997 / 87998 / 87999 |
| Eğitim | AdamW, 12.058 güncelleme, 131.072 hedef token/adım |
| İşlenen | 1.580.466.176 hedef token |
| Dağıtım | BF16 Safetensors, 810.793.720 bayt |

Model ve tokenizer önceden eğitilmiş Bilge veya Llama ağırlıkları kullanmaz. BİLGEM’in Wiki-Tr-Plus, Synthetic-Web, Synthetic-Math ve Synthetic-Stories kümelerinden filtreleme ve ayırma sonrası 14.314.668 metin eğitim havuzuna alındı. Metinler bloklara bölünüp karıştırıldı. Süre sınırına ulaşıldığında eğitim durduruldu. Sürüm bilgileri ve koşullar [kaynak bildiriminde](NOTICE.md) yer alır.

## Değerlendirme ve sınırlamalar

Sabit 262.144 doğrulama tokenında ortalama kayıp 11,6384'ten 2,4879 nat/tokena indi. Beş alandaki 4.897 test metninde alan ortalaması 1,5574 bit/bayt oldu. Kısa, elle hazırlanmış Türkçe denemelerde iyelik ve hâl ekleri için 24'er örneğin tamamında beklenen seçenek daha olasıydı. Uzun mesafeli kişi uyumunda 12/24, renk takibinde 13/24 sonuç alındı. Başkentler için iki seçenek arasında 23/24, seçenek olmadan ilk yanıtı üretmede 7/24 elde edildi. Bu küçük denemeler genel yeterlilik ölçüsü değildir.

Model bilgi uydurabilir, kişileri karıştırabilir ve eğitim metinlerinden parçaları tekrar edebilir. Çıktıları doğrulamadan karar vermek için kullanmayın. Güvenlik ve önyargı değerlendirmesi tamamlanmadı.

## Lisans

Aydın ÖZTÜRK'ün kod ve ağırlıklar üzerinde sahip olduğu haklar [MIT](LICENSE) kapsamındadır. `models/lemmas.json` [CC BY-SA 4.0](licenses/CC-BY-SA-4.0.txt) kapsamındadır. Diğer hak sahiplerinin koşulları [NOTICE.md](NOTICE.md) içinde belirtilmiştir.

## Yerel testler

Apple Silicon üzerinde depo kökünden çalıştırın. Testler indirilen ağırlıkları ve depodaki Örgü v2 sözlüğünü kullanır.

```sh
python -m pip install mlx==0.32.5 pyahocorasick==2.3.1 huggingface_hub numpy
hf download aydinozturk/Orgu-405M-Base-v0.1 model.safetensors config.json --local-dir data/orgu405/base
python lm/pretrain/local.py "Bir zamanlar küçük bir kasabada"
python lm/pretrain/test_tr.py contrasts
python lm/pretrain/test_tr.py samples
python lm/pretrain/capitals.py
```

Kayıp ölçümü ayrıca [ortak test önbelleğini](https://github.com/aydinozturk/turkce-tokenizer/blob/2a24186c759a4fa903a6b19a1b71d258f60b5561/lm/evaluate.py) gerektirir. Aynı `lm/cache/common.json` dosyası hazırsa `python lm/pretrain/test_tr.py corpus` çalıştırın. Test metinleri bu dağıtımda yer almıyor. [Eğitim ayarları ve veri hazırlama](lm/pretrain/README.md) ayrı belgelenmiştir.
