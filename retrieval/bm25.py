"""Лексическое ранжирование фрагментов по BM25."""
import math
import re
import unicodedata
from collections import Counter, defaultdict

import numpy as np
import snowballstemmer

WORDS = re.compile(r"[^\W_]+")
RUSSIAN = re.compile(r"[а-я]+")
ENGLISH = re.compile(r"[a-z]+")


def bm25_scores(texts, question, k1=1.5, b=0.75):
    russian = snowballstemmer.stemmer("russian")
    english = snowballstemmer.stemmer("english")

    def tokenize(text):
        normalized = unicodedata.normalize("NFKC", text).casefold().replace("ё", "е")
        for word in WORDS.findall(normalized):
            if RUSSIAN.fullmatch(word):
                yield russian.stemWord(word)
            elif ENGLISH.fullmatch(word):
                yield english.stemWord(word)
            else:
                yield word

    query = set(tokenize(question))
    scores = np.zeros(len(texts))
    if not query or not texts:
        return scores

    postings = defaultdict(list)
    lengths = np.zeros(len(texts))
    for i, text in enumerate(texts):
        tokens = list(tokenize(text))
        lengths[i] = len(tokens)
        for term, frequency in Counter(tokens).items():
            if term in query:
                postings[term].append((i, frequency))

    if not postings:
        return scores
    normalization = k1 * (1 - b + b * lengths / lengths.mean())
    for matches in postings.values():
        df = len(matches)
        idf = math.log1p((len(texts) - df + 0.5) / (df + 0.5))
        for i, frequency in matches:
            scores[i] += idf * frequency * (k1 + 1) / (frequency + normalization[i])
    return scores
