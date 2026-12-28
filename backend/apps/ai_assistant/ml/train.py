"""Train and serialize the scikit-learn symptom-to-disease classifier."""

from __future__ import annotations

from pathlib import Path

import joblib
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline

from .dataset import DISEASE_METADATA, build_training_corpus
from .vectorizer import SymptomTfidfVectorizer

DEFAULT_ARTIFACT_PATH = (
    Path(__file__).resolve().parent.parent / "models_artifacts" / "disease_model.joblib"
)


def train_and_save_model(artifact_path: Path | None = None) -> dict:
    """Train TF-IDF + ComplementNB scikit-learn pipeline and persist joblib bundle."""
    target_path = Path(artifact_path or DEFAULT_ARTIFACT_PATH)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    texts, labels = build_training_corpus(samples_per_disease=60, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, stratify=labels, random_state=42
    )

    pipeline = Pipeline(
        steps=[
            ("tfidf", SymptomTfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("clf", ComplementNB(alpha=0.2)),
        ]
    )
    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    metrics = {
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "macro_f1": round(float(f1_score(y_test, preds, average="macro")), 4),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "classes": len(pipeline.classes_),
    }

    # Refit on full corpus for inference artifact
    pipeline.fit(texts, labels)

    bundle = {
        "pipeline": pipeline,
        "metadata": DISEASE_METADATA,
        "metrics": metrics,
    }
    joblib.dump(bundle, target_path)
    return metrics


if __name__ == "__main__":
    result = train_and_save_model()
    print(f"Trained disease prediction model: {result}")
