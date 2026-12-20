
const API_BASE = "http://127.0.0.1:5000";

const IMAGE_BASE = "https://image.tmdb.org/t/p/w500";
const BACKDROP_BASE = "https://image.tmdb.org/t/p/w1280";

let sessionId = null;
let currentView = "discover";
let currentTitle = null;
let currentSearchResults = [];

let watchlist = JSON.parse(localStorage.getItem("movieBuddyWatchlist") || "[]");
let favorites = JSON.parse(localStorage.getItem("movieBuddyFavorites") || "[]");


// --------------------------------------------------
// API HELPER
// --------------------------------------------------

async function apiRequest(url, options = {}) {
    const response = await fetch(`${API_BASE}${url}`, options);

    const data = await response.json();

    if (!response.ok || data.status === "error") {
        throw new Error(data.message || "Something went wrong.");
    }

    return data;
}


// --------------------------------------------------
// INITIALIZE APPLICATION
// --------------------------------------------------

document.addEventListener("DOMContentLoaded", async () => {

    setupNavigation();
    setupSearch();
    setupChat();
    setupDiscoveryFilters();

    renderSavedCollections();

    try {
        await startNewChat();
        await searchMovies("Avengers");
    } catch (error) {
        showGridMessage(
            "Unable to connect to Movie Buddy. Make sure the Flask server is running."
        );

        console.error(error);
    }

});


// --------------------------------------------------
// NAVIGATION
// --------------------------------------------------

function setupNavigation() {

    document.querySelectorAll(".nav-item[data-view]").forEach(button => {

        button.addEventListener("click", () => {
            showView(button.dataset.view);
        });

    });

    document.getElementById("open-chat").addEventListener("click", () => {
        showView("chat");
    });

    document.getElementById("discover-chat").addEventListener("click", () => {
        showView("chat");
    });

    document.querySelectorAll(".nav-item[data-genre]").forEach(button => {

        button.addEventListener("click", () => {
            searchMovies(button.dataset.genre);
        });

    });

    document.getElementById("back-button").addEventListener("click", () => {
        showView("discover");
    });

}


function showView(viewName) {

    currentView = viewName;

    document.querySelectorAll(".view").forEach(view => {
        view.classList.remove("active");
    });

    const selectedView = document.getElementById(`${viewName}-view`);

    if (selectedView) {
        selectedView.classList.add("active");
    }

    document.querySelectorAll(".nav-item[data-view]").forEach(button => {
        button.classList.toggle(
            "active",
            button.dataset.view === viewName
        );
    });

    const headings = {
        discover: "Discover your next obsession.",
        chat: "Your movie conversation starts here.",
        search: "Find your next story.",
        watchlist: "Your saved stories.",
        favorites: "Your all-time favourites.",
        details: "Explore every detail."
    };

    document.getElementById("page-heading").textContent =
        headings[viewName] || "Movie Buddy";

    if (viewName === "watchlist") {
        renderSavedCollections();
    }

    if (viewName === "favorites") {
        renderSavedCollections();
    }

}


// --------------------------------------------------
// NEW GEMINI CHAT
// --------------------------------------------------

async function startNewChat() {

    const data = await apiRequest("/api/new-chat", {
        method: "POST"
    });

    sessionId = data.session_id;

}


// --------------------------------------------------
// CHAT FUNCTIONALITY
// --------------------------------------------------

function setupChat() {

    const form = document.getElementById("chat-form");

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const input = document.getElementById("chat-input");
        const message = input.value.trim();

        if (!message) return;

        if (!sessionId) {
            addMessage(
                "Movie Buddy is still connecting. Please try again in a moment.",
                "bot"
            );
            return;
        }

        input.value = "";

        addMessage(message, "user");

        const loading = addMessage("Thinking...", "bot");

        document.getElementById("send-button").disabled = true;

        try {

            const data = await apiRequest("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    session_id: sessionId,
                    message: message
                })
            });

            loading.remove();

            addMessage(data.reply, "bot");

        } catch (error) {

            loading.remove();

            addMessage(
                "Sorry! I couldn't process that message. " + error.message,
                "bot"
            );

        } finally {

            document.getElementById("send-button").disabled = false;

        }

    });


    document.querySelectorAll(".suggestion-chip").forEach(button => {

        button.addEventListener("click", () => {

            document.getElementById("chat-input").value =
                button.textContent.trim();

            document.getElementById("chat-input").focus();

        });

    });

}


