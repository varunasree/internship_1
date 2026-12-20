
from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path
import uuid
import sys

# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SERVER_FOLDER = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(SERVER_FOLDER) not in sys.path:
    sys.path.insert(0, str(SERVER_FOLDER))

UI_FOLDER = PROJECT_ROOT / "movie_buddy_ui"

# --------------------------------------------------
# IMPORT FAQ CHATBOT
# --------------------------------------------------

from chatbot import get_faq_match

# --------------------------------------------------
# IMPORT GEMINI SERVICE
# --------------------------------------------------

from gemini_service import (
    create_chat_session,
    get_gemini_response
)

# --------------------------------------------------
# IMPORT TMDB SERVICE
# --------------------------------------------------

from tmdb_service import (
    search_titles,
    get_title_details,
    get_tv_season,
    get_tv_episode
)

# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

chat_sessions = {}


# --------------------------------------------------
# FRONTEND
# --------------------------------------------------

@app.route("/")
def home():
    return send_from_directory(UI_FOLDER, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(UI_FOLDER, filename)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/api/health")
def health():
    return jsonify({
        "status": "online",
        "server": "Movie Buddy Flask Backend"
    })


# --------------------------------------------------
# CREATE NEW CHAT
# --------------------------------------------------

@app.route("/api/new-chat", methods=["POST"])
def new_chat():
    try:
        session_id = str(uuid.uuid4())
        chat_sessions[session_id] = create_chat_session()

        return jsonify({
            "status": "success",
            "session_id": session_id,
            "message": "New Movie Buddy conversation created!"
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# CHAT WITH MOVIE BUDDY
# FAQ FIRST, GEMINI SECOND
# --------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    session_id = data.get("session_id")
    message = data.get("message", "")

    if not session_id or session_id not in chat_sessions:
        return jsonify({
            "status": "error",
            "message": "Invalid session. Please start a new chat."
        }), 400

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "status": "error",
            "message": "Please enter a message."
        }), 400

    try:

        faq_match = get_faq_match(message)

        if faq_match is not None:

            reply = faq_match["answer"]
            response_source = "faq"

            print(
                f"[CHAT RESPONSE: FAQ | "
                f"Matched: {faq_match['question']}]"
            )

        else:

            reply = get_gemini_response(
                chat_sessions[session_id],
                message
            )

            response_source = "gemini"

            print("[CHAT RESPONSE: GEMINI]")

        return jsonify({
            "status": "success",
            "reply": reply,
            "source": response_source
        })

    except Exception as e:

        print(f"[CHAT ERROR]: {e}")

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# SEARCH MOVIES AND TV SHOWS
# --------------------------------------------------

@app.route("/api/search", methods=["GET"])
def search():

    query = request.args.get("q", "").strip()
    media_type = request.args.get("type", "all").lower()
    year = request.args.get("year", "").strip()

    if not query:
        return jsonify({
            "status": "error",
            "message": "Please enter a movie or TV show name."
        }), 400

    if media_type not in ["all", "movie", "tv"]:
        return jsonify({
            "status": "error",
            "message": "Type must be all, movie, or tv."
        }), 400

    if year and (not year.isdigit() or len(year) != 4):
        return jsonify({
            "status": "error",
            "message": "Year must be a four-digit number."
        }), 400

    try:

        results = search_titles(
            query,
            media_type,
            year or None
        )

        return jsonify({
            "status": "success",
            "count": len(results),
            "results": results
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# MOVIE / TV SHOW DETAILS
# --------------------------------------------------

@app.route("/api/title/<media_type>/<int:media_id>")
def title_details(media_type, media_id):

    if media_type not in ["movie", "tv"]:
        return jsonify({
            "status": "error",
            "message": "Type must be movie or tv."
        }), 400

    try:

        result = get_title_details(media_type, media_id)

        if not result:
            return jsonify({
                "status": "error",
                "message": "Title not found."
            }), 404

        return jsonify({
            "status": "success",
            "data": result
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# TV SEASON DETAILS
# --------------------------------------------------

@app.route("/api/tv/<int:tv_id>/season/<int:season_number>")
def tv_season(tv_id, season_number):

    try:

        result = get_tv_season(tv_id, season_number)

        if not result:
            return jsonify({
                "status": "error",
                "message": "Season not found."
            }), 404

        return jsonify({
            "status": "success",
            "data": result
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# TV EPISODE DETAILS
# --------------------------------------------------

@app.route(
    "/api/tv/<int:tv_id>/season/<int:season_number>/episode/<int:episode_number>"
)
def tv_episode(tv_id, season_number, episode_number):

    try:

        result = get_tv_episode(
            tv_id,
            season_number,
            episode_number
        )

        if not result:
            return jsonify({
                "status": "error",
                "message": "Episode not found."
            }), 404

        return jsonify({
            "status": "success",
            "data": result
        })

    except Exception as e:

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# --------------------------------------------------
# RUN SERVER
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
