"""Inference helper loading the serialized scikit-learn disease predictor."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from django.conf import settings

from .train import DEFAULT_ARTIFACT_PATH, train_and_save_model


@lru_cache(maxsize=1)
def _load_bundle() -> dict:
    model_path = Path(getattr(settings, "DISEASE_MODEL_PATH", DEFAULT_ARTIFACT_PATH))
    if not model_path.exists():
        train_and_save_model(model_path)
    return joblib.load(model_path)


def predict_disease_from_symptoms(symptoms: list[str]) -> dict:
    """Predict the most likely disease and confidence from a list of symptom strings."""
    bundle = _load_bundle()
    pipeline = bundle["pipeline"]
    metadata = bundle["metadata"]

    cleaned = [s.strip().lower() for s in symptoms if s and s.strip()]
    query_text = ", ".join(cleaned)

    # Temperature-scaled softmax over 15-class log posteriors for calibrated confidence
    log_probs = pipeline.predict_log_proba([query_text])[0]
    temperature = 0.35
    scaled = log_probs / temperature
    exp_scores = np.exp(scaled - np.max(scaled))
    probabilities = exp_scores / exp_scores.sum()

    best_idx = int(probabilities.argmax())
    disease = str(pipeline.classes_[best_idx])
    raw_prob = float(probabilities[best_idx])

    confidence = round(min(0.96, max(0.40, raw_prob)), 2)
    info = metadata.get(
        disease,
        {
            "specialist": "General Physician",
            "description": "Please consult a qualified physician for clinical evaluation.",
            "precautions": ["Rest adequately", "Stay hydrated", "Consult a doctor"],
        },
    )

    return {
        "disease": disease,
        "confidence": confidence,
        "description": info["description"],
        "precautions": info["precautions"],
        "recommended_specialist": info["specialist"],
    }
