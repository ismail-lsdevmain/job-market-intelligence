"""Compare classifiers on descriptions from held-out employers."""

from collections import Counter

from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict

from .baselines import examples, models


def grouped_folds(labels, groups):
    if len(set(groups)) < 3 or len(set(labels)) < 2:
        raise ValueError("Evaluation needs at least three employers and two roles")
    folds = list(GroupKFold(n_splits=3).split(labels, labels, groups))
    for train, _ in folds:
        if {labels[i] for i in train} != set(labels):
            raise ValueError("A training fold lacks a role. Collect more employers per role")
    return folds


def evaluate(jobs):
    rows = sorted(examples(jobs))
    unique = {}
    for _, slug, text, label in rows:
        if slug:
            unique.setdefault(text.lower(), (slug.casefold(), text, label))
    groups = [row[0] for row in unique.values()]
    texts = [row[1] for row in unique.values()]
    labels = [row[2] for row in unique.values()]
    folds = grouped_folds(labels, groups)
    scores = {}
    for name, model in models().items():
        predictions = cross_val_predict(model, texts, labels, cv=folds)
        scores[name] = {
            "accuracy": accuracy_score(labels, predictions),
            "macro_f1": f1_score(labels, predictions, average="macro"),
        }
    return {
        "excluded": len(jobs) - len(labels),
        "employers": len(set(groups)),
        "roles": dict(Counter(labels)),
        "scores": scores,
        "leader": max(scores, key=lambda name: scores[name]["macro_f1"]),
    }
