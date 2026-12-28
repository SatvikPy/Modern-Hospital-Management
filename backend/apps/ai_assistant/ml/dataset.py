"""Synthetic clinical symptom-disease training dataset and condition metadata."""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class DiseaseSpec:
    name: str
    specialist: str
    description: str
    precautions: list[str]
    symptom_groups: list[list[str]]


DISEASE_SPECS: list[DiseaseSpec] = [
    DiseaseSpec(
        name="Influenza (Flu)",
        specialist="General Physician",
        description="A contagious viral infection affecting the nose, throat, and lungs.",
        precautions=[
            "Rest adequately",
            "Stay hydrated",
            "Take antiviral medication if prescribed",
            "Avoid contact with others",
            "Wash hands frequently",
        ],
        symptom_groups=[
            ["fever", "high fever", "elevated temperature"],
            ["cough", "dry cough"],
            ["headache"],
            ["fatigue", "tiredness", "weakness"],
            ["body ache", "muscle ache", "body pain"],
            ["chills", "shivering"],
            ["sore throat", "throat pain"],
            ["runny nose", "nasal congestion"],
        ],
    ),
    DiseaseSpec(
        name="COVID-19",
        specialist="Pulmonologist",
        description="A respiratory illness caused by the SARS-CoV-2 coronavirus.",
        precautions=[
            "Isolate from others",
            "Monitor blood oxygen levels",
            "Rest and stay hydrated",
            "Seek emergency care if breathing worsens",
            "Follow local health guidelines",
        ],
        symptom_groups=[
            ["fever", "mild fever"],
            ["cough", "persistent dry cough"],
            ["fatigue"],
            ["loss of taste", "cannot taste food"],
            ["loss of smell", "anosmia", "cannot smell"],
            ["shortness of breath", "breathlessness", "difficulty breathing"],
            ["body ache", "sore throat"],
        ],
    ),
    DiseaseSpec(
        name="Diabetes",
        specialist="Endocrinologist",
        description="A chronic metabolic condition characterized by elevated blood glucose levels.",
        precautions=[
            "Monitor blood sugar regularly",
            "Follow a balanced low-glycemic diet",
            "Exercise regularly",
            "Take medications as prescribed",
            "Schedule regular eye and foot check-ups",
        ],
        symptom_groups=[
            ["frequent urination", "urinating often", "polyuria"],
            ["excessive thirst", "always thirsty", "polydipsia"],
            ["unexplained weight loss", "weight loss"],
            ["fatigue", "constant tiredness"],
            ["blurred vision", "blurry eyesight"],
            ["slow healing", "wounds heal slowly"],
            ["tingling hands", "numbness in feet"],
        ],
    ),
    DiseaseSpec(
        name="Hypertension",
        specialist="Cardiologist",
        description="Persistently elevated arterial blood pressure increasing cardiovascular strain.",
        precautions=[
            "Reduce sodium and salt intake",
            "Exercise regularly",
            "Manage daily stress",
            "Monitor blood pressure daily",
            "Take prescribed antihypertensive medication",
        ],
        symptom_groups=[
            ["headache", "morning headache"],
            ["dizziness", "lightheadedness"],
            ["chest pain", "chest discomfort"],
            ["shortness of breath"],
            ["vision problems", "blurred vision"],
            ["high blood pressure", "elevated blood pressure", "nosebleed"],
            ["palpitations", "pounding heartbeat"],
        ],
    ),
    DiseaseSpec(
        name="Pneumonia",
        specialist="Pulmonologist",
        description="An infection causing inflammation and fluid buildup in the lung air sacs.",
        precautions=[
            "Rest completely",
            "Complete the full prescribed antibiotic course",
            "Stay well hydrated",
            "Use a humidifier if advised",
            "Follow up with a pulmonologist",
        ],
        symptom_groups=[
            ["cough", "productive cough", "phlegm cough"],
            ["high fever", "fever"],
            ["chills", "shaking chills"],
            ["shortness of breath", "rapid breathing"],
            ["chest pain", "sharp chest pain when breathing"],
            ["fatigue", "sweating"],
        ],
    ),
    DiseaseSpec(
        name="Malaria",
        specialist="Infectious Disease Specialist",
        description="A mosquito-borne parasitic infection causing cyclic fevers and chills.",
        precautions=[
            "Take antimalarial drugs promptly as prescribed",
            "Use mosquito bed nets",
            "Apply insect repellent",
            "Wear long protective clothing",
            "Stay hydrated and monitor fever",
        ],
        symptom_groups=[
            ["high fever", "cyclic fever", "fever"],
            ["chills", "intense shivering"],
            ["sweating", "profuse sweating"],
            ["headache"],
            ["nausea", "vomiting"],
            ["body ache", "muscle pain"],
        ],
    ),
    DiseaseSpec(
        name="Dengue",
        specialist="General Physician",
        description="A viral mosquito-borne illness marked by high fever, severe aches, and rash.",
        precautions=[
            "Rest adequately",
            "Maintain hydration with oral fluids",
            "Use paracetamol for fever if needed",
            "Avoid aspirin and ibuprofen",
            "Monitor blood platelet counts closely",
        ],
        symptom_groups=[
            ["high fever", "fever"],
            ["severe headache", "headache"],
            ["eye pain", "pain behind eyes"],
            ["body ache", "joint pain", "breakbone pain"],
            ["rash", "skin rash"],
            ["nausea", "fatigue"],
        ],
    ),
    DiseaseSpec(
        name="Asthma",
        specialist="Pulmonologist",
        description="Chronic airway inflammation causing episodic narrowing, wheezing, and dyspnea.",
        precautions=[
            "Identify and avoid allergens or triggers",
            "Use prescribed controller inhalers",
            "Monitor peak expiratory flow",
            "Keep a rescue inhaler accessible",
            "Follow an asthma action plan",
        ],
        symptom_groups=[
            ["wheezing", "whistling breathing"],
            ["shortness of breath", "difficulty breathing"],
            ["chest tightness", "tight chest"],
            ["coughing", "nighttime cough"],
            ["breathlessness during exercise"],
        ],
    ),
    DiseaseSpec(
        name="Migraine",
        specialist="Neurologist",
        description="A neurological disorder producing throbbing unilateral headaches and sensory sensitivity.",
        precautions=[
            "Identify and avoid migraine triggers",
            "Rest in a dark, quiet room",
            "Take prescribed migraine medication early",
            "Maintain a consistent sleep schedule",
            "Stay hydrated and manage stress",
        ],
        symptom_groups=[
            ["severe headache", "throbbing headache", "one-sided headache"],
            ["light sensitivity", "photophobia"],
            ["sound sensitivity", "phonophobia"],
            ["nausea", "vomiting"],
            ["vision changes", "visual aura"],
            ["dizziness"],
        ],
    ),
    DiseaseSpec(
        name="Gastroenteritis",
        specialist="Gastroenterologist",
        description="Acute inflammation of the stomach and intestines causing GI distress.",
        precautions=[
            "Rehydrate with oral rehydration solution (ORS)",
            "Eat bland foods gradually",
            "Rest",
            "Avoid dairy, caffeine, and greasy foods",
            "Wash hands thoroughly",
        ],
        symptom_groups=[
            ["diarrhea", "watery stool"],
            ["nausea"],
            ["vomiting"],
            ["abdominal pain", "stomach cramps", "cramping"],
            ["low-grade fever", "fever"],
            ["loss of appetite", "dehydration"],
        ],
    ),
    DiseaseSpec(
        name="Arthritis",
        specialist="Rheumatologist",
        description="Inflammatory or degenerative joint condition causing pain, stiffness, and swelling.",
        precautions=[
            "Perform gentle low-impact exercise",
            "Apply warm or cold compresses",
            "Take prescribed anti-inflammatory medications",
            "Maintain a healthy weight",
            "Use joint-supportive ergonomics",
        ],
        symptom_groups=[
            ["joint pain", "aching joints"],
            ["joint swelling", "swelling"],
            ["morning stiffness", "stiffness"],
            ["reduced range of motion", "stiff joints"],
            ["redness around joint", "joint warmth"],
        ],
    ),
    DiseaseSpec(
        name="Anemia",
        specialist="Hematologist",
        description="Reduced red blood cell count or hemoglobin impairing oxygen delivery.",
        precautions=[
            "Take iron or vitamin supplements as prescribed",
            "Eat iron-rich foods (leafy greens, legumes)",
            "Identify and treat underlying causes",
            "Get follow-up CBC blood tests",
            "Avoid tea or coffee right with iron-rich meals",
        ],
        symptom_groups=[
            ["fatigue", "extreme tiredness"],
            ["weakness"],
            ["pale skin", "pallor"],
            ["shortness of breath", "breathlessness on exertion"],
            ["dizziness", "lightheadedness"],
            ["cold hands", "cold feet"],
        ],
    ),
    DiseaseSpec(
        name="Urinary Tract Infection",
        specialist="General Physician",
        description="Bacterial infection of the urinary bladder or tract.",
        precautions=[
            "Drink plenty of water",
            "Complete prescribed antibiotic therapy",
            "Do not delay urination",
            "Consult a doctor if fever or flank pain develops",
        ],
        symptom_groups=[
            ["burning urination", "painful urination", "dysuria"],
            ["frequent urination", "urinary urgency"],
            ["cloudy urine", "strong smelling urine"],
            ["lower abdominal pain", "pelvic pain"],
            ["mild fever"],
        ],
    ),
    DiseaseSpec(
        name="Hypothyroidism",
        specialist="Endocrinologist",
        description="Underactive thyroid gland producing insufficient thyroid hormones.",
        precautions=[
            "Take prescribed thyroid hormone replacement consistently",
            "Schedule periodic TSH blood tests",
            "Maintain balanced nutrition",
            "Inform your doctor before changing supplements",
        ],
        symptom_groups=[
            ["fatigue", "sluggishness"],
            ["weight gain", "unexplained weight gain"],
            ["cold intolerance", "always feeling cold"],
            ["dry skin", "hair thinning"],
            ["constipation"],
            ["depressed mood", "brain fog"],
        ],
    ),
    DiseaseSpec(
        name="GERD (Acid Reflux)",
        specialist="Gastroenterologist",
        description="Chronic backward flow of stomach acid irritating the esophageal lining.",
        precautions=[
            "Eat smaller meals and avoid lying down right after eating",
            "Limit spicy, acidic, and fatty foods",
            "Elevate the head of your bed",
            "Consult a gastroenterologist for persistent symptoms",
        ],
        symptom_groups=[
            ["heartburn", "burning chest sensation"],
            ["acid reflux", "sour taste in mouth", "regurgitation"],
            ["upper abdominal discomfort", "bloating"],
            ["difficulty swallowing", "chronic throat clearing"],
            ["chest discomfort after meals"],
        ],
    ),
]

DISEASE_METADATA = {
    spec.name: {
        "specialist": spec.specialist,
        "description": spec.description,
        "precautions": spec.precautions,
    }
    for spec in DISEASE_SPECS
}


def build_training_corpus(samples_per_disease: int = 55, seed: int = 42) -> tuple[list[str], list[str]]:
    """Generate a reproducible symptom-phrase corpus across all 15 diseases."""
    rng = random.Random(seed)
    texts: list[str] = []
    labels: list[str] = []

    for spec in DISEASE_SPECS:
        # Always include canonical full-symptom text and pairs
        canonical = [group[0] for group in spec.symptom_groups]
        texts.append(", ".join(canonical))
        labels.append(spec.name)

        for _ in range(samples_per_disease - 1):
            k = rng.randint(2, min(5, len(spec.symptom_groups)))
            chosen_groups = rng.sample(spec.symptom_groups, k)
            chosen_phrases = [rng.choice(group) for group in chosen_groups]
            rng.shuffle(chosen_phrases)
            texts.append(", ".join(chosen_phrases))
            labels.append(spec.name)

    return texts, labels
