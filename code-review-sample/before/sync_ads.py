import requests
import sqlite3

API_KEY = "demo-key-not-real"
DB = "ads.db"


def get_stats(date):
    r = requests.get("https://ads.example.com/v1/stats?date=" + date + "&key=" + API_KEY)
    return r.json()["data"]


def save(rows):
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS stats (date, campaign, spend, revenue)")
    for row in rows:
        try:
            conn.execute(
                f"INSERT INTO stats VALUES ('{row['date']}', '{row['campaign']}', {row['spend']}, {row['revenue']})"
            )
        except:
            pass
    conn.commit()


def report(campaign):
    conn = sqlite3.connect(DB)
    rows = conn.execute(f"SELECT spend, revenue FROM stats WHERE campaign = '{campaign}'").fetchall()
    total = 0
    for spend, revenue in rows:
        total += revenue / spend
    return total / len(rows)


def run(date):
    save(get_stats(date))
