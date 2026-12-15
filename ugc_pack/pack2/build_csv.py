"""Pack 2 Metricool CSV — full official column order (help.metricool.com annex)."""
import csv, json
cols = ["Text","Date","Time","Draft","Facebook","Twitter/X","LinkedIn","GBP","Instagram","Pinterest","TikTok","YouTube","Threads","Bluesky"]
cols += [f"Picture Url {i}" for i in range(1, 11)] + [f"Alt text picture {i}" for i in range(1, 11)]
cols += ["Document title","Shortener","Video Thumbnail Url","Video Cover Frame","Twitter/X Can reply","Twitter/X Type","Twitter/X Poll Duration minutes"]
cols += [f"Twitter/X Poll Option {i}" for i in range(1, 5)]
cols += ["Pinterest Board","Pinterest Pin Title","Pinterest Pin Link","Pinterest Pin New Format","Instagram Post Type","Instagram Show Reel On Feed",
         "YouTube Video Title","YouTube Video Type","YouTube Video Privacy","YouTube video for kids","YouTube Video Category","YouTube Video Tags",
         "YouTube Playlist","YouTube Notify Subscribers","GBP Post Type","Facebook Post Type","Facebook Title","First Comment Text","TikTok Title",
         "TikTok disable comments","TikTok disable duet","TikTok disable stitch","TikTok Post Privacy (personal accounts only)",
         "TikTok Branded Content (personal accounts only)","TikTok Your Brand (personal accounts only)","TikTok Auto Add Music (personal accounts only)",
         "TikTok Photo Cover Index","TikTok musicId","TikTok music title","TikTok music author","TikTok music previewUrl","TikTok music thumbnailUrl",
         "TikTok music soundVolume","TikTok music originalVolume","TikTok music startMillis","TikTok music endMillis","LinkedIn Type","LinkedIn Poll Question"]
cols += [f"LinkedIn Poll Option {i}" for i in range(1, 5)]
cols += ["LinkedIn Poll Duration","LinkedIn Show link preview","LinkedIn Images as Carousel","Threads Reply Control","Threads Is Spoiler","Threads Post Type","Brand name (Optional)"]

ids = json.load(open('drive_ids.json'))
url = lambda k: f"https://drive.google.com/uc?export=download&id={ids[k]}"
T, F = "TRUE", "FALSE"
rows = []
for c in json.load(open('manifest.json'))['clips']:
    title = (c['hook'].title().replace("'S", "'s").replace("'T", "'t") + " | Brisbane Pest Control #Shorts")[:100]
    rows.append({"Text": c['caption'], "Date": c['schedule_date'], "Time": c['schedule_time'], "Draft": F,
                 "Facebook": T, "Instagram": T, "TikTok": T, "YouTube": T, "Picture Url 1": url(c['key']),
                 "Instagram Post Type": "REEL", "Instagram Show Reel On Feed": T, "Facebook Post Type": "REEL",
                 "YouTube Video Title": title, "YouTube Video Type": "SHORT", "YouTube Video Privacy": "PUBLIC",
                 "YouTube video for kids": F, "YouTube Video Category": "EDUCATION",
                 "YouTube Video Tags": "pest control,Brisbane,pest inspection,termites,cockroaches,Slug A Bug"})
for s in json.load(open('spots.json')):
    txt = (f"Spot the problem 👀 {s['question']} Drop your guess in the comments. "
           "This is exactly what our techs check on every inspection. Want us to check yours? (07) 3113 9666 "
           "#SlugABug #PestControlBrisbane #BrisbaneLife #SpotTheProblem")
    rows.append({"Text": txt, "Date": s['date'], "Time": "12:30:00", "Draft": F, "Facebook": T, "Instagram": T, "GBP": T,
                 "Picture Url 1": url(s['key']), "Instagram Post Type": "POST", "Facebook Post Type": "POST", "GBP Post Type": "POST",
                 "Alt text picture 1": f"Slug-A-Bug inspection photo: {s['question']}"})
rows.sort(key=lambda r: (r['Date'], r['Time']))
for r in rows:
    for k in cols: r.setdefault(k, "" if k not in ("Facebook","Twitter/X","LinkedIn","GBP","Instagram","Pinterest","TikTok","YouTube","Threads","Bluesky") else F)
    assert set(r) == set(cols), set(r) - set(cols)
with open('SAB-Pack2-Metricool.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), 'rows,', len(cols), 'cols')
