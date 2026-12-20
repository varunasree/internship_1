
import pandas as pd
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from preprocess import preprocess_text


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
FAQ_FILE = PROJECT_ROOT / "data" / "faqs.csv"

SIMILARITY_THRESHOLD = 0.42
MINIMUM_SCORE_GAP = 0.08

FALLBACK_MESSAGE = (
    "Sorry, I couldn't find a relevant answer. "
    "Try asking another movie-related question."
)


# --------------------------------------------------
# LOAD FAQ DATASET
# --------------------------------------------------

if not FAQ_FILE.exists():
    raise FileNotFoundError(f"FAQ dataset not found: {FAQ_FILE}")

faqs = pd.read_csv(FAQ_FILE)

required_columns = {"question", "answer"}

if not required_columns.issubset(faqs.columns):
    raise ValueError(
        "faqs.csv must contain 'question' and 'answer' columns."
    )

faqs = faqs.dropna(
    subset=["question", "answer"]
).reset_index(drop=True)

questions = faqs["question"].astype(str).tolist()
answers = faqs["answer"].astype(str).tolist()


# --------------------------------------------------
# ALTERNATIVE QUESTION PHRASINGS
# --------------------------------------------------

QUESTION_ALIASES = {
    "What is Movie Buddy?": [
        "Tell me about Movie Buddy",
        "What does Movie Buddy do",
        "What is this application",
        "What is this chatbot",
    ],

    "What movies and TV shows are available?": [
        "What type of content can I explore",
        "Which movies and shows does Movie Buddy support",
        "What entertainment content is available",
    ],

    "How can I search for a movie or TV show?": [
        "How do I find a movie",
        "How can I look up a film",
        "How do I search for a television show",
        "Where can I enter a title",
    ],

    "Can I search for movies from any year?": [
        "Can I find old movies",
        "Can I search for recent releases",
        "Are movies from all years supported",
        "Can I filter movies by release year",
    ],

    "What movie details can I find?": [
        "Can I see a movie's cast and director",
        "Where can I find a film's runtime",
        "Can I view movie ratings and genres",
        "What information is available about a movie",
    ],

    "Can I explore TV show details?": [
        "Can I see information about television series",
        "Can I view TV show cast and creators",
        "Can I explore seasons of a show",
    ],

    "Can I view episode information?": [
        "Can I see individual episode details",
        "Can I view episode summaries and ratings",
        "Where can I find season episode information",
        "Can I check an episode's air date",
    ],

    "Can I save movies?": [
        "Can I add movies to my watchlist",
        "How do I save a film for later",
        "Can I favourite a movie",
        "Where are my saved titles",
    ],

    "How can I find action movies?": [
        "Show me action films",
        "How do I discover action movies",
        "Can I browse movies by genre",
    ],

    "What is NLP?": [
        "Define natural language processing",
        "What does NLP mean",
        "Explain natural language processing",
    ],

    "How does the FAQ chatbot work?": [
        "How does Movie Buddy understand my questions",
        "How does the chatbot find answers",
        "How does the FAQ system work",
        "How are user questions matched",
        "How does the system identify the correct FAQ",
    ],

    "What is TF-IDF?": [
        "What does TF IDF mean",
        "Explain term frequency inverse document frequency",
        "How does TF-IDF represent text",
    ],

    "What is cosine similarity?": [
        "Explain cosine similarity",
        "How does the chatbot compare questions",
        "How is text similarity calculated",
    ],

    "Why does the chatbot preprocess text?": [
        "Why is text cleaning important",
        "Why do we tokenize questions",
        "What is the purpose of preprocessing",
        "Why remove stopwords",
    ],

    "What happens when the chatbot cannot understand a question?": [
        "What if Movie Buddy does not know an answer",
        "What happens when no FAQ matches",
        "What does the chatbot do with unknown questions",
        "How does the chatbot handle unmatched questions",
    ],

    "Does Movie Buddy use artificial intelligence?": [
        "Is Movie Buddy AI powered",
        "What artificial intelligence technologies are used",
        "Does this project use Gemini",
        "Which AI technologies power Movie Buddy",
    ],
}


# --------------------------------------------------
# NORMALISE COMMON WORDS AND PHRASES
# --------------------------------------------------

