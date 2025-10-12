import sqlite3
from typing import Optional, Dict, Any, List

DB_PATH = "physage.db"

def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS submissions(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT DEFAULT (datetime('now')),
  region TEXT,
  chron_age REAL,
  weight REAL,
  height_cm REAL,
  bmi REAL,
  hr REAL,
  rr REAL,
  rmssd REAL,
  nhrv REAL,
  phys_age REAL,
  age_delta REAL
)""")
    con.commit()
    con.close()

def insert_submission(payload: Dict[str, Any]) -> int:
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""INSERT INTO submissions(region,chron_age,weight,height_cm,bmi,hr,rr,rmssd,nhrv,phys_age,age_delta)
VALUES(?,?,?,?,?,?,?,?,?,?,?)""", (
        payload.get("region"),
        payload.get("chron_age"),
        payload.get("weight"),
        payload.get("height_cm"),
        payload.get("bmi"),
        payload.get("hr"),
        payload.get("rr"),
        payload.get("rmssd"),
        payload.get("nhrv"),
        payload.get("phys_age"),
        payload.get("age_delta"),
    ))
    con.commit()
    rowid = cur.lastrowid
    con.close()
    return rowid

def export_csv(path: str = "submissions.csv") -> str:
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT * FROM submissions ORDER BY id DESC")
    rows = cur.fetchall()
    headers = [d[0] for d in cur.description]
    con.close()
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    return path