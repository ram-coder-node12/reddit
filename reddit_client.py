import requests

HEADERS = {
    "User-Agent": "RunableRedditAnalytics/1.0 (by u/RunableAI)",
}


def fetch_user_comments(username, limit=400):
    url = f"https://www.reddit.com/user/{username}/comments.json"
    comments = []
    after = None
    remaining = limit

    try:
        while remaining > 0:
            page_limit = min(100, remaining)
            params = {"limit": page_limit}
            if after:
                params["after"] = after

            response = requests.get(url, headers=HEADERS, params=params, timeout=12)
            if response.status_code == 404:
                return [], "Reddit user not found. Check the username."
            if response.status_code != 200:
                return [], f"Reddit returned status {response.status_code}. Try again later."

            data = response.json()
            items = data.get("data", {}).get("children", [])
            if not items:
                break

            for item in items:
                comment_data = item.get("data", {})
                comments.append({
                    "id": comment_data.get("id"),
                    "subreddit": comment_data.get("subreddit"),
                    "body": comment_data.get("body"),
                    "score": comment_data.get("score", 0),
                    "created_utc": comment_data.get("created_utc", 0),
                    "permalink": f"https://www.reddit.com{comment_data.get('permalink', '')}",
                    "link_title": comment_data.get("link_title", ""),
                })

            after = data.get("data", {}).get("after")
            if not after:
                break

            remaining -= len(items)

        return comments, None
    except requests.RequestException as exc:
        return [], f"Unable to connect to Reddit: {exc}"
