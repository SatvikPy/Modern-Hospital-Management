"""Pure NumPy/SciPy TF-IDF vectorizer compatible with scikit-learn Pipelines."""

from __future__ import annotations

import re
from collections import Counter

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.base import BaseEstimator, TransformerMixin


class SymptomTfidfVectorizer(BaseEstimator, TransformerMixin):
    """Unigram + bigram TF-IDF vectorizer implemented with NumPy and SciPy sparse matrices."""

    def __init__(self, ngram_range: tuple[int, int] = (1, 2), sublinear_tf: bool = True):
        self.ngram_range = ngram_range
        self.sublinear_tf = sublinear_tf
        self.vocabulary_: dict[str, int] = {}
        self.idf_: np.ndarray | None = None

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _ngrams(self, text: str) -> list[str]:
        tokens = self._tokenize(text)
        min_n, max_n = self.ngram_range
        grams: list[str] = []
        for n in range(min_n, max_n + 1):
            if n == 1:
                grams.extend(tokens)
            else:
                grams.extend(" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1))
        return grams

    def fit(self, raw_documents, y=None):
        df_counts: Counter[str] = Counter()
        n_docs = len(raw_documents)
        for doc in raw_documents:
            unique_terms = set(self._ngrams(doc))
            df_counts.update(unique_terms)

        terms = sorted(df_counts.keys())
        self.vocabulary_ = {term: idx for idx, term in enumerate(terms)}
        df = np.array([df_counts[t] for t in terms], dtype=np.float64)
        # Smooth IDF matching scikit-learn defaults
        self.idf_ = np.log((1.0 + n_docs) / (1.0 + df)) + 1.0
        return self

    def transform(self, raw_documents):
        rows: list[int] = []
        cols: list[int] = []
        data: list[float] = []

        for row_idx, doc in enumerate(raw_documents):
            counts = Counter(self._ngrams(doc))
            for term, count in counts.items():
                col_idx = self.vocabulary_.get(term)
                if col_idx is not None:
                    tf = 1.0 + np.log(count) if self.sublinear_tf and count > 0 else float(count)
                    rows.append(row_idx)
                    cols.append(col_idx)
                    data.append(float(tf * self.idf_[col_idx]))

        mat = csr_matrix(
            (data, (rows, cols)),
            shape=(len(raw_documents), len(self.vocabulary_)),
            dtype=np.float64,
        )
        # L2 row normalization
        norms = np.sqrt(mat.multiply(mat).sum(axis=1)).A1
        norms[norms == 0.0] = 1.0
        inv_norms = csr_matrix(np.diag(1.0 / norms))
        return inv_norms @ mat
