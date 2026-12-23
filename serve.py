"""Serve an Örgü Base model (default Örgü-405M Base, ORGU_MODEL for another) through vLLM on loopback by default. Run with python serve.py."""

import codecs
import json
import os
import secrets
import time
from contextlib import asynccontextmanager
from typing import Literal
from uuid import uuid4

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field
from vllm import AsyncEngineArgs, AsyncLLMEngine, SamplingParams
from vllm.sampling_params import RequestOutputKind

from orgu import Orgu88V2

MODEL = os.environ.get("ORGU_MODEL", "aydinozturk/Orgu-405M-Base-v0.1")
CONTEXT = 2048
HOST = os.getenv("ORGU_HOST", "127.0.0.1")
KEY = os.getenv("ORGU_API_KEY", "")
if HOST != "127.0.0.1" and len(KEY) < 32:
    raise RuntimeError("Set ORGU_API_KEY to a random secret of at least 32 characters.")


@asynccontextmanager
async def lifespan(app):
    app.state.tok = Orgu88V2()
    args = AsyncEngineArgs(
        model=MODEL,
        skip_tokenizer_init=True,
        dtype=os.getenv("ORGU_DTYPE", "bfloat16"),
        max_model_len=CONTEXT,
        gpu_memory_utilization=0.50,
        max_num_seqs=16,
        enforce_eager=True,
    )
    engine = AsyncLLMEngine.from_engine_args(args)
    app.state.engine = engine
    try:
        yield
    finally:
        engine.shutdown()


app = FastAPI(title="Örgü-405M Base", lifespan=lifespan)


@app.middleware("http")
async def authenticate(request: Request, call_next):
    if KEY and not secrets.compare_digest(
        request.headers.get("authorization", "").encode(), ("Bearer " + KEY).encode()
    ):
        return JSONResponse(
            {"detail": "Unauthorized"},
            status_code=401,
            headers={"WWW-Authenticate": "Bearer"},
        )
    return await call_next(request)


@app.get("/health")
async def health():
    await app.state.engine.check_health()
    return {"status": "ok"}


@app.get("/v1/models")
async def models():
    return {
        "object": "list",
        "data": [
            {"id": MODEL, "object": "model", "owned_by": "aydinozturk", "created": 0}
        ],
    }


class Options(BaseModel):
    model: str = MODEL
    max_tokens: int | None = Field(default=None, ge=1)
    max_completion_tokens: int | None = Field(default=None, ge=1)
    temperature: float | None = Field(default=0.7, ge=0, le=2)
    top_p: float | None = Field(default=1.0, gt=0, le=1)
    top_k: int | None = Field(default=40, ge=-1, le=88000)
    seed: int | None = Field(default=73, ge=0, le=2147483647)
    frequency_penalty: float | None = Field(default=0, ge=-2, le=2)
    presence_penalty: float | None = Field(default=0, ge=-2, le=2)
    repetition_penalty: float | None = Field(default=None, gt=0)
    stream: bool = False
    stream_options: dict | None = None
    stop: str | list[str] | None = None
    n: Literal[1] = 1


class Completion(Options):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(max_length=65536)


class TextPart(BaseModel):
    type: Literal["text"]
    text: str


class Message(BaseModel):
    role: Literal["system", "developer", "assistant", "user"]
    content: str | list[TextPart]


class Chat(Options):
    messages: list[Message] = Field(min_length=1)
    tools: list | None = None


def format_chat(messages):
    # Base model has no trained chat template. Represent prior turns as a Turkish dialogue.
    labels = {
        "user": "Soru",
        "assistant": "Cevap",
        "system": "Sistem",
        "developer": "Sistem",
    }
    lines = []
    for m in messages:
        content = (
            m.content
            if isinstance(m.content, str)
            else "".join(part.text for part in m.content)
        )
        lines.append(f"{labels[m.role]}: {content}")
    return "\n".join(lines) + "\nCevap:"


def event(data):
    return (
        "data: " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n\n"
    )


def split_stop(text, stops, finished):
    ends = [text.index(s) for s in stops if s in text]
    if ends:
        return text[: min(ends)], "", True
    if not finished:
        # A stop sequence can cross token boundaries.
        keep = max(
            (
                k
                for s in stops
                for k in range(1, min(len(text) + 1, len(s)))
                if text.endswith(s[:k])
            ),
            default=0,
        )
        if keep:
            return text[:-keep], text[-keep:], False
    return text, "", False


