
import nltk
import re
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Load English stopwords
stop_words = set(stopwords.words("english"))


def preprocess_text(text):
    """
    Cleans and preprocesses text using NLTK.
    """

    # Convert text to lowercase
    text = text.lower()

    # Remove punctuation and special characters
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)

    # Tokenize text into individual words
    tokens = word_tokenize(text)

    # Remove common English stopwords
    filtered_words = [
        word for word in tokens
        if word not in stop_words
    ]

    return " ".join(filtered_words)


# Test the preprocessing function
if __name__ == "__main__":
    sample = "How can I find the best action movies?"

    result = preprocess_text(sample)

    print("Original Text:", sample)
    print("Preprocessed Text:", result)
