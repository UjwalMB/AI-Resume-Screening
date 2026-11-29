import os
import re
import spacy
import nltk

# Configure local nltk_data search path
_WORKSPACE_NLTK_DATA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "nltk_data"
)
if os.path.exists(_WORKSPACE_NLTK_DATA) and _WORKSPACE_NLTK_DATA not in nltk.data.path:
    nltk.data.path.insert(0, _WORKSPACE_NLTK_DATA)

# Standard English stopwords fallback
_FALLBACK_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
    "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both",
    "but", "by", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't",
    "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't",
    "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
    "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm",
    "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more",
    "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or",
    "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
    "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's",
    "the", "their", "theirs", "them", "themselves", "then", "there", "there's", "these", "they",
    "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too", "under",
    "until", "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't",
    "what", "what's", "when", "when's", "where", "where's", "which", "while", "who", "who's", "whom",
    "why", "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've",
    "your", "yours", "yourself", "yourselves"
}

try:
    from nltk.corpus import stopwords
    _nltk_stopwords = set(stopwords.words("english"))
except Exception:
    _nltk_stopwords = _FALLBACK_STOPWORDS

if not _nltk_stopwords:
    _nltk_stopwords = _FALLBACK_STOPWORDS

# =========================================================
# LOAD SPACY MODEL
# =========================================================

nlp = spacy.load("en_core_web_sm")


# =========================================================
# REMOVE EMAIL
# =========================================================

def remove_email(text):

    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

    return re.sub(
        pattern,
        "[EMAIL]",
        text
    )


# =========================================================
# REMOVE PHONE
# =========================================================

def remove_phone(text):

    pattern = r'(\+91[\s-]?)?[6-9]\d{9}'

    return re.sub(
        pattern,
        "[PHONE]",
        text
    )


# =========================================================
# REMOVE NAME / LOCATION
# =========================================================

def remove_names_and_locations(text):

    # -----------------------------------------------------
    # Protect technical skills before spaCy
    # -----------------------------------------------------

    protected_terms = [
        "Python",
        "JavaScript",
        "Java",
        "C",
        "C++",
        "SQL",
        "MySQL",
        "PostgreSQL",
        "MongoDB",
        "React",
        "ReactJS",
        "HTML",
        "CSS",
        "FastAPI",
        "Django",
        "Flask",
        "Node.js",
        "Express",
        "Git",
        "GitHub",
        "Docker",
        "Kubernetes",
        "AWS",
        "NLP",
        "Machine Learning",
        "Deep Learning",
        "SBERT",
        "NumPy",
        "Pandas",
        "TensorFlow",
        "PyTorch",
        "VS Code"
    ]

    placeholders = {}

    for index, term in enumerate(protected_terms):

        placeholder = f"__TECH_{index}__"

        pattern = r'\b' + re.escape(term) + r'\b'

        if re.search(pattern, text, flags=re.IGNORECASE):

            placeholders[placeholder] = term

            text = re.sub(
                pattern,
                placeholder,
                text,
                flags=re.IGNORECASE
            )

    # -----------------------------------------------------
    # Name phrases
    # -----------------------------------------------------

    text = re.sub(
        r'(?i)(\bmy name is\s+)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        r'\1[NAME]',
        text
    )

    text = re.sub(
        r'(?i)(\bi am\s+)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        r'\1[NAME]',
        text
    )

    text = re.sub(
        r'(?i)(\bthis is\s+)([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        r'\1[NAME]',
        text
    )

    # -----------------------------------------------------
    # spaCy entity detection
    # -----------------------------------------------------

    doc = nlp(text)

    cleaned_text = text

    for entity in reversed(doc.ents):

        if entity.label_ in ["PERSON", "GPE", "LOC"]:

            entity_text = entity.text.strip()

            # Never replace protected technical placeholders
            if "TECH_" in entity_text:
                continue

            # Avoid replacing very short technical words
            if entity_text.lower() in [
                "c",
                "java",
                "sql",
                "git",
                "react",
                "html",
                "css",
                "python"
            ]:
                continue

            replacement = (
                "[NAME]"
                if entity.label_ == "PERSON"
                else "[LOCATION]"
            )

            cleaned_text = (
                cleaned_text[:entity.start_char]
                + replacement
                + cleaned_text[entity.end_char:]
            )

    # -----------------------------------------------------
    # Restore technical skills
    # -----------------------------------------------------

    for placeholder, original in placeholders.items():

        cleaned_text = cleaned_text.replace(
            placeholder,
            original
        )

    return cleaned_text


# =========================================================
# COMPLETE PREPROCESSING
# =========================================================

def preprocess_text(text):

    text = remove_email(text)

    text = remove_phone(text)

    text = remove_names_and_locations(text)

    return text


# =========================================================
# NLTK TOKENIZATION AND STOPWORDS
# =========================================================

def tokenize_words_nltk(text):
    """
    Tokenize text into words using NLTK word_tokenize.
    """
    try:
        return nltk.word_tokenize(text)
    except Exception:
        return text.split()


def remove_stopwords_nltk(text):
    """
    Remove English stopwords using NLTK stopwords corpus.
    """
    if not _nltk_stopwords:
        return text

    words = tokenize_words_nltk(text)
    filtered = [w for w in words if w.lower() not in _nltk_stopwords]
    return " ".join(filtered)


# =========================================================
# SPLIT SENTENCES (DUAL NLP: NLTK + SPACY FALLBACK)
# =========================================================

def split_into_sentences(text):
    """
    Split text into clean grammatical sentences using NLTK sent_tokenize
    with spaCy sentence segmentation as a fallback.
    """
    try:
        raw_sentences = nltk.sent_tokenize(text)
        sentences = [s.strip() for s in raw_sentences if s.strip()]
        if sentences:
            return sentences
    except Exception:
        pass

    doc = nlp(text)

    sentences = []

    for sentence in doc.sents:

        clean_sentence = sentence.text.strip()

        if clean_sentence:

            sentences.append(
                clean_sentence
            )

    return sentences


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    text = """
    My name is Ujwal.
    Email: ujwal@gmail.com
    Phone: +91 9876543210.

    I am a Computer Science Engineering student.

    Skills:
    Python,
    JavaScript,
    React,
    HTML,
    CSS,
    Git,
    MySQL,
    SBERT
    """

    print("----- ORIGINAL TEXT -----")
    print(text)

    cleaned_text = preprocess_text(text)

    print("\n----- CLEAN TEXT -----")
    print(cleaned_text)

    print("\n----- SENTENCES -----")

    sentences = split_into_sentences(
        cleaned_text
    )

    for i, sentence in enumerate(
        sentences,
        start=1
    ):

        print(
            f"{i}. {sentence}"
        )