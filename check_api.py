"""Smoke test for serve.py. Uses the same tokenizer as the client."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from orgu import Orgu88V2

base = "http://127.0.0.1:" + os.getenv("ORGU_PORT", "8765")
t = Orgu88V2()


def call(path, payload=None, sse=False):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(base + path, data=data, headers={"Content-Type": "application/json"})
    if os.getenv("ORGU_API_KEY"):
        req.add_header("Authorization", "Bearer " + os.environ["ORGU_API_KEY"])
    with urlopen(req, timeout=120) as response:
        if sse:
            assert response.headers.get_content_type() == "text/event-stream"
            lines = [line.decode().strip() for line in response if line.strip()]
            assert lines[-1] == "data: [DONE]"
            return [json.loads(line.removeprefix("data: ")) for line in lines[:-1]]
        return json.load(response)


def test(prompt):
    body = {"model": model, "prompt": prompt, "max_tokens": 12, "temperature": 0}
    response = call("/v1/completions", body)
    choice = response["choices"][0]
    usage = response["usage"]
    assert response["model"] == model and choice["text"]
    assert usage["prompt_tokens"] == 1 + len(t.encode(prompt))
    assert usage["total_tokens"] == usage["prompt_tokens"] + usage["completion_tokens"]
    assert 0 < usage["completion_tokens"] <= 12
    assert choice["finish_reason"] in {"stop", "length"}
    return prompt + choice["text"]


if __name__ == "__main__":
    assert call("/health")["status"] == "ok"
    model = call("/v1/models")["data"][0]["id"]
    prompts = [
        "Bir zamanlar küçük bir kasabada",
        "İstanbul'da yağmur başlayınca",
        "Bugün öğrencilerimizden",
    ]
    with ThreadPoolExecutor(3) as pool:
        samples = list(pool.map(test, prompts))
    print(*samples, sep="\n")
    assert test(prompts[0]) == samples[0]
    for body, status in [
        ({"prompt": "Ankara", "max_tokens": 2047}, 400),
        ({"prompt": "Merhaba", "stop": ""}, 400),
        ({"prompt": "Merhaba", "model": "unknown"}, 404),
    ]:
        try:
            call("/v1/completions", body)
        except HTTPError as error:
            assert error.code == status
        else:
            raise AssertionError(body)
    for chat in (False, True):
        path = "/v1/chat/completions" if chat else "/v1/completions"
        body = {"temperature": 0, "max_tokens": 24}
        if chat:
            body["messages"] = [
                {"role": "system", "content": "Türkçe konuş."},
                {
                    "role": "user",
                    "content": [{"type": "text", "text": "Merhaba, nasılsın?"}],
                },
            ]
        else:
            body["prompt"] = prompts[0]
        plain = call(path, body)
        choice = plain["choices"][0]
        expected = choice["message"]["content"] if chat else choice["text"]
        events = call(
            path, dict(body, stream=True, stream_options={"include_usage": True}), True
        )
        assert events[-1]["usage"] == plain["usage"]
        choices = [x["choices"][0] for x in events[:-1]]
        if chat:
            assert choices[0]["delta"]["role"] == "assistant"
        text = "".join(
            x["delta"].get("content", "") if chat else x["text"] for x in choices
        )
        assert (
            len(choices) > 2 and choices[-1]["finish_reason"] == choice["finish_reason"]
        )
        assert text == expected and text and "�" not in text
        print(path, len(events), text[:90])
    stopped = call(
        "/v1/completions",
        {"prompt": prompts[0], "temperature": 0, "stop": "emekli bir"},
    )
    assert (
        stopped["choices"][0]["finish_reason"] == "stop"
        and "emekli" not in stopped["choices"][0]["text"]
    )
    print("API OK")