PHRASE_REPLACEMENTS = {
    r"\blook up\b": "search",
    r"\blook for\b": "search",
    r"\bfind\b": "search",
    r"\bfilm\b": "movie",
    r"\bfilms\b": "movies",
    r"\bpicture\b": "movie",
    r"\bpictures\b": "movies",
    r"\bseries\b": "tv show",
    r"\btelevision show\b": "tv show",
    r"\btelevision series\b": "tv show",
    r"\bepisodes\b": "episode",
    r"\bdetails\b": "information",
    r"\bexplain\b": "describe",
    r"\bmeaning of\b": "definition of",
    r"\btf idf\b": "tfidf",
}


def normalise_text(text):
    """Normalise common alternative words and preprocess text."""

    text = str(text).lower()

    for pattern, replacement in PHRASE_REPLACEMENTS.items():
        text = re.sub(pattern, replacement, text)

    return preprocess_text(text)


# --------------------------------------------------
# PREPARE FAQ QUESTIONS AND ALIASES
# --------------------------------------------------

training_questions = []
training_answers = []
training_faq_indices = []

for index, question in enumerate(questions):

    variations = [question]
    variations.extend(QUESTION_ALIASES.get(question, []))

    for variation in variations:

        processed = normalise_text(variation)

        if processed:
            training_questions.append(processed)
            training_answers.append(answers[index])
            training_faq_indices.append(index)


# --------------------------------------------------
# TF-IDF VECTORIZATION
# --------------------------------------------------

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    sublinear_tf=True
)

faq_vectors = vectorizer.fit_transform(training_questions)


# --------------------------------------------------
# FIND BEST FAQ MATCH
# --------------------------------------------------

def get_faq_match(user_question):
    """
    Returns an FAQ answer only when the similarity
    and confidence-gap requirements are satisfied.
    """

    if not str(user_question).strip():
        return None

    processed_input = normalise_text(user_question)

    if not processed_input:
        return None

    input_vector = vectorizer.transform([processed_input])

    similarities = cosine_similarity(
        input_vector,
        faq_vectors
    )[0]

    # Keep the highest score for each original FAQ.
    best_scores = {}

    for position, score in enumerate(similarities):

        faq_index = training_faq_indices[position]

        if (
            faq_index not in best_scores
            or score > best_scores[faq_index]
        ):
            best_scores[faq_index] = float(score)

    ranked_matches = sorted(
        best_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    if not ranked_matches:
        return None

    best_index, best_score = ranked_matches[0]

    second_score = (
        ranked_matches[1][1]
        if len(ranked_matches) > 1
        else 0.0
    )

    score_gap = best_score - second_score

    print(
        f"[FAQ match: {questions[best_index]} | "
        f"Best score: {best_score:.3f} | "
        f"Second score: {second_score:.3f}]"
    )

    # Reject weak matches.
    if best_score < SIMILARITY_THRESHOLD:
        print("[FAQ RESULT: REJECTED - LOW CONFIDENCE]")
        return None

    # Reject ambiguous matches.
    if (
        len(ranked_matches) > 1
        and score_gap < MINIMUM_SCORE_GAP
    ):
        print("[FAQ RESULT: REJECTED - AMBIGUOUS MATCH]")
        return None

    print("[FAQ RESULT: ACCEPTED]")

    return {
        "question": questions[best_index],
        "answer": answers[best_index],
        "score": best_score,
        "score_gap": score_gap
    }


# --------------------------------------------------
# FAQ ANSWER FUNCTION
# --------------------------------------------------

def get_answer(user_question):

    if not str(user_question).strip():
        return "Please enter a question so I can help you."

    match = get_faq_match(user_question)

    if match is None:
        return FALLBACK_MESSAGE

    return match["answer"]


# --------------------------------------------------
# TEST THE CHATBOT
# --------------------------------------------------

if __name__ == "__main__":

    print("Welcome to Movie Buddy!")
    print("Ask me anything about movies.")
    print("Type 'exit' to stop.")

    while True:

        user_input = input("\nYou: ")

        if user_input.lower().strip() == "exit":
            print("Movie Buddy: Goodbye! Happy movie watching!")
            break

        response = get_answer(user_input)

        print("Movie Buddy:", response)