function addMessage(message, sender) {

    const container = document.getElementById("chat-messages");

    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user"
            ? "message user-message"
            : "message bot-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = sender === "user" ? "Y" : "M";

    const content = document.createElement("div");
    content.className = "message-content";

    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    content.appendChild(paragraph);

    messageElement.appendChild(avatar);
    messageElement.appendChild(content);

    container.appendChild(messageElement);

    container.scrollTop = container.scrollHeight;

    return messageElement;

}


// --------------------------------------------------
// SEARCH
// --------------------------------------------------

function setupSearch() {

    document.getElementById("search-button").addEventListener("click", () => {

        const query = document.getElementById("main-search").value.trim();

        if (query) {
            searchMovies(query);
        }

    });


    document.getElementById("main-search").addEventListener("keydown", event => {

        if (event.key === "Enter") {
            event.preventDefault();
            document.getElementById("search-button").click();
        }

    });


    document.getElementById("advanced-search-button").addEventListener("click", () => {

        const query = document.getElementById("advanced-search").value.trim();

        if (query) {
            performAdvancedSearch(query);
        }

    });


    document.getElementById("advanced-search").addEventListener("keydown", event => {

        if (event.key === "Enter") {
            event.preventDefault();
            document.getElementById("advanced-search-button").click();
        }

    });

}


async function searchMovies(query, mediaType = null, year = null) {

    showView("discover");

    showGridMessage("Searching your movie universe...");

    const type = mediaType ||
        document.getElementById("media-filter").value;

    const selectedYear = year !== null
        ? year
        : document.getElementById("year-filter").value;

    const params = new URLSearchParams({
        q: query,
        type: type
    });

    if (selectedYear) {
        params.set("year", selectedYear);
    }

    try {

        const data = await apiRequest(
            `/api/search?${params.toString()}`
        );

        currentSearchResults = data.results;

        renderMovies(data.results, "movie-grid");

        if (data.results.length === 0) {
            showGridMessage("No matching titles found. Try another search.");
        }

    } catch (error) {

        showGridMessage(error.message);

    }

}


async function performAdvancedSearch(query) {

    showView("search");

    const container = document.getElementById("search-results");

    container.innerHTML =
        '<div class="loading-state"><div class="loader"></div><p>Searching...</p></div>';

    try {

        const data = await apiRequest(
            `/api/search?q=${encodeURIComponent(query)}&type=all`
        );

        currentSearchResults = data.results;

        renderMovies(data.results, "search-results");

        if (data.results.length === 0) {
            container.innerHTML =
                '<div class="empty-state">No results found.</div>';
        }

    } catch (error) {

        container.innerHTML =
            `<div class="empty-state">${escapeHTML(error.message)}</div>`;

    }

}


// --------------------------------------------------
// DISCOVERY FILTERS
// --------------------------------------------------

function setupDiscoveryFilters() {

    document.getElementById("media-filter").addEventListener("change", () => {
        const query = document.getElementById("main-search").value.trim();

        if (query) {
            searchMovies(query);
        }
    });

    document.getElementById("year-filter").addEventListener("change", () => {
        const query = document.getElementById("main-search").value.trim();

        if (query) {
            searchMovies(query);
        }
    });

}


// --------------------------------------------------
// DISPLAY MOVIE CARDS
// --------------------------------------------------

