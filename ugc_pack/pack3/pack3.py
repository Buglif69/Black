"""Pack 3: real pest footage Jason sent 15 Dec 2026. Slideshows sized to VO, manifest + spots."""
import json, subprocess, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
BS = os.path.join(HERE, '..', 'build_scripts'); os.makedirs('src', exist_ok=True); os.makedirs('build', exist_ok=True)
TAGS = " #SlugABug #PestControlBrisbane #BrisbaneLife #PestTips"
NET = {"facebook": True, "instagram": True, "tiktok": True, "youtube": True, "gbp": False, "linkedin": False}
REELS = [
 dict(key="termite_swarm", type="video", source="pack3/raw/IMG_1121.mov", trim_start="00:00:00", trim_end="00:00:11",
      hook="THESE AREN'T FLYING ANTS", subline="Termite swarmers in a window track.", cta="FREE INSPECTION",
      vo_script="These aren't flying ants. They're termite swarmers, out on humid nights looking for a new place to nest. See them inside? Keep a few in a jar and get us out to inspect.",
      caption="Swarm season is here in Brisbane 🐜 Termite swarmers pile up in window tracks and around lights after a humid evening. Piles of dropped wings mean a colony is close by. Don't spray them. Bag a few as a sample and call (07) 3113 9666 for a termite inspection.",
      schedule_date="2026-12-22"),
 dict(key="fly_spots", photos=["downlight_1", "downlight_2"],
      hook="THOSE DOTS AREN'T DIRT", subline="Fly spots round your downlights.", cta="BOOK A TREATMENT",
      vo_script="Those little dots around the downlight aren't dirt. They're fly spots, left by flies resting on the warm light. This much spotting means a lot of flies, and a breeding spot nearby worth finding.",
      caption="Remember the dots on this ceiling? 👀 That speckling around downlights is fly spotting. Flies rest on warm light fittings and leave their mark. Heavy spotting means a lot of flies and a breeding source close by. We find the source, not just the flies. Book: (07) 3113 9666",
      schedule_date="2027-01-12"),
 dict(key="cockroach_night", photos=["roach_1", "roach_2"],
      hook="SEEN ONE AT NIGHT?", subline="There's more you can't see.", cta="BOOK A TREATMENT",
      vo_script="Seeing cockroaches out at night usually means there are more hiding in the walls and cupboards. They breed fast in Brisbane's heat. Gel bait where they hide clears them out.",
      caption="Spotted a cockroach after dark? 🪳 For every one you see, there are usually more hiding in cracks, cupboards and behind appliances. Brisbane summer is peak breeding time. We bait where they live, not just where you see them. Book: (07) 3113 9666",
      schedule_date="2027-02-09"),
 dict(key="termite_tree", photos=["tree_1", "tree_3", "tree_4", "tree_5"],
      hook="TERMITES IN YOUR BACKYARD TREE", subline="Those mud trails are a highway.", cta="BOOK AN INSPECTION",
      vo_script="See these mud trails up the tree? That's termites travelling between the soil and the timber. A colony this close can reach your house. An inspection shows you where they're heading.",
      caption="Found on a recent Brisbane job 🌳 Those grey mud trails are termite leads, and they run between the soil and the timber. A colony in a backyard tree is close enough to reach the house. Get a termite inspection before they find your frame: (07) 3113 9666",
      schedule_date="2027-01-22"),
]
SPOTS = [dict(key="S_downlight", photo="raw/downlight_2.jpg", question="What are these dots on the ceiling?", date="2027-01-04"),
         dict(key="S_termite_tree", photo="raw/tree_3.jpg", question="What's climbing this tree?", date="2027-02-02")]
dur = lambda p: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
clips = []
for r in REELS:
    k = r['key']
    if 'photos' in r:
        src = f'src/{k}.mp4'
        if not os.path.exists(src):
            tmp = f'build/pre_vo_{k}.mp3'
            subprocess.run([sys.executable, os.path.join(BS, 'gen_vo.py'), '--text', r['vo_script'], '--out', tmp], check=True)
            ph = r['photos']; frames = int((dur(tmp) + 2.1) / len(ph) * 30) + 1
            ins, filt = [], []
            for i, p in enumerate(ph):
                ins += ['-i', f'raw/{p}.jpg']
                z = 'min(zoom+0.0010,1.25)' if i % 2 == 0 else 'if(eq(on,0),1.18,max(zoom-0.0010,1.0))'
                filt.append(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=1620:2880,"
                            f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,setsar=1[v{i}]")
            filt.append(''.join(f'[v{i}]' for i in range(len(ph))) + f'concat=n={len(ph)}:v=1:a=0,format=yuv420p[o]')
            subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',';'.join(filt),'-map','[o]','-r','30',
                            '-c:v','libx264','-preset','veryfast','-crf','20',src], check=True)
        entry = dict(type="video", source=f"pack3/{src}", trim_start="00:00:00", trim_end="00:01:00")
    else:
        entry = dict(type=r['type'], source=r['source'], trim_start=r['trim_start'], trim_end=r['trim_end'])
    entry.update(key="P3_" + k, hook=r['hook'], subline=r['subline'], cta=r['cta'], vo_script=r['vo_script'],
                 caption=r['caption'] + TAGS, schedule_date=r['schedule_date'], schedule_time="18:00:00", networks=NET)
    clips.append(entry)
json.dump({"pack_name": "SAB Pack 3", "clips": clips}, open('manifest.json', 'w'), indent=1, ensure_ascii=False)
json.dump(SPOTS, open('spots.json', 'w'), indent=1, ensure_ascii=False)
print('ok', len(clips), 'reels', len(SPOTS), 'spots')
