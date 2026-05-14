import os
import datetime
from flask import Flask, render_template, request, flash
from dotenv import load_dotenv
from reddit_client import fetch_user_comments

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "super-secret-key")

@app.template_filter('datetimeformat')
def datetimeformat(value):
    try:
        dt = datetime.datetime.utcfromtimestamp(int(value))
        return dt.strftime('%Y-%m-%d %H:%M UTC')
    except Exception:
        return value

@app.route("/", methods=["GET", "POST"])
def index():
    analytics = None
    comments = []
    stats = {}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        keyword = request.form.get("keyword", "").strip()

        days_back = int(request.form.get("days_back", 3))
        max_comments = int(request.form.get("max_comments", 400))

        if not username:
            flash("Please enter a Reddit username.", "error")
        else:
            normalized_username = username.replace("u/", "").replace("/u/", "").strip()
            comments, error = fetch_user_comments(normalized_username, limit=max_comments)
            if error:
                flash(error, "error")
            else:
                window_comments = filter_comments_by_days(comments, days_back, keyword)
                stats = build_comment_stats(window_comments, keyword)
                analytics = {
                    "username": normalized_username,
                    "keyword": keyword,
                    "days_back": days_back,
                    "max_comments": max_comments,
                    "total_comments": len(window_comments),
                    "total_upvotes": stats["total_score"],
                    "keyword_count": stats["keyword_count"],
                    "keyword_score": stats["keyword_score"],
                    "today_count": stats["today_count"],
                    "last_2_days_count": stats["last_2_days_count"],
                    "last_3_days_count": stats["last_3_days_count"],
                    "last_7_days_count": stats["last_7_days_count"],
                    "comment_days": stats["comment_days"],
                }
                comments = stats["comments"]

    return render_template("index.html", analytics=analytics, comments=comments, stats=stats)


def filter_comments_by_days(comments, days_back, keyword):
    today = datetime.datetime.utcnow().date()
    if days_back < 1:
        days_back = 1
    window = today - datetime.timedelta(days=days_back - 1)
    filtered = []

    for comment in comments:
        created_date = datetime.datetime.utcfromtimestamp(comment["created_utc"]).date()
        if created_date >= window:
            if keyword and keyword.lower() in comment.get("body", "").lower():
                comment["hit"] = True
            else:
                comment["hit"] = False
            filtered.append(comment)

    return filtered


def build_comment_stats(comments, keyword):
    today = datetime.datetime.utcnow().date()
    total_score = 0
    keyword_count = 0
    keyword_score = 0
    comment_days = {}
    today_count = 0
    last_2_days_count = 0
    last_3_days_count = 0
    last_7_days_count = 0

    for comment in comments:
        score = comment.get("score", 0)
        total_score += score
        created_date = datetime.datetime.utcfromtimestamp(comment["created_utc"]).date()
        day_diff = (today - created_date).days
        comment_days[str(created_date)] = comment_days.get(str(created_date), 0) + 1

        if day_diff == 0:
            today_count += 1
        if 0 <= day_diff < 2:
            last_2_days_count += 1
        if 0 <= day_diff < 3:
            last_3_days_count += 1
        if 0 <= day_diff < 7:
            last_7_days_count += 1

        if keyword and keyword.lower() in comment.get("body", "").lower():
            keyword_count += 1
            keyword_score += score

    return {
        "total_score": total_score,
        "keyword_count": keyword_count,
        "keyword_score": keyword_score,
        "today_count": today_count,
        "last_2_days_count": last_2_days_count,
        "last_3_days_count": last_3_days_count,
        "last_7_days_count": last_7_days_count,
        "comment_days": dict(sorted(comment_days.items(), reverse=True)),
        "comments": comments,
    }

if __name__ == "__main__":
    app.run(debug=True)