function renderMovies(movies, containerId) {

    const container = document.getElementById(containerId);

    container.innerHTML = "";

    movies.forEach(movie => {

        const card = document.createElement("article");

        card.className = "movie-card";

        const poster = movie.poster_path
            ? `${IMAGE_BASE}${movie.poster_path}`
            : null;

        const saved = watchlist.some(item =>
            item.id === movie.id &&
            item.media_type === movie.media_type
        );

        const favorite = favorites.some(item =>
            item.id === movie.id &&
            item.media_type === movie.media_type
        );

        const wrapper = document.createElement("div");
        wrapper.className = "poster-wrapper";

        if (poster) {

            const img = document.createElement("img");
            img.src = poster;
            img.alt = movie.title || "Movie poster";
            img.loading = "lazy";

            img.onerror = () => {
                wrapper.innerHTML =
                    '<div class="poster-placeholder">Poster unavailable</div>';
            };

            wrapper.appendChild(img);

        } else {

            wrapper.innerHTML =
                '<div class="poster-placeholder">Poster unavailable</div>';

        }

        const rating = document.createElement("span");
        rating.className = "card-rating";
        rating.textContent = `★ ${Number(movie.vote_average || 0).toFixed(1)}`;

        const type = document.createElement("span");
        type.className = "card-type";
        type.textContent = movie.media_type === "tv" ? "TV SHOW" : "MOVIE";

        const actions = document.createElement("div");
        actions.className = "card-actions";

        const watchButton = document.createElement("button");
        watchButton.className = "card-action" + (saved ? " saved" : "");
        watchButton.textContent = saved ? "✓" : "+";
        watchButton.title = "Add to watchlist";

        watchButton.addEventListener("click", event => {
            event.stopPropagation();
            toggleSaved(movie, "watchlist");
            watchButton.classList.toggle("saved");
            watchButton.textContent =
                watchButton.classList.contains("saved") ? "✓" : "+";
        });

        const favoriteButton = document.createElement("button");
        favoriteButton.className =
            "card-action" + (favorite ? " saved" : "");
        favoriteButton.textContent = favorite ? "♥" : "♡";
        favoriteButton.title = "Add to favourites";

        favoriteButton.addEventListener("click", event => {
            event.stopPropagation();
            toggleSaved(movie, "favorites");
            favoriteButton.classList.toggle("saved");
            favoriteButton.textContent =
                favoriteButton.classList.contains("saved") ? "♥" : "♡";
        });

        actions.appendChild(watchButton);
        actions.appendChild(favoriteButton);

        wrapper.appendChild(rating);
        wrapper.appendChild(type);
        wrapper.appendChild(actions);

        const info = document.createElement("div");
        info.className = "movie-info";

        const title = document.createElement("h3");
        title.textContent = movie.title || "Untitled";

        const year = document.createElement("p");
        year.textContent =
            movie.release_date
                ? movie.release_date.slice(0, 4)
                : "Release date unavailable";

        info.appendChild(title);
        info.appendChild(year);

        card.appendChild(wrapper);
        card.appendChild(info);

        card.addEventListener("click", () => {
            openTitle(movie.media_type, movie.id);
        });

        container.appendChild(card);

    });

}


// --------------------------------------------------
// WATCHLIST AND FAVOURITES
// --------------------------------------------------

function toggleSaved(movie, collection) {

    const storage = collection === "watchlist"
        ? watchlist
        : favorites;

    const index = storage.findIndex(item =>
        item.id === movie.id &&
        item.media_type === movie.media_type
    );

    if (index >= 0) {
        storage.splice(index, 1);
    } else {
        storage.push(movie);
    }

    if (collection === "watchlist") {
        watchlist = storage;
        localStorage.setItem(
            "movieBuddyWatchlist",
            JSON.stringify(watchlist)
        );
    } else {
        favorites = storage;
        localStorage.setItem(
            "movieBuddyFavorites",
            JSON.stringify(favorites)
        );
    }

    renderSavedCollections();

}


function renderSavedCollections() {

    renderMovies(watchlist, "watchlist-grid");
    renderMovies(favorites, "favorites-grid");

    if (watchlist.length === 0) {
        document.getElementById("watchlist-grid").innerHTML =
            '<div class="empty-state">Your watchlist is waiting for its first story. ♡</div>';
    }

    if (favorites.length === 0) {
        document.getElementById("favorites-grid").innerHTML =
            '<div class="empty-state">Your favourite stories will live here. ♥</div>';
    }

}


// --------------------------------------------------
// TITLE DETAILS
// --------------------------------------------------

