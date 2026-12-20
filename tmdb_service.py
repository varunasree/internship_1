
import sys
from pathlib import Path

# Allow this file to access the existing tmdb_api.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tmdb_api


# --------------------------------------------------
# SEARCH MOVIES AND TV SHOWS
# --------------------------------------------------

def search_titles(query, media_type="all", year=None):

    if not isinstance(query, str) or not query.strip():
        return []

    if media_type not in ["all", "movie", "tv"]:
        raise ValueError("Media type must be all, movie, or tv.")

    params = {
        "query": query.strip(),
        "include_adult": False
    }

    data = tmdb_api.make_request("search/multi", params)

    if not data:
        return []

    results = []

    for item in data.get("results", []):

        item_type = item.get("media_type")

        if item_type not in ["movie", "tv"]:
            continue

        if item.get("original_language") != "en":
            continue

        if media_type != "all" and item_type != media_type:
            continue

        release_date = (
            item.get("release_date")
            if item_type == "movie"
            else item.get("first_air_date")
        )

        if year:
            if not release_date or not release_date.startswith(str(year)):
                continue

        results.append({
            "id": item.get("id"),
            "media_type": item_type,
            "title": item.get("title") or item.get("name"),
            "overview": item.get("overview"),
            "release_date": release_date,
            "poster_path": item.get("poster_path"),
            "backdrop_path": item.get("backdrop_path"),
            "vote_average": item.get("vote_average"),
            "vote_count": item.get("vote_count"),
            "genre_ids": item.get("genre_ids", [])
        })

    return results


# --------------------------------------------------
# MOVIE / TV SHOW DETAILS
# --------------------------------------------------

def get_title_details(media_type, media_id):

    if media_type not in ["movie", "tv"]:
        raise ValueError("Media type must be movie or tv.")

    details = tmdb_api.get_details(media_type, media_id)

    if not details:
        return None

    credits = tmdb_api.get_credits(media_type, media_id)

    return {
        "details": details,
        "credits": credits or {}
    }


# --------------------------------------------------
# TV SEASON DETAILS
# --------------------------------------------------

def get_tv_season(tv_id, season_number):

    return tmdb_api.get_season_details(
        tv_id,
        season_number
    )


# --------------------------------------------------
# TV EPISODE DETAILS AND CREDITS
# --------------------------------------------------

def get_tv_episode(tv_id, season_number, episode_number):

    details = tmdb_api.get_episode_details(
        tv_id,
        season_number,
        episode_number
    )

    if not details:
        return None

    credits = tmdb_api.get_episode_credits(
        tv_id,
        season_number,
        episode_number
    )

    return {
        "details": details,
        "credits": credits or {}
    }
