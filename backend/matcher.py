import re
import csv
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from spacy.matcher import PhraseMatcher

nlp = spacy.load("en_core_web_sm")

def load_skills_from_csv(filepath="skills.csv"):
    """Loads the free, open-source skills database (hundreds of entries
    across many industries) from a local CSV file - no API, no cost."""
    skills = set()
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            for cell in row:
                cell = cell.strip()
                if cell:
                    skills.add(cell.lower())
    return skills

SKILLS_DATABASE = load_skills_from_csv()

# Build a spaCy PhraseMatcher once at startup for fast, accurate matching
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(skill) for skill in SKILLS_DATABASE]
matcher.add("SKILLS", patterns)

def clean_text(text):
    text = text.lower()
    text = text.replace("'", "")
    text = re.sub(r"[^a-z0-9\s\.\+\#/&-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def calculate_match_score(resume_text, job_description):
    cleaned_resume = clean_text(resume_text)
    cleaned_jd = clean_text(job_description)

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform([cleaned_resume, cleaned_jd])

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    score = round(similarity * 100, 1)

    return score

def extract_skills(text):
    doc = nlp(text.lower())
    matches = matcher(doc)
    found_skills = set()
    for match_id, start, end in matches:
        span = doc[start:end]
        found_skills.add(span.text)
    return found_skills

def find_missing_keywords(resume_text, job_description, top_n=15):
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    missing = sorted(jd_skills - resume_skills)
    return missing[:top_n]
