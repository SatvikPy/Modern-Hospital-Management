"""Clinical recommendation, report parsing, and chatbot services."""

from __future__ import annotations

import logging
import re

from django.conf import settings

from apps.doctors.models import Doctor
from .ml.dataset import DISEASE_METADATA

logger = logging.getLogger(__name__)

SPECIALIST_MAP: dict[str, list[str]] = {
    "Cardiologist": ["Heart Disease", "Hypertension", "Arrhythmia", "Coronary Artery Disease"],
    "Neurologist": ["Migraine", "Epilepsy", "Stroke", "Parkinson's Disease"],
    "Pulmonologist": ["Asthma", "Pneumonia", "COPD", "COVID-19"],
    "Endocrinologist": ["Diabetes", "Thyroid", "Hypothyroidism", "Hormonal Imbalances"],
    "Gastroenterologist": ["Gastroenteritis", "IBS", "GERD", "Acid Reflux", "Liver Disease"],
    "Rheumatologist": ["Arthritis", "Lupus", "Fibromyalgia", "Gout"],
    "Dermatologist": ["Eczema", "Psoriasis", "Acne", "Skin Infections"],
    "Orthopedic": ["Bone Fractures", "Joint Pain", "Spine Disorders", "Sports Injuries"],
    "Ophthalmologist": ["Eye Infections", "Glaucoma", "Cataracts", "Vision Problems"],
    "Hematologist": ["Anemia", "Blood Disorders", "Leukemia"],
    "Oncologist": ["Cancer", "Tumor", "Lymphoma"],
    "Infectious Disease Specialist": ["Malaria", "Tuberculosis", "HIV"],
    "General Physician": ["Common Cold", "Influenza", "Dengue", "Urinary Tract Infection", "General Checkup"],
}

LAB_PATTERNS = [
    {"pattern": r"hemoglobin[:\s]+(\d+\.?\d*)", "name": "Hemoglobin", "normal": "12-17 g/dL", "low": 12.0, "high": 17.0, "unit": "g/dL"},
    {"pattern": r"(?:fasting\s+)?glucose[:\s]+(\d+\.?\d*)", "name": "Blood Glucose", "normal": "70-100 mg/dL", "low": 70.0, "high": 100.0, "unit": "mg/dL"},
    {"pattern": r"(?:hba1c|glycated\s+hemoglobin)[:\s]+(\d+\.?\d*)", "name": "HbA1c", "normal": "<5.7 %", "low": 0.0, "high": 5.7, "unit": "%"},
    {"pattern": r"(?:total\s+)?cholesterol[:\s]+(\d+\.?\d*)", "name": "Cholesterol", "normal": "<200 mg/dL", "low": 0.0, "high": 200.0, "unit": "mg/dL"},
    {"pattern": r"ldl[:\s]+(\d+\.?\d*)", "name": "LDL Cholesterol", "normal": "<100 mg/dL", "low": 0.0, "high": 100.0, "unit": "mg/dL"},
    {"pattern": r"hdl[:\s]+(\d+\.?\d*)", "name": "HDL Cholesterol", "normal": ">=40 mg/dL", "low": 40.0, "high": 200.0, "unit": "mg/dL"},
    {"pattern": r"creatinine[:\s]+(\d+\.?\d*)", "name": "Creatinine", "normal": "0.6-1.2 mg/dL", "low": 0.6, "high": 1.2, "unit": "mg/dL"},
    {"pattern": r"wbc[:\s]+(\d[\d,]*\.?\d*)", "name": "WBC Count", "normal": "4500-11000 /µL", "low": 4500.0, "high": 11000.0, "unit": "/µL"},
    {"pattern": r"rbc[:\s]+(\d+\.?\d*)", "name": "RBC Count", "normal": "4.5-5.5 million/µL", "low": 4.5, "high": 5.5, "unit": "million/µL"},
    {"pattern": r"platelet[s]?[:\s]+(\d[\d,]*\.?\d*)", "name": "Platelet Count", "normal": "150000-400000 /µL", "low": 150000.0, "high": 400000.0, "unit": "/µL"},
    {"pattern": r"sodium[:\s]+(\d+\.?\d*)", "name": "Sodium", "normal": "136-145 mEq/L", "low": 136.0, "high": 145.0, "unit": "mEq/L"},
    {"pattern": r"potassium[:\s]+(\d+\.?\d*)", "name": "Potassium", "normal": "3.5-5.0 mEq/L", "low": 3.5, "high": 5.0, "unit": "mEq/L"},
]


