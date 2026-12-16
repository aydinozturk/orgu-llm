"""Türkçe metin tamamlama. Yerel HF klasöründen veya sürüm deposundan okur."""

import argparse
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM

from orgu import Orgu88V2

REPO = "aydinozturk/Orgu-405M-Base-v0.1"
here = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Örgü-405M Base")
    parser.add_argument("prompt")
    parser.add_argument(
        "--model", default=str(here) if (here / "model.safetensors").is_file() else REPO
    )
    parser.add_argument("--tokens", type=int, default=48)
    parser.add_argument("--temperature", type=float, default=0.7)
    args = parser.parse_args()
    torch.manual_seed(73)
    t = Orgu88V2()
    seq = [t.bos, *t.encode(args.prompt)]
    if not 1 <= args.tokens <= 2048 - len(seq) or args.temperature < 0:
        parser.error(
            "Toplam uzunluk 2048 tokenı aşamaz. --tokens en az 1, --temperature en az 0 olmalı."
        )
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = (
        torch.bfloat16
        if device == "cuda" and torch.cuda.is_bf16_supported()
        else torch.float32
    )
    model = (
        AutoModelForCausalLM.from_pretrained(
            args.model, dtype=dtype, use_safetensors=True
        )
        .eval()
        .to(device)
    )
    ids = torch.tensor([seq], device=device)
    sample = (
        {"do_sample": True, "temperature": args.temperature, "top_k": 40}
        if args.temperature
        else {"do_sample": False}
    )
    with torch.inference_mode():
        result = model.generate(
            ids,
            attention_mask=torch.ones_like(ids),
            max_new_tokens=args.tokens,
            suppress_tokens=[t.bos, t.pad],
            **sample,
        )
    print(t.decode([i for i in result[0].tolist() if i < t.bos]))


if __name__ == "__main__":
    main()
