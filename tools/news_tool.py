import requests
from config import NEWS_API_KEY, USER_NAME

_BASE = "https://newsapi.org/v2"


def _headlines(params: dict) -> str:
    if not NEWS_API_KEY:
        return f"NewsAPI key not set, {USER_NAME}. Please add NEWS_API_KEY to .env."
    try:
        params["apiKey"] = NEWS_API_KEY
        params["pageSize"] = 5
        r = requests.get(f"{_BASE}/top-headlines", params=params, timeout=8)
        arts = r.json().get("articles", [])
        if not arts:
            return f"No headlines found, {USER_NAME}."
        lines = []
        for i, a in enumerate(arts, 1):
            lines.append(f"{i}. {a['title']} — {a.get('source', {}).get('name', '')}")
        return "\n".join(lines)
    except Exception as e:
        return f"Could not fetch news, {USER_NAME}. {e}"


def get_top_news(category: str = "general") -> str:
    result = _headlines({"category": category, "language": "en"})
    return f"Top {category} news, {USER_NAME}:\n\n{result}"


def get_news_by_topic(topic: str) -> str:
    if not NEWS_API_KEY:
        return f"NewsAPI key not set, {USER_NAME}."
    try:
        r = requests.get(
            f"{_BASE}/everything",
            params={
                "q": topic, "sortBy": "publishedAt",
                "pageSize": 5, "language": "en",
                "apiKey": NEWS_API_KEY,
            },
            timeout=8
        )
        arts = r.json().get("articles", [])
        if not arts:
            return f"No articles found about '{topic}', {USER_NAME}."
        lines = [f"Latest on '{topic}', {USER_NAME}:\n"]
        for i, a in enumerate(arts, 1):
            lines.append(f"{i}. {a['title']} — {a.get('source', {}).get('name', '')}")
        return "\n".join(lines)
    except Exception as e:
        return f"Could not fetch topic news, {USER_NAME}. {e}"


def get_pakistan_news() -> str:
    result = _headlines({"country": "pk"})
    return f"Top Pakistan news, {USER_NAME}:\n\n{result}"