async function openTitle(mediaType, id) {

    showView("details");

    const container = document.getElementById("title-details");

    container.innerHTML =
        '<div class="loading-state"><div class="loader"></div><p>Exploring title details...</p></div>';

    try {

        const data = await apiRequest(
            `/api/title/${mediaType}/${id}`
        );

        currentTitle = {
            media_type: mediaType,
            id: id
        };

        renderTitleDetails(data.data, mediaType);

    } catch (error) {

        container.innerHTML =
            `<div class="empty-state">${escapeHTML(error.message)}</div>`;

    }

}


function renderTitleDetails(data, mediaType) {

    const details = data.details;
    const credits = data.credits || {};

    const container = document.getElementById("title-details");

    const title = details.title || details.name;

    const poster = details.poster_path
        ? `${IMAGE_BASE}${details.poster_path}`
        : "";

    const backdrop = details.backdrop_path
        ? `${BACKDROP_BASE}${details.backdrop_path}`
        : "";

    const cast = (credits.cast || [])
        .slice(0, 10)
        .map(person =>
            `${escapeHTML(person.name)} as ${escapeHTML(person.character || "Unknown")}`
        )
        .join("<br>");

    const crew = credits.crew || [];

    const directors = crew
        .filter(person =>
            person.job === "Director" ||
            person.job === "Executive Producer"
        )
        .slice(0, 5)
        .map(person => escapeHTML(person.name))
        .join(", ");

    const genres = (details.genres || [])
        .map(genre => escapeHTML(genre.name))
        .join(" · ");

    const year = (
        details.release_date ||
        details.first_air_date ||
        ""
    ).slice(0, 4);

    const isTV = mediaType === "tv";

    const saved = watchlist.some(item =>
        item.id === details.id && item.media_type === mediaType
    );

    const favorite = favorites.some(item =>
        item.id === details.id && item.media_type === mediaType
    );

    container.innerHTML = `

        ${backdrop
            ? `<img class="details-backdrop" src="${backdrop}" alt="">`
            : ""
        }

        <div class="details-main">

            ${poster
                ? `<img class="details-poster" src="${poster}" alt="${escapeHTML(title)} poster">`
                : ""
            }

            <div class="details-description">

                <p class="eyebrow">${isTV ? "TELEVISION SERIES" : "FEATURE FILM"}</p>

                <h1>${escapeHTML(title)}</h1>

                <p>
                    ${year} ·
                    ★ ${Number(details.vote_average || 0).toFixed(1)} ·
                    ${escapeHTML(details.status || "Status unavailable")}
                </p>

                <p>${genres}</p>

                <p>${escapeHTML(details.overview || "No overview available.")}</p>

                ${isTV
                    ? `<p>${details.number_of_seasons || 0} Seasons · ${details.number_of_episodes || 0} Episodes</p>`
                    : `<p>Runtime: ${details.runtime || "N/A"} minutes</p>`
                }

                <div class="details-actions">

                    <button id="detail-watchlist">
                        ${saved ? "✓ In Watchlist" : "+ Add to Watchlist"}
                    </button>

                    <button id="detail-favorite">
                        ${favorite ? "♥ Favourited" : "♡ Add to Favourites"}
                    </button>

                </div>

                <h3>Cast</h3>
                <p>${cast || "Cast information unavailable."}</p>

                ${directors
                    ? `<h3>Crew</h3><p>${directors}</p>`
                    : ""
                }

                ${isTV
                    ? `
                        <h3>Explore Seasons</h3>

                        <select class="season-select" id="season-select">
                            ${(details.seasons || [])
                                .map(season =>
                                    `<option value="${season.season_number}">
                                        ${escapeHTML(season.name)}
                                    </option>`
                                ).join("")}
                        </select>

                        <button class="primary-button" id="load-season">
                            Explore Episodes
                        </button>

                        <div id="season-details"></div>
                    `
                    : ""
                }

            </div>

        </div>
    `;


    document.getElementById("detail-watchlist").addEventListener("click", () => {
        toggleSaved(detailsToMovie(details, mediaType), "watchlist");
        renderTitleDetails(data, mediaType);
    });

    document.getElementById("detail-favorite").addEventListener("click", () => {
        toggleSaved(detailsToMovie(details, mediaType), "favorites");
        renderTitleDetails(data, mediaType);
    });


    if (isTV) {

        document.getElementById("load-season").addEventListener("click", () => {

            const seasonNumber =
                document.getElementById("season-select").value;

            loadSeason(details.id, seasonNumber);

        });

        const firstSeason = (details.seasons || [])
            .find(season => season.season_number > 0);

        if (firstSeason) {
            loadSeason(details.id, firstSeason.season_number);
        }

    }

}


