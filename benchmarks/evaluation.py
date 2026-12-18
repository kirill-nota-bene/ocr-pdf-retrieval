"""Общий протокол оценки выдачи."""
import json
from pathlib import Path

import numpy as np

from retrieval.ocr_dpr import Retriever

METHODS = {"BM25": "bm25", "DPR (E5)": "dpr", "BM25 + DPR": "hybrid"}


def evaluate(index, questions_by_group, filename, page_count):
    with np.load(index, allow_pickle=False) as data:
        rows = json.loads(data["rows"].item())
    if {row["page"] for row in rows} != set(range(1, page_count + 1)) or {
        Path(row["path"]).name for row in rows
    } != {filename}:
        raise ValueError(f"Для сравнения нужен индекс data/documents/{filename}, страниц — {page_count}")

    engine = Retriever()
    details = []
    for group, questions in questions_by_group.items():
        for question, expected, answer in questions:
            results = {
                name: [hit["page"] for hit in engine.search(index, question, 3, method)]
                for name, method in METHODS.items()
            }
            details.append((group, question, expected, answer, results))
    return details


def report(details, questions_by_group, title):
    lines = [
        "# Сравнение BM25, DPR и гибридного поиска",
        "",
        f"Один PDF «{title}», один OCR-индекс и одинаковые вопросы.",
        "Hit@1 засчитывает любую страницу с нужным фактом на первом месте.",
        "All@3 засчитывает вопрос, если первые три фрагмента покрывают все нужные страницы.",
        "Эталонные ответы поясняют разметку страниц. Метрики оценивают поиск источников.",
        "",
        "| Метод | Hit@1 | All@3 | " + " | ".join(f"{group} All@3" for group in questions_by_group) + " |",
        "|---|---:|---:|" + "---:|" * len(questions_by_group),
    ]
    for name in METHODS:
        hit = sum(bool(found[name]) and found[name][0] in expected
                  for _, _, expected, _, found in details)
        full = sum(expected.issubset(found[name]) for _, _, expected, _, found in details)
        groups = []
        for group, questions in questions_by_group.items():
            count = sum(expected.issubset(found[name]) for kind, _, expected, _, found in details
                        if kind == group)
            groups.append(f"{count}/{len(questions)}")
        lines.append(f"| {name} | {hit}/{len(details)} | {full}/{len(details)} | {' | '.join(groups)} |")

    for group in questions_by_group:
        lines.extend(["", f"## {group}", "",
                      "| Вопрос | Эталонный ответ | Нужные страницы | BM25 | DPR | BM25 + DPR |",
                      "|---|---|---|---|---|---|"])
        for kind, question, expected, answer, found in details:
            if kind != group:
                continue
            pages = ", ".join(map(str, sorted(expected)))
            rankings = [" → ".join(map(str, found[name])) or "—" for name in METHODS]
            lines.append(f"| {question} | {answer} | {pages} | {' | '.join(rankings)} |")
    return "\n".join(lines) + "\n"