def recommend_doctor_for_disease(disease: str) -> tuple[str, str, list[Doctor]]:
    disease_lower = disease.lower()
    specialist = "General Physician"
    reasoning = (
        "A General Physician can evaluate your condition and refer you to a "
        "specialist if needed."
    )

    matched = False
    for disease_name, info in DISEASE_METADATA.items():
        if disease_name.lower() in disease_lower or disease_lower in disease_name.lower():
            specialist = info["specialist"]
            reasoning = (
                f"Based on the assessment of {disease_name}, a {specialist} "
                "is the most appropriate specialist for your care."
            )
            matched = True
            break

    if not matched:
        for spec, diseases in SPECIALIST_MAP.items():
            if any(d.lower() in disease_lower or disease_lower in d.lower() for d in diseases):
                specialist = spec
                reasoning = (
                    f"{spec}s specialize in managing {disease} and related "
                    "conditions with targeted diagnostics and treatment."
                )
                break

    doctors = list(
        Doctor.objects.select_related("user")
        .filter(specialization__icontains=specialist)[:5]
    )
    return specialist, reasoning, doctors


def analyze_medical_report_text(report_text: str, report_type: str | None = None) -> dict:
    abnormal_values: list[dict] = []
    recommendations: list[str] = []
    urgency_level = "low"
    text_lower = report_text.lower()

    for rule in LAB_PATTERNS:
        match = re.search(rule["pattern"], report_text, flags=re.IGNORECASE)
        if not match:
            continue
        raw_num = match.group(1).replace(",", "")
        try:
            value = float(raw_num)
        except ValueError:
            continue

        status = "normal"
        if value < rule["low"]:
            status = "low"
        elif value > rule["high"]:
            status = "high"

        if status != "normal":
            abnormal_values.append(
                {
                    "parameter": rule["name"],
                    "value": f"{value:g} {rule['unit']}",
                    "normal_range": rule["normal"],
                    "status": status,
                }
            )
            urgency_level = "medium"

    urgent_keywords = ["critical", "severe", "emergency", "immediate", "malignant", "cancer", "ischemia"]
    warning_keywords = ["elevated", "high", "low", "abnormal", "concerning", "borderline", "obstruction"]

    if any(k in text_lower for k in urgent_keywords):
        urgency_level = "high"
        recommendations.extend(
            [
                "Seek prompt medical evaluation",
                "Contact your treating physician immediately",
            ]
        )
    elif abnormal_values or any(k in text_lower for k in warning_keywords):
        if urgency_level != "high":
            urgency_level = "medium"
        recommendations.extend(
            [
                "Schedule a follow-up appointment with your doctor",
                "Monitor symptoms and report any worsening",
            ]
        )
    else:
        recommendations.extend(
            [
                "Results appear within standard reference ranges",
                "Continue routine preventive check-ups",
            ]
        )

    if abnormal_values:
        recommendations.append(
            f"{len(abnormal_values)} parameter(s) fall outside normal reference ranges"
        )
    recommendations.extend(
        [
            "Share this report with your physician",
            "Do not start or adjust medications without medical guidance",
        ]
    )

    summary_parts = []
    if report_type:
        summary_parts.append(f"Report Type: {report_type}.")
    summary_parts.append(f"Analysis detected {len(abnormal_values)} abnormal parameter(s).")
    if urgency_level == "high":
        summary_parts.append("Urgent physician review is recommended.")
    elif urgency_level == "medium":
        summary_parts.append("Some findings warrant follow-up monitoring with your doctor.")
    else:
        summary_parts.append("Overall findings appear within acceptable ranges.")

    return {
        "summary": " ".join(summary_parts),
        "abnormal_values": abnormal_values,
        "recommendations": recommendations,
        "urgency_level": urgency_level,
    }


