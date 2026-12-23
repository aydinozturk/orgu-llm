# Örgü-405M Base v0.1

Örgü, Türkçe metinlerin devamını tahmin etmek için sıfırdan eğitilmiş deneysel bir dil modelidir. **v0.1, pretraining sürecinin erken bir checkpoint’i.** Model, hazırlanan 9,14 milyar tokenın %17,3’ünü işledi. Bu sürümde instruction tuning veya tool calling eğitimi yapılmadı.

[Model ağırlıkları](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1) · [Eğitim kodu](https://github.com/aydinozturk/orgu-llm/tree/main/lm/pretrain) · [Türkçe testleri](https://github.com/aydinozturk/orgu-llm/blob/main/results/Turkce-Test.md) · [Tokenizer araştırması](https://github.com/aydinozturk/turkce-tokenizer/tree/main/v2)

## Yeni: Örgü-1B Base v0.1

[Örgü-1B Base v0.1](https://huggingface.co/aydinozturk/Orgu-1B-Base-v0.1) aynı tokenizer ve mimariyle 1.082.083.328 parametreye büyütülmüş sürümdür. 8,70 milyar token işledi: önce ağırlıklı olarak BİLGEM kümeleriyle 6,70 milyar, ardından Cosmos, FineWeb2-HQ ve Mogan Türkçe web metinlerinin payı artırılarak 2,00 milyar token. Instruction tuning almadı.

```sh
python generate.py "Bir zamanlar küçük bir kasabada" --tokens 48 --model aydinozturk/Orgu-1B-Base-v0.1
```

vLLM sunucusunda `ORGU_MODEL=aydinozturk/Orgu-1B-Base-v0.1` ile kullanılır. vLLM kullanımı bu sürüm için ayrıca test edilmedi.

| Ölçüm | Örgü-405M | Örgü-1B |
|---|---:|---:|
| Doğal Türkçe ortalama bit/bayt (5 alan, düşük daha iyi) | 1,5574 | 1,2965 |
| Uzun mesafede kişi uyumu (60 öğe) | 32/60 | 56/60 |
| Renk takibi, ilk ve ikinci kişi (48'er öğe) | 33/48 · 21/48 | 23/48 · 23/48 |

Ayrıntılı sonuçlar ve adım adım kayıplar [results/orgu-1b](results/orgu-1b) içinde. 1B eğitim kodu ve devam eğitimi notları [turkce-tokenizer/lm/pretrain](https://github.com/aydinozturk/turkce-tokenizer/tree/main/lm/pretrain) altındadır. Bu depodaki `lm/pretrain` 405M sürümünün kodudur.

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

MLX ile aldığımız örnek çıktının ilk cümlesi aşağıda. Bu örnekte `seed=73`, `temperature=0.7`, `top_k=40` ve `max_new_tokens=60` kullandık.

> Bir zamanlar küçük bir kasabada yaşayan, mütevazı bir marangoz olan Ali Amca’nın hayatı, beklenmedik bir dönüşümle bambaşka bir yöne evrildi.

> **llama.cpp ile çalıştırma:** GGUF sürümü ve özel tokenizer'ı çalıştıran API [Orgu-405M-Base-v0.1-GGUF](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1-GGUF) deposundadır.

## vLLM ile çalıştırma

[orgu-llm](https://github.com/aydinozturk/orgu-llm) dizininde Linux ve Python 3.12 ile aşağıdaki seçeneklerden birini kullanın. Örgü-88K v2 özel bir tokenizer kullandığı için `serve.py` prompt’u token ID’lerine çevirir, vLLM ile üretim yapar ve sonucu metne dönüştürür.

**CUDA**

```sh
uv venv --python 3.12 .venv-vllm
uv pip install --python .venv-vllm/bin/python -r requirements-vllm.txt
.venv-vllm/bin/python serve.py
```

**CPU (Linux x86_64, AVX2)**

```sh
uv venv --python 3.12 .venv-cpu
uv pip install --python .venv-cpu/bin/python --torch-backend cpu \
  --extra-index-url https://wheels.vllm.ai/0.17.1/cpu/ -r requirements-vllm-cpu.txt
ORGU_DTYPE=float32 VLLM_CPU_KVCACHE_SPACE=1 OMP_NUM_THREADS=8 \
  VLLM_CPU_OMP_THREADS_BIND=0-7 .venv-cpu/bin/python serve.py
```

Model ilk çalıştırmada Hugging Face’ten indirilir. CPU örneğindeki `0-7` aralığını kullanabildiğiniz CPU ID’lerine göre ayarlayın. Servis hazır olduğunda ikinci bir terminalden istek gönderin.

```sh
curl -fsS http://127.0.0.1:8765/v1/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"aydinozturk/Orgu-405M-Base-v0.1","prompt":"Bir zamanlar küçük bir kasabada","max_tokens":48,"temperature":0.7}'
```

Devam metni `choices[0].text` alanındadır. Tek bir prompt kullanın ve `BOS + prompt + max_tokens` toplamını 2048 tokenla sınırlayın.

### Chat Completions ve SSE streaming

Aynı vLLM servisine `messages` ile istek gönderebilirsiniz. Unsloth Studio’da API type olarak **OpenAI Chat Completions**, Base URL olarak aynı makinede `http://127.0.0.1:8765/v1` ve model olarak `aydinozturk/Orgu-405M-Base-v0.1` seçin.

```sh
curl -N -fsS http://127.0.0.1:8765/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"aydinozturk/Orgu-405M-Base-v0.1","messages":[{"role":"user","content":"Yağmur nasıl oluşur?"}],"max_tokens":64,"stream":true}'
```

`stream=true` ile metin `choices[0].delta.content` parçaları halinde gelir ve SSE akışı `[DONE]` ile biter. `stream=false` ile yanıt `choices[0].message.content` alanındadır. `/v1/completions` da streaming destekler.

Örgü-405M Base için mesajlar basit bir Türkçe soru-cevap formatına dönüştürülür. Model instruction tuning almadığı için yanıtlar konudan sapabilir veya tekrara girebilir. Bu sürüm yalnızca metin destekler. Tool calling ve Responses API kullanılamaz.

![Unsloth Studio’da Örgü-405M Base ile “Yapay zekâ nedir?” sohbeti](assets/unsloth-chat.png)

*Unsloth Studio’dan gerçek bir yanıtın baş kısmı. Görsel API bağlantısını gösterir. Base modelin yanıtları hatalı bilgi içerebilir.*

## Model ve eğitim

| Parameter | Value |
|---|---|
| Parameters | 405,387,520 |
| Architecture | `LlamaForCausalLM` · GQA · RoPE · RMSNorm · SwiGLU |
| Tokenizer | Örgü-88K v2 |
| `num_hidden_layers` | `18` |
| `hidden_size` | `1280` |
| `intermediate_size` | `3168` |
| `num_attention_heads` | `20` |
| `num_key_value_heads` | `5` |
| `max_position_embeddings` | `2048` |
| `vocab_size` | `88000` |
| `tie_word_embeddings` | `true` |
| `bos_token_id` | `87997` |
| `eos_token_id` | `87998` |
| `pad_token_id` | `87999` |
| Optimizer | AdamW |
| Training steps | 12,058 |
| Tokens per step | 131,072 |
| Training tokens | 1,580,466,176 |
| Weights | BF16 · Safetensors · 810,793,720 bytes |

Model ve tokenizer önceden eğitilmiş Bilge veya Llama ağırlıkları kullanmaz. BİLGEM’in Wiki-Tr-Plus, Synthetic-Web, Synthetic-Math ve Synthetic-Stories kümelerinden filtreleme ve ayırma sonrası 14.314.668 metin eğitim havuzuna alındı. Metinler bloklara bölünüp karıştırıldı. Süre sınırına ulaşıldığında eğitim durduruldu. Sürüm bilgileri ve koşullar [kaynak bildiriminde](NOTICE.md) yer alır.

## Değerlendirme ve sınırlamalar

262.144 tokenlık sabit örneklemde `validation loss` 11.6384’ten 2.4879’a düştü (nats/token). Beş alandaki 4.897 test metninde ortalama `bits per byte` (BPB) 1.5574 oldu. Kısa, elle hazırlanmış Türkçe denemelerde iyelik ve hâl ekleri için 24'er örneğin tamamında beklenen seçenek daha olasıydı. Uzun mesafeli kişi uyumunda 12/24, renk takibinde 13/24 sonuç alındı. Başkentler için iki seçenek arasında 23/24, seçenek olmadan ilk yanıtı üretmede 7/24 elde edildi. Bu küçük denemeler genel yeterlilik ölçüsü değildir.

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
