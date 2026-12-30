"""Rebuild the demonstration from deterministic synthetic records."""
from pathlib import Path
import sqlite3
import json
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
rng = np.random.default_rng(2027)
n = 5000
pick = lambda values: rng.choice(values, n)
dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(365, size=n), unit="D")
df = pd.DataFrame({"id": np.arange(1, n+1), "month": dates.strftime("%Y-%m"),
                   "event_date": dates.strftime("%Y-%m-%d")})

cities = {"Mumbai":(19.08,72.88),"Pune":(18.52,73.86),"Nashik":(20.0,73.78),"Nagpur":(21.15,79.09)}
df["area"] = pick(list(cities))
df["lat"] = df.area.map(lambda x:cities[x][0])
df["lon"] = df.area.map(lambda x:cities[x][1])
df["weather"] = pick(["Clear","Rain","Fog"])
df["road"] = pick(["Highway","Urban","Rural"])
df["hour"] = rng.integers(0,24,n)
df["period"] = pd.cut(df.hour,[-1,5,11,17,23],labels=["00-05","06-11","12-17","18-23"])
risk = .08 + .12*(df.road=="Highway") + .09*(df.weather!="Clear") + .06*(df.hour<6)
df["severity"] = np.where(rng.random(n)<risk, pick(["Serious","Serious","Fatal"]), "Minor")

# Inject repeat exports and inconsistent whitespace to exercise cleaning.
raw = pd.concat([df, df.iloc[:25]], ignore_index=True)
raw.loc[:99, "area"] = " " + raw.loc[:99, "area"] + " "
raw.to_csv(root / "raw.csv", index=False)
clean = pd.read_csv(root / "raw.csv").drop_duplicates()
clean["area"] = clean.area.str.strip()
clean = clean.drop_duplicates("id")
assert len(clean) == n and clean.id.is_unique and clean.area.str.len().min() > 0
assert pd.to_datetime(clean.event_date).dt.strftime("%Y-%m").equals(clean.month)
assert clean.hour.between(0,23).all() and clean.lat.between(-90,90).all()
clean.to_csv(root / "facts.csv", index=False)
with sqlite3.connect(":memory:") as db:
    clean.to_sql("facts", db, index=False)
    for i, query in enumerate((root / "analysis.sql").read_text().strip().rstrip(";").split(";"), 1):
        result = pd.read_sql_query(query, db)
        assert not result.empty
        result.to_csv(root / f"summary_{i}.csv", index=False)
        print(result.head().to_string(index=False))
page = (root / "template.html").read_text(encoding="utf8")
(root / "dashboard.html").write_text(page.replace("/*DATA*/[]", clean.to_json(orient="records")), encoding="utf8")