function detailsToMovie(details, mediaType) {

    return {
        id: details.id,
        media_type: mediaType,
        title: details.title || details.name,
        release_date: details.release_date || details.first_air_date,
        poster_path: details.poster_path,
        backdrop_path: details.backdrop_path,
        vote_average: details.vote_average,
        overview: details.overview
    };

}


// --------------------------------------------------
// SEASON EXPLORER
// --------------------------------------------------

async function loadSeason(tvId, seasonNumber) {

    const container = document.getElementById("season-details");

    container.innerHTML =
        '<div class="loading-state"><div class="loader"></div><p>Loading episodes...</p></div>';

    try {

        const data = await apiRequest(
            `/api/tv/${tvId}/season/${seasonNumber}`
        );

        const season = data.data;

        const episodes = season.episodes || [];

        container.innerHTML = `

            <h3>${escapeHTML(season.name || "Season")}</h3>

            <p>
                ${season.air_date || "Air date unavailable"}
                · ${episodes.length} Episodes
            </p>

            <p>${escapeHTML(season.overview || "No season overview available.")}</p>

            <div class="episode-list">

                ${episodes.map(episode => `

                    <div class="episode-card">

                        <h4>
                            ${episode.episode_number}.
                            ${escapeHTML(episode.name || "Untitled episode")}
                        </h4>

                        <p>
                            ★ ${Number(episode.vote_average || 0).toFixed(1)}
                            · ${episode.runtime || "N/A"} minutes
                            · ${episode.air_date || "Date unavailable"}
                        </p>

                        <p>
                            ${escapeHTML(episode.overview || "No synopsis available.")}
                        </p>

                        <button
                            class="back-button episode-detail-button"
                            data-episode="${episode.episode_number}"
                        >
                            View episode details
                        </button>

                    </div>

                `).join("")}

            </div>

            <div id="episode-details"></div>

        `;

        container.querySelectorAll(".episode-detail-button").forEach(button => {

            button.addEventListener("click", () => {

                loadEpisode(
                    tvId,
                    seasonNumber,
                    button.dataset.episode
                );

            });

        });

    } catch (error) {

        container.innerHTML =
            `<div class="empty-state">${escapeHTML(error.message)}</div>`;

    }

}


// --------------------------------------------------
// EPISODE DETAILS
// --------------------------------------------------

async function loadEpisode(tvId, seasonNumber, episodeNumber) {

    const container = document.getElementById("episode-details");

    container.innerHTML =
        '<div class="loading-state">Loading episode information...</div>';

    try {

        const data = await apiRequest(
            `/api/tv/${tvId}/season/${seasonNumber}/episode/${episodeNumber}`
        );

        const details = data.data.details;
        const cast = data.data.credits.cast || [];

        container.innerHTML = `

            <div class="episode-card">

                <h3>${escapeHTML(details.name)}</h3>

                <p>
                    ★ ${Number(details.vote_average || 0).toFixed(1)}
                    · ${details.runtime || "N/A"} minutes
                    · ${details.air_date || "Date unavailable"}
                </p>

                <p>${escapeHTML(details.overview || "No episode summary available.")}</p>

                <h4>Episode Cast</h4>

                <p>
                    ${cast.slice(0, 15).map(person =>
                        `${escapeHTML(person.name)} as ${escapeHTML(person.character || "Unknown")}`
                    ).join("<br>")}
                </p>

            </div>

        `;

    } catch (error) {

        container.innerHTML =
            `<div class="empty-state">${escapeHTML(error.message)}</div>`;

    }

}


// --------------------------------------------------
// UTILITY FUNCTIONS
// --------------------------------------------------

function showGridMessage(message) {

    document.getElementById("movie-grid").innerHTML =
        `<div class="empty-state">${escapeHTML(message)}</div>`;

}


function escapeHTML(value) {

    return String(value).replace(/[&<>"']/g, character => ({

        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"

    })[character]);

}