async def respond(request, prompt, chat):
    if request.model != MODEL:
        raise HTTPException(404, "Unknown model")
    if len(prompt) > 65536:
        raise HTTPException(400, "Prompt too long")
    tok = app.state.tok
    ids = [tok.bos, *tok.encode(prompt)]
    limit = request.max_completion_tokens or request.max_tokens or (256 if chat else 48)
    if chat:
        limit = min(limit, CONTEXT - len(ids))
    if limit < 1 or len(ids) + limit > CONTEXT:
        raise HTTPException(400, "BOS + prompt + max_tokens must fit in 2048 tokens")
    stops = (
        [request.stop] if isinstance(request.stop, str) else list(request.stop or [])
    )
    if len(stops) > 16 or any(not 0 < len(s) <= 128 for s in stops):
        raise HTTPException(400, "Invalid stop sequence")
    if chat:
        stops.extend(["\nSoru:", "\nSistem:", "\nCevap:"])
    params = SamplingParams(
        max_tokens=limit,
        temperature=request.temperature if request.temperature is not None else 0.7,
        top_p=request.top_p or 1.0,
        top_k=request.top_k or -1,
        seed=request.seed,
        frequency_penalty=request.frequency_penalty or 0.0,
        presence_penalty=request.presence_penalty or 0.0,
        repetition_penalty=request.repetition_penalty or (1.08 if chat else 1.0),
        stop_token_ids=[tok.eos],
        logit_bias={tok.pad: -100.0, tok.bos: -100.0},
        detokenize=False,
        output_kind=RequestOutputKind.DELTA,
    )
    rid = ("chatcmpl-" if chat else "cmpl-") + uuid4().hex
    obj = (
        "text_completion"
        if not chat
        else ("chat.completion.chunk" if request.stream else "chat.completion")
    )
    meta = {"id": rid, "object": obj, "created": int(time.time()), "model": MODEL}
    usage = {
        "prompt_tokens": len(ids),
        "completion_tokens": 0,
        "total_tokens": len(ids),
    }

    async def generate():
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        pending = ""
        engine = app.state.engine
        generation = engine.generate({"prompt_token_ids": ids}, params, rid)
        try:
            async for result in generation:
                if not result.outputs:
                    continue
                output = result.outputs[0]
                tokens = output.token_ids
                usage["completion_tokens"] += len(tokens)
                usage["total_tokens"] += len(tokens)
                raw = b"".join(tok.tokens[i] for i in tokens if i < tok.bos)
                pending += decoder.decode(raw, final=result.finished)
                text, pending, stop = split_stop(pending, stops, result.finished)
                if text:
                    yield text, None
                if result.finished or stop:
                    yield "", "stop" if stop else (output.finish_reason or "stop")
                    return
            raise RuntimeError("Incomplete generation")
        finally:
            await generation.aclose()

    def chunk(delta, reason=None):
        field = "delta" if chat else "text"
        return event(
            {
                **meta,
                "choices": [
                    {
                        "index": 0,
                        field: delta,
                        "logprobs": None,
                        "finish_reason": reason,
                    }
                ],
            }
        )

    async def stream():
        if chat:
            yield chunk({"role": "assistant", "content": ""})
        async for text, reason in generate():
            yield chunk(({"content": text} if text else {}) if chat else text, reason)
        if (request.stream_options or {}).get("include_usage"):
            yield event({**meta, "choices": [], "usage": usage})
        yield "data: [DONE]\n\n"

    if request.stream:
        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache, no-transform",
                "X-Accel-Buffering": "no",
            },
        )
    parts = []
    async for text, reason in generate():
        parts.append(text)
    text = "".join(parts)
    choice = {"index": 0, "logprobs": None, "finish_reason": reason}
    if chat:
        choice["message"] = {"role": "assistant", "content": text}
    else:
        choice["text"] = text
    return {**meta, "choices": [choice], "usage": usage}


@app.post("/v1/completions")
async def complete(request: Completion):
    return await respond(request, request.prompt, False)


@app.post("/v1/chat/completions")
async def chat_complete(request: Chat):
    if request.tools:
        raise HTTPException(400, "Tool calling is not supported")
    return await respond(request, format_chat(request.messages), True)


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=int(os.getenv("ORGU_PORT", "8765")))
