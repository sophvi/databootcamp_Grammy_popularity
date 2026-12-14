import json, re, unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import pandas as pd

@lru_cache(None)
def key(s):
    s = unicodedata.normalize('NFKD', str(s).lower())
    return re.sub(r'[^a-z0-9]', '', s)

def build(grammy_file, billboard_file):
    g = pd.read_csv(grammy_file)
    with open(billboard_file) as f:
        charts = json.load(f)
    print('Charts:', len(charts), 'Rows:', sum(len(w['data']) for w in charts), 'Dates:', min(w['date'] for w in charts), max(w['date'] for w in charts))
    # Index only titles relevant to nominees; keep chart dates and actual weekly ranks.
    titles = set(g.song.map(key)) | set(g.song_key.map(key))
    index = defaultdict(list)
    for week in charts:
        for row in week['data']:
            t = key(row['song'])
            if t in titles:
                index[t].append((week['date'], row['song'], row['artist'], row['this_week']))
    records = []
    for r in g.itertuples():
        # Conservative cutoff: January 1 of ceremony year, before awards.
        # Two preceding calendar years allow early releases; no future charts.
        start, end = f'{r.ceremony_year-2}-01-01', f'{r.ceremony_year}-01-01'
        candidates = set(index[key(r.song)] + index[key(r.song_key)])
        a = key(r.primary_artist)
        full = key(r.artist)
        matched = [x for x in candidates if start <= x[0] < end and (key(x[2]) == full or (a and (key(x[2]) == a or key(x[2]).startswith(a+'featuring') or key(x[2]).startswith(a+'and') or key(x[2]).startswith(a+'with') or key(x[2]).startswith(a+'x') or key(x[2]).startswith(a) and len(a)>=5 and len(full)>len(a))))]
        # Multiple matching credits in one week count once, using best rank.
        ranks = {}
        for d,s,artist,rank in matched:
            ranks[d] = min(ranks.get(d,101),rank)
        prior = g[(g.ceremony_year < r.ceremony_year) & (g.artist_key == r.artist_key)]
        records.append(dict(charted=int(bool(ranks)),peak_position=min(ranks.values(),default=101),weeks_on_chart=len(ranks),weeks_top10=sum(v<=10 for v in ranks.values()),weeks_number1=sum(v==1 for v in ranks.values()),prior_nominations=len(prior),prior_wins=int(prior.won.sum()),matched_credits='; '.join(sorted({s+' / '+a for _,s,a,_ in matched})),chart_cutoff=end))
    return pd.concat([g,pd.DataFrame(records)],axis=1)

if __name__ == '__main__':
    import sys
    build(sys.argv[1],sys.argv[2]).to_csv('merged_grammy_billboard.csv',index=False)
