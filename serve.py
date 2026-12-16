"""Serve Örgü-405M Base through vLLM on loopback by default. Run with python serve.py."""

import os
import secrets
import time
from contextlib import asynccontextmanager
from uuid import uuid4

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from vllm import AsyncEngineArgs, AsyncLLMEngine, SamplingParams
from vllm.sampling_params import RequestOutputKind

from orgu import Orgu88V2

MODEL = "aydinozturk/Orgu-405M-Base-v0.1"
CONTEXT = 2048
HOST = os.getenv("ORGU_HOST", "127.0.0.1")
KEY = os.getenv("ORGU_API_KEY", "")
if HOST != "127.0.0.1" and len(KEY) < 32:
    raise RuntimeError("Set ORGU_API_KEY to a random secret of at least 32 characters.")


@asynccontextmanager
async def lifespan(app):
    app.state.tok = Orgu88V2()
    args = AsyncEngineArgs(
        model=os.environ.get("ORGU_MODEL", MODEL),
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


class Completion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(max_length=65536)
    model: str = MODEL
    max_tokens: int = Field(default=48, ge=1, le=2047)
    temperature: float = Field(default=0.7, ge=0, le=2)
    top_p: float = Field(default=1.0, gt=0, le=1)
    top_k: int = Field(default=40, ge=1, le=88000)
    seed: int = Field(default=73, ge=0, le=2147483647)
    stream: bool = False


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


@app.post("/v1/completions")
async def complete(request: Completion):
    if request.model != MODEL:
        raise HTTPException(404, "Unknown model")
    if request.stream:
        raise HTTPException(400, "Streaming is not supported")
    tok = app.state.tok
    ids = [tok.bos, *tok.encode(request.prompt)]
    if len(ids) + request.max_tokens > CONTEXT:
        raise HTTPException(400, "BOS + prompt + max_tokens must fit in 2048 tokens")
    params = SamplingParams(
        max_tokens=request.max_tokens,
        temperature=request.temperature,
        top_p=request.top_p,
        top_k=request.top_k,
        seed=request.seed,
        stop_token_ids=[tok.eos],
        logit_bias={tok.pad: -100.0, tok.bos: -100.0},
        detokenize=False,
        output_kind=RequestOutputKind.FINAL_ONLY,
    )
    rid = "cmpl-" + uuid4().hex
    async for result in app.state.engine.generate(
        {"prompt_token_ids": ids}, params, rid
    ):
        output = result.outputs[0]
        tokens = output.token_ids
        return {
            "id": rid,
            "object": "text_completion",
            "created": int(time.time()),
            "model": MODEL,
            "choices": [
                {
                    "index": 0,
                    "text": tok.decode([i for i in tokens if i < tok.bos]),
                    "finish_reason": output.finish_reason,
                    "logprobs": None,
                }
            ],
            "usage": {
                "prompt_tokens": len(ids),
                "completion_tokens": len(tokens),
                "total_tokens": len(ids) + len(tokens),
            },
        }
    raise HTTPException(503, "Generation interrupted")


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=int(os.getenv("ORGU_PORT", "8765")))
