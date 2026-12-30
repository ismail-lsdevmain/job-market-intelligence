"""Small two-role model with a public, fixed vocabulary."""

from sklearn.feature_extraction.text import TfidfVectorizer

from .baselines import examples, models

ROLES = ("Data Analyst", "Data Scientist")
TERMS = """
analytics dashboards dashboard reports reporting metrics excel tableau powerbi
sql queries stakeholders visualization business insights sales revenue kpi
forecasting experiments statistics statistical modeling models machine learning
python pandas numpy pytorch tensorflow algorithms regression classification
prediction predictive training deployment pipelines research optimization
""".split()


def fit_browser(jobs):
    rows = [(text, label) for _, _, text, label in examples(jobs) if label in ROLES]
    vectorizer = TfidfVectorizer(vocabulary=TERMS)
    analyze = vectorizer.build_analyzer()
    vocabulary = set(TERMS)
    usable = [(text, role) for text, role in rows if vocabulary.intersection(analyze(text))]
    if len({role for _, role in usable}) < 2:
        return None
    texts, labels = zip(*usable)
    pipeline = models()["logistic"]
    pipeline.set_params(tfidfvectorizer=vectorizer)
    return pipeline.fit(texts, labels)


def export_browser(jobs):
    pipeline = fit_browser(jobs)
    if pipeline is None:
        return None
    vectorizer, classifier = pipeline[0], pipeline[-1]
    return {
        "roles": classifier.classes_.tolist(),
        "bias": float(classifier.intercept_[0]),
        "terms": {
            word: [round(float(idf), 10), round(float(weight), 10)]
            for word, idf, weight in zip(
                vectorizer.get_feature_names_out(), vectorizer.idf_, classifier.coef_[0],
                strict=True,
            )
        },
    }
