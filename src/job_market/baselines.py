"""Fit role baselines using weak labels from listing titles."""

import re
from collections import Counter

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

ROLES = {
    "Data Analyst": r"data analysts?",
    "Data Scientist": r"data scientists?",
    "ML Engineer": r"(?:machine learning|ml) engineers?",
    "Frontend Developer": r"front[ -]?end (?:developers?|engineers?)",
    "Full-Stack Developer": r"full[ -]?stack (?:developers?|engineers?)",
}
PATTERNS = {role: re.compile(rf"\b{rule}\b", re.I) for role, rule in ROLES.items()}


def features(description):
    for pattern in PATTERNS.values():
        description = pattern.sub(" ", description)
    return " ".join(description.split())


def examples(jobs):
    """Keep GUID and employer alongside each cleaned description for later splits."""
    for job in jobs:
        labels = [role for role, pattern in PATTERNS.items() if pattern.search(job["title"])]
        text = features(job["description"])
        if len(labels) == 1 and re.search(r"\w\w", text):
            yield job["guid"], job["company_slug"], text, labels[0]


def models():
    return {
        "majority": DummyClassifier(strategy="most_frequent"),
        "naive_bayes": make_pipeline(TfidfVectorizer(), MultinomialNB()),
        "logistic": make_pipeline(
            TfidfVectorizer(), LogisticRegression(class_weight="balanced", max_iter=2000)
        ),
    }


def predict(jobs, description):
    query = features(description)
    if not re.search(r"\w\w", query):
        raise ValueError("Provide description words beyond the role name")
    rows = list(examples(jobs))
    texts = [row[2] for row in rows]
    labels = [row[3] for row in rows]
    counts = Counter(labels)
    if len(counts) < 2:
        raise ValueError("Need descriptions for at least two supported roles")
    predictions = {}
    for name, model in models().items():
        model.fit(texts, labels)
        predictions[name] = str(model.predict([query])[0])
    return {"training_counts": dict(counts), "predictions": predictions}
