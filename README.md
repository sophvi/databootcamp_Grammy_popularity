# Grammy Song of the Year & Song Popularity

Data Bootcamp final project: how does a song's popularity relate to winning the Grammy for Song of the Year?

## Repository layout

```
├── data/
│   ├── raw/grammy_song_of_the_year_raw.csv    # scraped from Wikipedia
│   └── clean/grammy_song_of_the_year.csv      # cleaned + join keys
├── notebooks/
│   ├── 01_eda.ipynb                            # exploratory data analysis
│   └── 02_modeling.ipynb                       # predictive modeling + write-up
├── src/
│   ├── scrape_grammys.py                       # Wikipedia -> data/raw
│   └── clean_grammys.py                        # data/raw -> data/clean
└── requirements.txt
```

Code that builds the data lives in `src/`; analysis lives in `notebooks/`.

## Data

**Grammy Song of the Year (1959–2027)** — scraped from [Wikipedia](https://en.wikipedia.org/wiki/Grammy_Award_for_Song_of_the_Year). 379 rows, one per nominated song.

| Column | Description |
|---|---|
| `ceremony_year` | Year of the Grammy ceremony |
| `release_year_approx` | `ceremony_year - 1` (eligibility windows don't line up exactly with calendar years) |
| `song`, `artist`, `songwriters` | As listed on Wikipedia |
| `won` | 1 = winner, 0 = nominee, blank = winner not yet announced (2027) |
| `n_nominees` | Nominees that year (5 for most years, 8–9 since 2019) |
| `note` | `tie` (1978 had two winners), version notes, or pending-ceremony note |
| `primary_artist` | Lead artist, without featured artists |
| `song_key`, `artist_key` | Lowercased, accent/punctuation-free keys for joining to chart data |

**Billboard Hot 100** — planned source: [utdata/rwd-billboard-data](https://github.com/utdata/rwd-billboard-data) (`data-out/hot-100-current.csv`, weekly charts since 1958).

## Reproducing the data

```bash
pip install -r requirements.txt
python src/scrape_grammys.py   # writes data/raw/
python src/clean_grammys.py    # writes data/clean/
```

## Write-up outline

1. Introduction — data, predictive task, summary findings
2. Data Description — sources and features
3. Models and Methods
4. Results and Interpretation
5. Conclusion and Next Steps
