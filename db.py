"""
db.py – MariaDB Highscore-Speicherung
"""
import mysql.connector   # pip install mysql-connector-python

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",         # ← anpassen
    "password": "deinPasswort", # ← anpassen
    "database": "hillclimb",
}

def save_highscore(score: int, coins: int, distance: float):
    try:
        con = mysql.connector.connect(**DB_CONFIG)
        cur = con.cursor()
        cur.execute(
            "INSERT INTO highscores (score, coins, distance) VALUES (%s, %s, %s)",
            (score, coins, round(distance, 1))
        )
        con.commit()
        print(f"[DB] Highscore gespeichert: {score} Punkte")
    except Exception as e:
        print(f"[DB] Fehler: {e}")
    finally:
        try:
            cur.close()
            con.close()
        except Exception:
            pass

def get_top10():
    try:
        con = mysql.connector.connect(**DB_CONFIG)
        cur = con.cursor()
        cur.execute(
            "SELECT score, coins, distance, played_at "
            "FROM highscores ORDER BY score DESC LIMIT 10"
        )
        return cur.fetchall()
    except Exception as e:
        print(f"[DB] Fehler: {e}")
        return []
    finally:
        try:
            cur.close()
            con.close()
        except Exception:
            pass






        