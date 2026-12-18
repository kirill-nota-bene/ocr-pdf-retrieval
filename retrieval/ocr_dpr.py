"""Локальный поиск по страницам PDF и изображениям."""
import json
from functools import cached_property
from pathlib import Path

import numpy as np
import onnxruntime as ort
import pymupdf
from tokenizers import Tokenizer

from .bm25 import bm25_scores
from .paths import MODELS, TESSDATA

FORMATS = {".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}
MODEL = "Xenova/multilingual-e5-small/quantized-v1"


def pages(source, force_ocr=False):
    source = Path(source).resolve(strict=True)
    paths = [source] if source.is_file() else sorted(source.rglob("*"))
    for path in paths:
        if not path.is_file() or path.suffix.lower() not in FORMATS:
            continue
        try:
            with pymupdf.open(path) as doc:
                if doc.needs_pass:
                    raise ValueError("Документ защищён паролем")
                for page in doc:
                    native = page.get_text(sort=True).strip()
                    full = force_ocr or not native
                    if full or page.get_images():
                        tp = page.get_textpage_ocr(
                            language="rus+eng", tessdata=str(TESSDATA),
                            dpi=250, full=full,
                        )
                        text = page.get_text(textpage=tp, sort=True)
                        mode = "ocr" if full else "mixed"
                    else:
                        text, mode = native, "text"
                    if text.strip():
                        yield str(path), page.number + 1, mode, text
        except Exception as exc:
            raise RuntimeError(f"{path} — {exc}") from exc


class Retriever:
    @cached_property
    def tokenizer(self):
        tokenizer = Tokenizer.from_file(str(MODELS / "tokenizer.json"))
        tokenizer.no_truncation()
        tokenizer.no_padding()
        return tokenizer

    @cached_property
    def session(self):
        return ort.InferenceSession(
            str(MODELS / "model_quantized.onnx"), providers=["CPUExecutionProvider"]
        )

    def chunks(self, text, size=240, overlap=48):
        offsets = self.tokenizer.encode(text, add_special_tokens=False).offsets
        for start in range(0, len(offsets), size - overlap):
            window = offsets[start:start + size]
            chunk = text[window[0][0]:window[-1][1]].strip()
            if chunk:
                yield chunk
            if start + size >= len(offsets):
                break

    def encode(self, texts, role):
        tokens = self.tokenizer.encode_batch([f"{role}: {t}" for t in texts])
        length = max(map(len, tokens))
        if length > 512:
            raise ValueError("Превышен лимит E5 в 512 токенов")
        for item in tokens:
            item.pad(length, pad_id=self.tokenizer.token_to_id("<pad>"))
        mask = np.array([t.attention_mask for t in tokens], dtype=np.int64)
        inputs = {"input_ids": np.array([t.ids for t in tokens], dtype=np.int64),
                  "attention_mask": mask, "token_type_ids": np.zeros_like(mask)}
        hidden = self.session.run(None, {i.name: inputs[i.name] for i in self.session.get_inputs()})[0]
        # Усредняем только реальные токены, затем нормируем для косинусного поиска.
        vectors = (hidden * mask[..., None].astype(np.float32)).sum(1) / mask.sum(1, keepdims=True)
        return (vectors / np.linalg.norm(vectors, axis=1, keepdims=True)).astype(np.float32)

    def build(self, source, index, force_ocr=False):
        rows = []
        for path, number, mode, text in pages(source, force_ocr):
            rows.extend(dict(path=path, page=number, mode=mode, text=chunk)
                        for chunk in self.chunks(text))
        if not rows:
            raise ValueError("Нет читаемого текста в PDF или изображениях")
        vectors = np.vstack([
            self.encode([row["text"] for row in rows[i:i+8]], "passage")
            for i in range(0, len(rows), 8)
        ])
        index = Path(index)
        index.parent.mkdir(parents=True, exist_ok=True)
        tmp = index.with_suffix(index.suffix + ".tmp")
        with tmp.open("wb") as stream:
            np.savez_compressed(stream, model=MODEL, vectors=vectors,
                                rows=json.dumps(rows, ensure_ascii=False))
        tmp.replace(index)
        return len(rows)

    def search(self, index, question, k=5, method="dpr"):
        if not question.strip() or k < 1:
            raise ValueError("Нужны непустой запрос и положительное k")
        if method not in {"dpr", "bm25", "hybrid"}:
            raise ValueError(f"Неизвестный метод поиска — {method}")
        with np.load(index, allow_pickle=False) as data:
            rows = json.loads(data["rows"].item())
            if method in {"bm25", "hybrid"}:
                lexical_scores = bm25_scores([row["text"] for row in rows], question)
                candidates = np.flatnonzero(lexical_scores > 0)
                lexical_rank = candidates[np.argsort(-lexical_scores[candidates], kind="stable")]
            if method in {"dpr", "hybrid"}:
                if data["model"].item() != MODEL:
                    raise ValueError("Индекс создан другой моделью, пересоберите его")
                dense_scores = data["vectors"] @ self.encode([question.strip()], "query")[0]
                dense_rank = np.argsort(-dense_scores)
        if method == "bm25":
            scores, ranked = lexical_scores, lexical_rank
        elif method == "dpr":
            scores, ranked = dense_scores, dense_rank
        else:
            # Reciprocal Rank Fusion использует позиции в выдаче каждого метода.
            scores = np.zeros(len(rows))
            for rank in (dense_rank, lexical_rank):
                scores[rank] += 1 / (60 + np.arange(1, len(rank) + 1))
            ranked = dense_rank[np.argsort(-scores[dense_rank], kind="stable")]
        return [dict(rows[i], score=float(scores[i])) for i in ranked[:k]]