def generate_chatbot_reply(message: str, conversation_history: list[dict] | None = None) -> dict:
    api_key = getattr(settings, "ANTHROPIC_API_KEY", "")
    if api_key:
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=api_key)
            history = conversation_history or []
            messages = [
                {"role": item["role"], "content": item["content"]}
                for item in history
                if item.get("role") in ("user", "assistant") and item.get("content")
            ]
            messages.append({"role": "user", "content": message})

            system_prompt = (
                "You are a knowledgeable medical AI assistant for a hospital management system. "
                "Provide clear, empathetic, general health education about symptoms, preventive care, "
                "hospital workflows, and when to seek urgent medical care. Always remind users that you "
                "provide general information only—not a medical diagnosis or prescription."
            )
            resp = client.messages.create(
                model=getattr(settings, "ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
                max_tokens=1024,
                system=system_prompt,
                messages=messages,
            )
            text_blocks = [b.text for b in resp.content if getattr(b, "type", "") == "text"]
            if text_blocks:
                return {
                    "response": "\n".join(text_blocks),
                    "sources": ["Medical knowledge base", "WHO clinical guidance"],
                }
        except Exception as exc:  # pragma: no cover - graceful degradation
            logger.warning("Anthropic chatbot call failed, using fallback: %s", exc)

    msg = message.lower()
    if any(k in msg for k in ("chest pain", "heart attack", "can't breathe", "unconscious")):
        reply = (
            "IMPORTANT: Sudden chest pain, shortness of breath, or radiating arm/jaw pain can be a "
            "medical emergency. Please call emergency services (911/112) immediately rather than waiting."
        )
    elif "fever" in msg or "temperature" in msg:
        reply = (
            "Fever (above 38°C / 100.4°F) commonly indicates an infection. Rest, stay hydrated, and "
            "seek medical attention if fever exceeds 39.5°C, lasts over 3 days, or includes severe symptoms. "
            "Note: This is general information only—please consult a doctor for diagnosis."
        )
    elif "headache" in msg or "migraine" in msg:
        reply = (
            "Headaches can stem from tension, dehydration, or migraines. Rest in a quiet dark room and "
            "hydrate well. Consult a doctor if headaches are sudden/severe or involve vision changes."
        )
    elif "diabetes" in msg or "blood sugar" in msg:
        reply = (
            "Diabetes management combines regular blood glucose monitoring, balanced low-glycemic meals, "
            "physical activity, and prescribed medication. Classic symptoms include frequent urination, "
            "increased thirst, and fatigue. Follow up regularly with an endocrinologist."
        )
    elif "hypertension" in msg or "blood pressure" in msg:
        reply = (
            "Hypertension (high blood pressure) often has no early symptoms, which is why regular checks "
            "matter. Limiting sodium, managing stress, regular exercise, and prescribed medication help keep "
            "blood pressure controlled."
        )
    elif "covid" in msg or "coronavirus" in msg:
        reply = (
            "Common COVID-19 symptoms include fever, cough, fatigue, and loss of taste or smell. Isolate, "
            "get tested, and seek urgent care if breathing becomes difficult."
        )
    elif "appointment" in msg or "book" in msg:
        reply = (
            "You can schedule an appointment from the Appointments section: select a specialist, choose a "
            "date and time, and describe your reason for visiting."
        )
    elif "stress" in msg or "sleep" in msg or "anxiety" in msg:
        reply = (
            "Managing stress involves consistent sleep routines, moderate exercise, mindfulness or deep "
            "breathing, and limiting caffeine late in the day. Speak with a healthcare provider if stress "
            "persists or disrupts daily life."
        )
    else:
        reply = (
            "I can share general health guidance on symptoms, preventive habits, or hospital workflows. "
            "For personalized diagnosis or treatment, please book an appointment with one of our doctors."
        )

    return {"response": reply, "sources": ["MediCore Clinical Knowledge Base"]}
