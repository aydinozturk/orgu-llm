# Örgü-405M Base

Örgü-88K v2 ile sıfırdan Türkçe metin tamamlama deneyi. Model 405.387.520 parametre, 18 katman, 1.280 gizli boyut, 20 sorgu başı, 5 KV başı, 3.168 SwiGLU ara boyutu ve 2.048 token bağlam kullanır. Girdi ve çıktı ağırlıkları paylaşılır. Eğitimde talimat veya araç çağrısı örneklerine özel bir aşama yoktur.

## Yerel kullanım

Ağırlıklar ve veriler Git dışında tutulur. Safetensors ve config.json dosyaları data/orgu405/base içinde olmalıdır. Apple Silicon için proje kökünde çalıştırın.

```sh
.venv/bin/python lm/pretrain/local.py "Türkiye'nin başkenti" --tokens 40
```

Standart Llama mimarisini okuyabilen Transformers ile ağırlıkları yükleyebilirsiniz. Metin ve kimlik dönüşümleri için bu depodaki orgu.Orgu88V2 kullanılır. Başlangıç kimliği 87997, bitiş 87998 ve dolgu 87999'dur.

```sh
uv run --no-project --python 3.12 --with torch==2.8.0 --with transformers==4.57.3 --with pyahocorasick==2.3.1 lm/pretrain/verify_hf.py
```

## CUDA eğitimi

Linux, g++, Python 3.12, PyTorch 2.15.0+cu132, liger-kernel 0.8.6, safetensors 0.8.0 ve Örgü bağımlılıkları kullanıldı. Komutları depo kökünde çalıştırın. Kaynak dosyaların bütünlüğü ile eğitim ve doğrulama ayrımı v2 betiklerinden gelir. Önce [v2 eğitim yönergelerine](https://github.com/aydinozturk/turkce-tokenizer/tree/2a24186c759a4fa903a6b19a1b71d258f60b5561/v2) göre data/orgu-v2/exclude.txt oluşturun. SHA-256 özeti e6738f0c4594b29521e118c1c23a2778655e9f37b30a38c65df92aa847755b14 olmalıdır. CUDA için uygun PyTorch sürümü kurulduktan sonra proje kökünde python -m pip install -r requirements-train.txt çalıştırın. Var olan verileri yeniden hazırlamak için eşzamanlı çalışan iş olmadığını kontrol edin. Paketlenmiş veriler bellek eşlemeli dosyalardan okunur.

```sh
export PYTHONPATH=.:v2:deps
date +%s > start
python v2/download.py
python v2/prepare.py
python lm/pretrain/pack.py
python lm/pretrain/check.py
python lm/pretrain/bench.py
# Süre ve fiyatı kendi koşunuza göre belirleyin.
export END_EPOCH=$(date -d '+8 hours' +%s)
export GPU_PRICE="${GPU_PRICE:?Saatlik USD ücretini ayarlayın}"
export GPU_BUDGET=100
bash lm/pretrain/run.sh
```

Pack işlemi her dosyadan bir metnin segmentasyonunu Python ile karşılaştırır ve toplam baytı kontrol eder. Gövdeyi oluşturan her metnin başına BOS ve sonuna EOS konur. Ardışık hedefler 2.048 tokenlık bloklara bölünür, tüm kaynaklar üzerinde blok sırası 73 tohumuyla karıştırılır. Son eksik grup kullanılmaz.

Eğitim BF16, AdamW, 8 dizi ve 8 gradyan biriktirme adımıyla her güncellemede 131.072 hedef token işler. İlk 300 güncellemede öğrenme oranı 0,0004'e çıkar. Sürenin son %65'inde kosinüs eğrisiyle 0,00004'e iner. Duvar saatine göre planlandığı için hızın ve kesintilerin öğrenme oranına etkisi vardır. Doğrulama 128 sabit blok üzerinde token başına doğal logaritmik kayıptır.

Eğitim süreci saat veya tahmini GPU bütçesi dolduğunda kayıt alıp çıkar. Kiralık sunucu açık kalır ve ayrıca ücretlenebilir. latest.pt ve previous.pt ağırlıklarla birlikte optimizer durumunu, step ve veri bilgilerini taşır. Aynı ayarlarla kesintiden devam etmek için run.sh komutunu yeniden çalıştırın. Süre sınırı sonrasında ek eğitim için yeni öğrenme oranı planı belirleyin. Sadece model.safetensors ile optimizer geri yüklenemez.
