"""
Scrape Grammy Song of the Year winners and nominees from Wikipedia.

Source: https://en.wikipedia.org/wiki/Grammy_Award_for_Song_of_the_Year
Output: data/raw/grammy_song_of_the_year_raw.csv

Why not just pd.read_html()? read_html loses formatting, and on this page the
winner is marked only by formatting (the winning row is bolded/highlighted).
So we parse the HTML ourselves with BeautifulSoup.

Page layout (one table per decade):
    | Year (rowspan) |                         <- year row
    | "Song" | Songwriter(s) | Artist(s) |     <- winner (bold, shaded)
    | "Song" | Songwriter(s) | Artist(s) |     <- nominees
    ...

Usage:  pip install requests beautifulsoup4 pandas
        python src/scrape_grammys.py
"""
import re
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

URL = "https://en.wikipedia.org/wiki/Grammy_Award_for_Song_of_the_Year"
# Wikipedia returns 403 to requests without a descriptive User-Agent
HEADERS = {"User-Agent": "NYU-DataBootcamp-FinalProject/1.0 (student project)"}


def clean(text: str) -> str:
    text = re.sub(r"\[[^\]]*\]", "", text)          # drop footnote markers like [25]
    return re.sub(r"\s+", " ", text).strip()


def is_winner(row, first_cell) -> bool:
    style = (row.get("style") or "").replace(" ", "").lower()
    return "background" in style or first_cell.find("b") is not None


def parse_tables(html: str) -> pd.DataFrame:
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for table in soup.select("table.wikitable"):
        year = None
        carry = {}   # column -> [text, rows remaining] for cells that span several rows
        for row in table.find_all("tr"):
            cells = row.find_all(["td", "th"], recursive=False)
            if not cells or cells[0].name == "th":     # header row
                continue
            first = clean(cells[0].get_text(" "))
            if re.match(r"^\d{4}", first) and (len(cells) == 1 or cells[0].get("rowspan")):
                year = int(first[:4])
                cells = cells[1:]
                if not cells:
                    continue
            if year is None:
                continue
            # Rebuild the 3 data columns. When one nominee shares a songwriter/artist with the
            # row above (e.g. two Glen Campbell songs in 1968), Wikipedia merges those cells
            # with rowspan, so the lower row has fewer <td>s.
            values, queue = [], list(cells)
            for col in range(3):
                if carry.get(col, [None, 0])[1] > 0:
                    values.append(carry[col][0])
                    carry[col][1] -= 1
                elif queue:
                    cell = queue.pop(0)
                    text = clean(cell.get_text(" "))
                    values.append(text)
                    span = int(cell.get("rowspan", 1))
                    if span > 1:
                        carry[col] = [text, span - 1]
                else:
                    values.append(None)
            if None in values:
                continue
            records.append({
                "ceremony_year": year,
                "song": values[0].strip('"'),
                "songwriters": values[1],
                "artist": values[2],
                "won": int(is_winner(row, cells[0])),
            })
    return pd.DataFrame(records)


def main():
    resp = requests.get(URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    df = parse_tables(resp.text)

    # Sanity checks: one winner per past ceremony (1978 was a tie)
    per_year = df.groupby("ceremony_year")["won"].sum()
    print(f"{len(df)} rows, {df.ceremony_year.nunique()} ceremonies "
          f"({df.ceremony_year.min()}-{df.ceremony_year.max()})")
    print("Ceremonies without exactly one winner:", per_year[per_year != 1].to_dict())

    out = Path(__file__).resolve().parents[1] / "data/raw/grammy_song_of_the_year_raw.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print("Saved", out)


if __name__ == "__main__":
    main()
