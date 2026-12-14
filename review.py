import json,pandas as pd
from build_data import key
from collections import defaultdict
# Explicit reviewed aliases, keyed by original row index.
ids=[14,34,35,64,72,88,104,145,150,155,160,180,185,187,189,196,198,203,267,281,311,329,341,366,368]
titles=['The Theme From "A Summer Place"','Who Can I Turn To (When Nobody Needs Me)','Love Theme From "The Sandpiper" (The Shadow Of Your Smile)',"We've Only Just Begun",'American Pie (Parts I & II)','Love Will Keep Us Together',"You Don't Bring Me Flowers","That's What Friends Are For",'Somewhere Out There (From "An American Tail")','Don\'t Worry, Be Happy (From "Cocktail")','Wind Beneath My Wings (From "Beaches")',"A Whole New World (Aladdin's Theme)",'Streets Of Philadelphia (From "Philadelphia")','Can You Feel The Love Tonight (From "The Lion King")','Circle Of Life (From "The Lion King")','Because You Loved Me (From "Up Close & Personal")','Exhale (Shoop Shoop) (From "Waiting To Exhale")','I Believe I Can Fly (From "Space Jam")','F**k You! (Forget You)','Just Give Me A Reason','The Middle','Leave The Door Open',"All Too Well (Taylor's Version)",'APT.','Golden']
artists=['Percy Faith And His Orchestra','Tony Bennett','Tony Bennett','Carpenters','Don McLean','The Captain & Tennille','Barbra Streisand & Neil Diamond','Dionne & Friends Featuring Elton John, Gladys Knight And Stevie Wonder','Linda Ronstadt & James Ingram','Bobby McFerrin','Bette Midler','Peabo Bryson & Regina Belle','Bruce Springsteen','Elton John','Elton John','Celine Dion','Whitney Houston','R. Kelly','CeeLo Green','P!nk Featuring Nate Ruess','Zedd, Maren Morris & Grey','Silk Sonic (Bruno Mars & Anderson .Paak)','Taylor Swift','ROSE & Bruno Mars','HUNTR/X: EJAE, Audrey Nuna & REI AMI']
if __name__=='__main__':
 from build_data import build
 import sys
 g=build('grammy_song_of_the_year.csv',sys.argv[1]); old=g.copy(); idx=defaultdict(list)
 for w in json.load(open(sys.argv[1])):
  for x in w['data']:
   idx[(key(x['song']),key(x['artist']))].append((w['date'],x['this_week']))
 for i,s,a in zip(ids,titles,artists):
  pairs=idx[(key(s),key(a))]
  if i==368: pairs+=idx[(key(s),key('HUNTR/X, EJAE, Audrey Nuna & Rei Ami'))]
  y=g.loc[i,'ceremony_year']; ranks={d:r for d,r in pairs if f'{y-2}-01-01'<=d<f'{y}-01-01'}
  if ranks:
   g.loc[i,['charted','peak_position','weeks_on_chart','weeks_top10','weeks_number1','matched_credits']]=[1,min(ranks.values()),len(ranks),sum(r<=10 for r in ranks.values()),sum(r==1 for r in ranks.values()),s+' / '+a]
 audit=g.loc[old.charted==0,['ceremony_year','song','artist','charted','matched_credits']].copy(); audit['review_status']=audit.charted.map({1:'alias confirmed in source',0:'no confident match in window'}); audit.to_csv('match_review.csv',index=False); g.to_csv('merged_grammy_billboard.csv',index=False); print(g.charted.value_counts())
