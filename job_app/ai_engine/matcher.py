"""
ai_engine/matcher.py — TF-IDF + Cosine Similarity job matcher.

How it works:
  1. Combine each job's title + skills + description into one text blob.
  2. Stack the resume text + all job blobs into a single list.
  3. TF-IDF vectorises every document.
  4. Cosine similarity measures how "close" the resume is to each job.
  5. Return top-N jobs sorted by descending score.
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Built-in fallback stopwords — works 100% offline without NLTK
_BUILTIN_STOPWORDS = {
    "i","me","my","we","our","you","your","he","she","it","they","them",
    "what","which","who","this","that","these","those","am","is","are",
    "was","were","be","been","being","have","has","had","do","does","did",
    "will","would","could","should","may","might","shall","can","need",
    "a","an","the","and","but","or","nor","so","yet","both","either",
    "not","no","nor","as","at","by","for","from","in","into","of","off",
    "on","out","over","per","to","up","via","with","about","above","after",
    "before","between","during","through","than","then","there","here",
    "when","where","while","how","all","each","few","more","most","other",
    "some","such","own","same","than","too","very","just","because","if",
}

# Try to use NLTK if installed (richer stopword list), else fall back
try:
    import nltk
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords", quiet=True)
    from nltk.corpus import stopwords as _nltk_sw
    STOP_WORDS = set(_nltk_sw.words("english"))
except Exception:
    STOP_WORDS = _BUILTIN_STOPWORDS


def _clean(text: str) -> str:
    """Lowercase, strip punctuation, remove stop-words."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)   # remove punctuation
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
    return " ".join(tokens)


def recommend(resume_text: str, jobs: list, top_n: int = 5) -> list:
    """
    Match a resume against a list of job dicts and return top-N matches.

    Args:
        resume_text : Raw text extracted from the PDF resume.
        jobs        : List of dicts with keys: id, title, company, skills, description, ...
        top_n       : How many matches to return.

    Returns:
        List of dicts — each job dict plus a 'score' key (0–100 int).
    """
    if not resume_text or not jobs:
        return []

    # Build one text blob per job
    job_docs = [
        _clean(f"{j['title']} {j['skills']} {j['description']}")
        for j in jobs
    ]
    resume_doc = _clean(resume_text)

    # TF-IDF vectorise: index 0 = resume, 1..N = jobs
    corpus = [resume_doc] + job_docs
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(corpus)

    # Cosine similarity of resume vs every job
    scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    # Pair each score with its job and sort descending
    ranked = sorted(
        [(score, job) for score, job in zip(scores, jobs)],
        key=lambda x: x[0],
        reverse=True
    )

    # Return top-N with score converted to 0–100 int
    results = []
    for score, job in ranked[:top_n]:
        entry = dict(job)               # copy so we don't mutate the original
        entry["score"] = int(score * 100)
        results.append(entry)

    return results
