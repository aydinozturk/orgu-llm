"""Örgü-88K v2. Encoding only. See NOTICE.md for the vocabulary and lemma credits."""

from pathlib import Path
import json
import ahocorasick

SUFFIXES = frozenset(
    """lar ler ları leri lardan lerden ların lerin dan den tan ten da de ta te la le lık lik luk lük lı li lu lü cı ci cu cü sız siz suz süz mız miz muz müz ımız imiz umuz ümüz ın in un ün nın nin nun nün ya ye yı yi yu yü sı si su sü mak mek yor ıyor iyor uyor üyor dı di du dü tı ti tu tü mış miş muş müş acak ecek dır dir dur dür ma me ken ca ce""".split()
)


class Orgu88V2:
    """Independent byte vocabulary. Find a shortest segmentation across each text."""

    def __init__(
        self,
        path=Path(__file__).resolve().parent / "models/orgu88-v2.json",
        morphology=True,
    ):
        model = json.loads(Path(path).read_text())
        self.tokens = [bytes.fromhex(piece) for piece in model["pieces"]]
        self.bos, self.eos, self.pad = (model[k] for k in ("bos", "eos", "pad"))
        self.vocab_size = len(self.tokens) + 3
        if (
            model["format"] != "orgu-hex-v1"
            or self.vocab_size != 88000
            or (self.bos, self.eos, self.pad) != (87997, 87998, 87999)
            or len(set(self.tokens)) != 87997
            or b"" in self.tokens
            or self.tokens[:256] != [bytes([k]) for k in range(256)]
        ):
            raise ValueError("Invalid Örgü-88K v2 vocabulary")
        lemma_path = Path(__file__).resolve().parent / "models/lemmas.json"
        lemmas = set(json.loads(lemma_path.read_text())) if morphology else set()
        self.index = ahocorasick.Automaton()
        for idx, token in enumerate(self.tokens):
            part = token.decode("utf-8", "replace")
            penalty = 100 * ("�" in part) - 10 * (morphology and part in SUFFIXES)
            root = part.lstrip() in lemmas
            # Latin-1 is a reversible one-character view of each byte for pyahocorasick.
            self.index.add_word(
                token.decode("latin1"), (len(token), idx, penalty, root)
            )
        self.index.make_automaton()

    def encode(self, text):
        data = text.encode("utf-8")
        best = [(0, 0, 0, 0)] + [(len(data) + 1,)] * len(data)
        for last, (length, idx, penalty, root) in self.index.iter(
            data.decode("latin1")
        ):
            end = last + 1
            start = end - length
            n, cost = best[start][:2]
            if root and (not start or data[start] == 32 or data[start - 1] <= 32):
                penalty -= 20
            candidate = (n + 1, cost + penalty, idx, start)
            if candidate < best[end]:
                best[end] = candidate
        ids = []
        end = len(data)
        while end:
            _, _, idx, end = best[end]
            ids.append(idx)
        ids.reverse()
        return ids

    def decode(self, ids):
        parts = []
        for idx in ids:
            if not 0 <= idx < self.bos:
                raise ValueError(f"Control or invalid ID: {idx}")
            parts.append(self.tokens[idx])
        return b"".join(parts).decode("utf-8", "replace")
