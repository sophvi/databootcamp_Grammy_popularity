"""Clean the scraped Grammy Song of the Year data and add join keys for Billboard data.

Usage: python src/clean_grammys.py   (run src/scrape_grammys.py first)
"""
import re, unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/grammy_song_of_the_year_raw.csv"      # output of scrape_grammys.py
OUT = ROOT / "data/clean/grammy_song_of_the_year.csv"
UPCOMING = 2027   # ceremony whose nominees are announced but winner isn't yet; update as needed

df = pd.read_csv(RAW)
df["ceremony_year"] = df["ceremony_year"].astype(int)
df["won"] = df["won"].astype(int)

# Notes carried in Wikipedia's title cell -> separate column
df["note"] = ""
tie = df["song"].str.contains(r'" \(TIE\)')
df.loc[tie, "note"] = "tie"
df["song"] = df["song"].str.replace(r'" \(TIE\)', "", regex=True)
dk = df["song"].str.contains(r'" \(Darkchild Version\)')
df.loc[dk, "note"] = "Darkchild Version"
df["song"] = df["song"].str.replace(r'" \(Darkchild Version\)', "", regex=True)

# Upcoming ceremony: nominees known, winner not yet decided
pending = df["ceremony_year"] >= UPCOMING
df["won"] = df["won"].astype("Int64")
df.loc[pending, "won"] = pd.NA
df.loc[pending, "note"] = f"winner not yet announced"

# Songs are released in the year(s) before the ceremony; approximate with ceremony_year - 1
df["release_year_approx"] = df["ceremony_year"] - 1
df["n_nominees"] = df.groupby("ceremony_year")["song"].transform("size")

# Helper keys for joining to Billboard data
def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", "and")
    s = re.sub(r"\(.*?\)", "", s)          # drop parentheticals
    s = re.sub(r"[^a-z0-9 ]", "", s)
    return re.sub(r"\s+", " ", s).strip()

BANDS = {"Simon & Garfunkel", "Blood, Sweat & Tears", "Earth, Wind & Fire", "Peaches & Herb",
         "Captain & Tennille", "Mumford & Sons", "Mike + The Mechanics", "Macklemore & Ryan Lewis",
         "Dionne Warwick & Friends"}
def primary(a):
    for b in BANDS:
        if a.startswith(b):
            return b
    return re.split(r" featuring | with | \(with | and | / |, | & |: ", a, maxsplit=1)[0].strip()
df["primary_artist"] = df["artist"].map(primary)
df["song_key"] = df["song"].map(norm)
df["artist_key"] = df["primary_artist"].map(norm)

cols = ["ceremony_year", "release_year_approx", "song", "artist", "songwriters", "won",
        "n_nominees", "note", "primary_artist", "song_key", "artist_key"]
df = df[cols]
Path(OUT).parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

# Checks
print(df.shape)
print("ceremonies:", df.ceremony_year.nunique(), df.ceremony_year.min(), "-", df.ceremony_year.max())
w = df[df.ceremony_year < UPCOMING].groupby("ceremony_year")["won"].sum()
print("years with != 1 winner:", w[w != 1].to_dict())
print("nominees per year:", df.groupby("ceremony_year").size().value_counts().sort_index().to_dict())
print(df[df.note != ""][["ceremony_year", "song", "note"]].to_string(index=False))
