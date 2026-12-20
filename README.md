
# Movie Buddy 🎬

Movie Buddy is an AI-powered movie and TV show companion developed as part of the CodeAlpha Artificial Intelligence Internship.

## Features

- Search for movies and TV shows.
- Explore movie and TV show information.
- View cast, creators, genres, ratings and overviews.
- Explore TV seasons and episode information.
- Ask movie-related questions through a conversational chatbot.
- FAQ chatbot using Natural Language Processing.
- Text preprocessing using NLTK.
- TF-IDF vectorization and cosine similarity for FAQ matching.
- Gemini API integration for broader conversational responses.
- TMDB API integration for movie and TV show information.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- NLTK
- Scikit-learn
- TF-IDF
- Cosine Similarity
- Google Gemini API
- TMDB API

## Project Structure

```text
MovieBuddy/
├── data/
│   └── faqs.csv
├── movie_buddy_server/
│   ├── server.py
│   ├── gemini_service.py
│   └── tmdb_service.py
├── movie_buddy_ui/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── chatbot.py
├── preprocess.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project folder:

```bash
cd CodeAlpha_MovieBuddy
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Download the required NLTK resources:

```bash
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt_tab')"
```

## API Configuration

Create a `.env` file in the project root directory.

Add your own API credentials:

```text
GEMINI_API_KEY=your_gemini_api_key
TMDB_API_KEY=your_tmdb_api_key
```

Never upload your `.env` file or expose API credentials publicly.

## Run the Application

From the project root directory, run:

```bash
python movie_buddy_server/server.py
```

Open the application in your browser:

http://127.0.0.1:5000

## FAQ Chatbot Workflow

1. User enters a question.
2. NLTK preprocesses the question.
3. TF-IDF converts the text into numerical vectors.
4. Cosine similarity compares the question against stored FAQs.
5. The best matching FAQ answer is returned if confidence requirements are met.
6. Unmatched questions are passed to the Gemini conversational component.

## APIs

- TMDB API: Movie and TV show information.
- Google Gemini API: Conversational responses.

## Project Information

Developed as part of the CodeAlpha Artificial Intelligence Internship.