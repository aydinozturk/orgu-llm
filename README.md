# Örgü

Örgü, Türkçe için sıfırdan eğitilmiş deneysel dil modelleri ailesidir. Modeller kendi tokenizer'ımız Örgü-88K v2'yi ve Llama tarzı bir mimariyi kullanır; önceden eğitilmiş Bilge veya Llama ağırlıklarından başlamaz. Bu depo modelleri çalıştırmak için gereken tokenizer'ı, script'leri, sonuçları ve 405M pretraining kodunu içerir.

| Model | Parametre | Ne işe yarar | Ağırlıklar |
|---|---:|---|---|
| **Örgü-1B Instruct v0.1** (en yeni) | 1,08 milyar | Kısa Türkçe sohbet, soru-cevap | [HF](https://huggingface.co/aydinozturk/Orgu-1B-Instruct-v0.1) |
| Örgü-1B Base v0.1 | 1,08 milyar | Metin devam ettirme, SFT için temel model | [HF](https://huggingface.co/aydinozturk/Orgu-1B-Base-v0.1) |
| Örgü-405M Base v0.1 | 405 milyon | Metin devam ettirme (erken checkpoint) | [HF](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1) · [GGUF](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1-GGUF) |

Yayımlanan modellerin hiçbiri tool calling eğitimi almadı. Context uzunluğu hepsinde 2048 token.

[Tokenizer araştırması](https://github.com/aydinozturk/turkce-tokenizer/tree/main/v2) · [1B pretraining kodu](https://github.com/aydinozturk/turkce-tokenizer/tree/main/lm/pretrain) · [SFT kodu](https://github.com/aydinozturk/turkce-tokenizer/tree/e38fecf/lm/sft) · [Türkçe testleri](results/Turkce-Test.md)

## Kurulum

Python 3.12 ile CPU veya CUDA üzerinde çalışır. Ağırlıklar ilk kullanımda Hugging Face'ten indirilir. Örgü-88K v2 için depodaki `orgu.py` ve `models/` birlikte kullanılır; standart `AutoTokenizer` bu özel tokenizer'ı ve chat template'i desteklemez.

```sh
git clone https://github.com/aydinozturk/orgu-llm.git
cd orgu-llm
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Örgü-1B Instruct v0.1 ile sohbet

[Örgü-1B Base v0.1](https://huggingface.co/aydinozturk/Orgu-1B-Base-v0.1) üzerine Türkçe instruction verisiyle SFT (supervised fine-tuning) yapılmış chat modelidir. Kısa sorulara akıcı Türkçe cevap verir; bilgi, hesap ve kod sorularında sık hata yapar. Eğitim single-turn konuşmalarla yapıldı; multi-turn sohbette ikinci cevaplar zayıf.

```sh
python chat.py "Türk kahvesi nasıl yapılır?"
python chat.py            # interaktif sohbet
```

`chat.py` varsayılan olarak `temperature=0.7`, `top_p=0.9` ve `seed=73` kullanır. Eğitimdeki chat template'i kurar; her parça ayrı tokenize edilir ve model cevabı JSON olarak yazıp EOS ile bitirir:

```
<BOS>{"system":"Sen yardımsever bir Türkçe asistansın.","tools":{}}
{"user":"Türk kahvesi nasıl yapılır?"}
assistant
{"text":"..."}<EOS>
```

Örnek:

> **Soru:** Şu metni tek cümleyle özetle: Şirketimiz bu yıl satışlarını yüzde yirmi artırdı, iki yeni şehirde şube açtı ve çalışan sayısını iki katına çıkardı.
>
> **Cevap:** Şirketimiz, satışlarında yüzde yirmi artış oldu ve iki yeni şehirde şube açtı. Çalışan sayımız iki katına çıktı.

OpenAI uyumlu `/v1/chat/completions` (LangChain `ChatOpenAI` ile) için turkce-tokenizer deposundaki [serve_chat.py](https://github.com/aydinozturk/turkce-tokenizer/blob/e38fecf/lm/sft/serve_chat.py) kullanılır. Bu depodaki `serve.py` Base modeller içindir; mesajları basit bir soru-cevap metnine çevirir ve Instruct modelinin chat template'ini kurmaz.

| Metric | Base v0.1 | Instruct v0.1 |
|---|---:|---:|
| SFT test loss (1,548 held-out examples, düşük daha iyi) | 3.161 | 2.588 |
| Genel Türkçe `bits per byte` (BPB), 5 alan ortalaması (düşük daha iyi) | 1.2953 | 1.2936 |
| Uzun mesafede kişi uyumu (contrast pairs) | 26/30 | 22/30 |

| Parameter | Value |
|---|---|
| SFT data | Aya Dataset, Turkish rows (3,809, human-written) + 30% of `merve/turkish_instructions` train rows (14,503) |
| Pretraining text mix | BİLGEM pretraining shards, 0.5× the SFT target tokens per step |
| SFT tokens | 1.81M · 1 epoch · 287 steps · 64 examples per step |
| Optimizer | AdamW (0.9, 0.95) · weight decay 0.1 |
| Learning rate | 1e-5, warmup + cosine |
| Loss | assistant answer + EOS only (prompt masked) |

Bilinen hatalar: "12 elma 4 kişiye" sorusuna 5 diyor, gezegenleri "A, B, C…" diye sayabiliyor, kod örnekleri bozuk. 20 sorunun tamamı [sonuç dosyasında](https://github.com/aydinozturk/turkce-tokenizer/blob/e38fecf/results/orgu-1b-instruct.json).

## Örgü-1B Base v0.1 ile metin devam ettirme

Örgü-405M ile aynı tokenizer ve mimari, 1.082.083.328 parametre. Toplam 8,70 milyar token işledi: önce ağırlıklı olarak BİLGEM kümeleriyle 6,70 milyar token, ardından Cosmos, FineWeb2-HQ ve Mogan Türkçe web metinlerinin payı artırılarak 2,00 milyar token. Instruction tuning almadı; soru sorulursa cevaplamak yerine metni sürdürebilir.

```sh
python generate.py "Bir zamanlar küçük bir kasabada" --tokens 48 --model aydinozturk/Orgu-1B-Base-v0.1
```

| Ölçüm | Örgü-405M | Örgü-1B |
|---|---:|---:|
| Doğal Türkçe ortalama BPB (5 alan, düşük daha iyi) | 1,5574 | 1,2965 |
| Uzun mesafede kişi uyumu (60 öğe) | 32/60 | 56/60 |
| Renk takibi, ilk ve ikinci kişi (48'er öğe) | 33/48 · 21/48 | 23/48 · 23/48 |

Bu tablo pretraining sonundaki ölçümleri gösterir; Instruct karşılaştırmasındaki Base değerleri SFT değerlendirme setinden alınmıştır. Ayrıntılı sonuçlar ve adım adım loss değerleri [results/orgu-1b](results/orgu-1b) içinde.

## vLLM sunucusu (Base modeller)

Linux ve Python 3.12 ile aşağıdaki seçeneklerden birini kullanın. `serve.py` prompt'u Örgü-88K v2 ile token ID'lerine çevirir, vLLM ile üretim yapar ve sonucu metne dönüştürür. Varsayılan model Örgü-405M Base'dir; 1B için `ORGU_MODEL=aydinozturk/Orgu-1B-Base-v0.1` verin ve isteklerde aynı model adını kullanın. vLLM kullanımı 1B için ayrıca test edilmedi.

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

CPU örneğindeki `0-7` aralığını kullanabildiğiniz CPU ID'lerine göre ayarlayın. Servis hazır olduğunda ikinci bir terminalden istek gönderin.

```sh
curl -fsS http://127.0.0.1:8765/v1/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"aydinozturk/Orgu-405M-Base-v0.1","prompt":"Bir zamanlar küçük bir kasabada","max_tokens":48,"temperature":0.7}'
```

Devam metni `choices[0].text` alanındadır. Tek bir prompt kullanın ve `BOS + prompt + max_tokens` toplamını 2048 tokenla sınırlayın.

### Chat Completions ve SSE streaming

Aynı servise `messages` ile istek gönderebilirsiniz. Unsloth Studio'da API type olarak **OpenAI Chat Completions**, Base URL olarak aynı makinede `http://127.0.0.1:8765/v1` ve model olarak servisteki model adını seçin.

```sh
curl -N -fsS http://127.0.0.1:8765/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"aydinozturk/Orgu-405M-Base-v0.1","messages":[{"role":"user","content":"Yağmur nasıl oluşur?"}],"max_tokens":64,"stream":true}'
```

`stream=true` ile metin `choices[0].delta.content` parçaları halinde gelir ve SSE akışı `[DONE]` ile biter. `stream=false` ile yanıt `choices[0].message.content` alanındadır. `/v1/completions` da streaming destekler. Base modeller instruction tuning almadığı için yanıtlar konudan sapabilir veya tekrara girebilir. Tool calling ve Responses API desteklenmez.

![Unsloth Studio'da Örgü-405M Base ile "Yapay zekâ nedir?" sohbeti](assets/unsloth-chat.png)

*Unsloth Studio'dan gerçek bir yanıtın baş kısmı. Görsel API bağlantısını gösterir. Base modelin yanıtları hatalı bilgi içerebilir.*

> **llama.cpp ile çalıştırma:** 405M'in GGUF sürümü ve özel tokenizer'ı çalıştıran API [Orgu-405M-Base-v0.1-GGUF](https://huggingface.co/aydinozturk/Orgu-405M-Base-v0.1-GGUF) deposundadır.

## Model ve eğitim

| Parameter | Örgü-405M Base | Örgü-1B Base |
|---|---|---|
| Parameters | 405,387,520 | 1,082,083,328 |
| Architecture | `LlamaForCausalLM` · GQA · RoPE · RMSNorm · SwiGLU | same |
| Tokenizer | Örgü-88K v2 | Örgü-88K v2 |
| `num_hidden_layers` | `18` | `20` |
| `hidden_size` | `1280` | `2048` |
| `intermediate_size` | `3168` | `5632` |
| `num_attention_heads` | `20` | `32` |
| `num_key_value_heads` | `5` | `8` |
| `max_position_embeddings` | `2048` | `2048` |
| `vocab_size` | `88000` | `88000` |
| `tie_word_embeddings` | `true` | `true` |
| `bos_token_id` / `eos_token_id` / `pad_token_id` | `87997` / `87998` / `87999` | same |
| Optimizer | AdamW | AdamW (0.9, 0.95) · weight decay 0.1 |
| Learning rate | warmup + cosine | stage 1: peak 3e-4, warmup + cosine · stage 2: 3e-5 → 0 |
| Training steps | 12,058 | 51,142 + 15,259 |
| Tokens per step | 131,072 | 131,072 |
| Training tokens | 1,580,466,176 | 8,703,311,872 |
| Weights | BF16 · Safetensors · 810,793,720 bytes | BF16 · Safetensors |

Örgü-405M, BİLGEM'in Wiki-Tr-Plus, Synthetic-Web, Synthetic-Math ve Synthetic-Stories kümelerinden filtreleme ve ayırma sonrası alınan 14.314.668 metinden oluşan havuzun bir kısmıyla eğitildi; hazırlanan 9,14 milyar tokenın %17,3'ünü işlemiş erken bir checkpoint'tir. 1B eğitim kodu ve devam eğitimi notları [turkce-tokenizer/lm/pretrain](https://github.com/aydinozturk/turkce-tokenizer/tree/main/lm/pretrain), 405M kodu bu depodaki [lm/pretrain](lm/pretrain/README.md) altındadır.

## Örgü-405M değerlendirmesi

262.144 tokenlık sabit örneklemde `validation loss` 11.6384'ten 2.4879'a düştü (nats/token). Beş alandaki 4.897 test metninde ortalama `bits per byte` (BPB) 1.5574 oldu. Kısa, elle hazırlanmış Türkçe denemelerde iyelik ve hâl ekleri için 24'er örneğin tamamında beklenen seçenek daha olasıydı. Uzun mesafeli kişi uyumunda 12/24, renk takibinde 13/24 sonuç alındı. Başkentler için iki seçenek arasında 23/24, seçenek olmadan ilk yanıtı üretmede 7/24 elde edildi. Bu küçük denemeler genel yeterlilik ölçüsü değildir.

MLX ile aldığımız örnek çıktının ilk cümlesi (`seed=73`, `temperature=0.7`, `top_k=40`, `max_new_tokens=60`):

> Bir zamanlar küçük bir kasabada yaşayan, mütevazı bir marangoz olan Ali Amca'nın hayatı, beklenmedik bir dönüşümle bambaşka bir yöne evrildi.

## Sınırlamalar

Modeller küçük ve deneyseldir. Bilgi uydurabilir, kişileri karıştırabilir ve eğitim metinlerinden parçaları tekrar edebilir. Çıktıları doğrulamadan karar vermek için kullanmayın. Güvenlik ve önyargı değerlendirmesi tamamlanmadı.

## Lisans

Aydın ÖZTÜRK'ün kod ve ağırlıklar üzerinde sahip olduğu haklar [MIT](LICENSE) kapsamındadır. `models/lemmas.json` [CC BY-SA 4.0](licenses/CC-BY-SA-4.0.txt) kapsamındadır. Diğer hak sahiplerinin koşulları [NOTICE.md](NOTICE.md) içinde belirtilmiştir.

## Yerel testler

Apple Silicon üzerinde depo kökünden çalıştırın. Testler indirilen 405M ağırlıklarını ve depodaki Örgü v2 sözlüğünü kullanır.

```sh
python -m pip install mlx==0.32.5 pyahocorasick==2.3.1 huggingface_hub numpy
hf download aydinozturk/Orgu-405M-Base-v0.1 model.safetensors config.json --local-dir data/orgu405/base
python lm/pretrain/local.py "Bir zamanlar küçük bir kasabada"
python lm/pretrain/test_tr.py contrasts
python lm/pretrain/test_tr.py samples
python lm/pretrain/capitals.py
```

Loss ölçümü ayrıca [ortak test önbelleğini](https://github.com/aydinozturk/turkce-tokenizer/blob/2a24186c759a4fa903a6b19a1b71d258f60b5561/lm/evaluate.py) gerektirir. Aynı `lm/cache/common.json` dosyası hazırsa `python lm/pretrain/test_tr.py corpus` çalıştırın. Test metinleri bu dağıtımda yer almıyor. [Eğitim ayarları ve veri hazırlama](lm/pretrain/README.md) ayrı belgelenmiştir.
