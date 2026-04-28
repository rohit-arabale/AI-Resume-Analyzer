import os
import pickle
import logging
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

log = logging.getLogger(__name__)

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "career_model.pkl")
DATA_PATH  = os.path.join(BASE_DIR, "dataset", "skills_dataset.csv")

ROLE_SKILLS = {
    "Data Scientist": ["python","machine learning","statistics","pandas","numpy",
                       "data analysis","sql","visualization","scikit-learn","r"],
    "Web Developer":  ["html","css","javascript","react","node","typescript",
                       "rest api","git","responsive design","vue"],
    "AI Engineer":    ["python","deep learning","tensorflow","pytorch","nlp",
                       "computer vision","transformers","mlops","cuda","hugging face"],
    "Cloud Engineer": ["aws","docker","kubernetes","devops","linux","terraform",
                       "ci/cd","gcp","azure","ansible"],
    "Cybersecurity Analyst": ["network security","ethical hacking","cryptography","siem",
                               "penetration testing","firewall","vulnerability assessment","python","linux"],
    "Data Engineer":  ["python","sql","spark","airflow","data pipelines","kafka",
                       "hadoop","etl","aws","data warehousing"],
    "Mobile Developer": ["flutter","dart","react native","swift","kotlin","android",
                          "ios","firebase","rest api","git"],
    "DevOps Engineer": ["docker","kubernetes","ci/cd","jenkins","linux","bash",
                         "terraform","ansible","aws","monitoring"],
}


def build_training_data():
    rows = []
    try:
        df = pd.read_csv(DATA_PATH)
        rows = df.to_dict("records")
    except Exception as e:
        log.warning(f"Could not read CSV ({e}). Using built-in samples only.")

    extra = {
        "Data Scientist":       ["python statistics machine learning pandas numpy",
                                  "data analysis sql r visualization scikit-learn"],
        "Web Developer":        ["html css javascript react node git",
                                  "typescript vue responsive design rest api"],
        "AI Engineer":          ["python deep learning tensorflow nlp pytorch",
                                  "transformers hugging face computer vision mlops"],
        "Cloud Engineer":       ["aws docker kubernetes linux devops terraform",
                                  "gcp azure ci/cd ansible cloud"],
        "Cybersecurity Analyst":["network security cryptography ethical hacking",
                                  "penetration testing siem firewall vulnerability assessment"],
        "Data Engineer":        ["python sql spark airflow kafka etl",
                                  "data pipelines hadoop aws data warehousing"],
        "Mobile Developer":     ["flutter dart react native android ios firebase",
                                  "swift kotlin mobile rest api"],
        "DevOps Engineer":      ["docker kubernetes ci/cd jenkins linux bash",
                                  "terraform ansible monitoring aws"],
    }
    for role, samples in extra.items():
        for s in samples:
            rows.append({"skills": s, "role": role})
    return pd.DataFrame(rows)


def train_model():
    log.info("Training career prediction model ...")
    df = build_training_data()
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
        ("clf",   MultinomialNB(alpha=0.5)),
    ])
    pipeline.fit(df["skills"].fillna(""), df["role"])
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(pipeline, f)
    log.info(f"Model saved -> {MODEL_PATH}")
    return pipeline


def load_or_train_model():
    if os.path.exists(MODEL_PATH):
        log.info(f"Loading cached model from {MODEL_PATH}")
        try:
            with open(MODEL_PATH, "rb") as f:
                return pickle.load(f)
        except Exception as e:
            log.warning(f"Cache load failed ({e}). Retraining ...")
    return train_model()


def predict_role(pipeline, skills):
    text = " ".join(skills) if skills else "unknown"
    role       = pipeline.predict([text])[0]
    confidence = round(float(max(pipeline.predict_proba([text])[0])) * 100, 1)
    return role, confidence
