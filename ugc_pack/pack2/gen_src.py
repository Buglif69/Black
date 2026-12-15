"""Pack 2: schedule reels + photo posts into gap days, render Ken Burns slideshow sources sized to each VO."""
import json, subprocess, datetime as dt, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BS = os.path.join(HERE, '..', 'build_scripts')
os.chdir(HERE)
exec(open('reels.py').read())
SM = '/tmp/claude-0/s/155547242281/scratchpad/sm/full/'
gaps = [g for g in open('/tmp/claude-0/s/155547242281/scratchpad/gaps.txt').read().split() if g not in ('2026-12-25', '2027-01-01')]
photos = [r for r in R if r[7]]
n = len(R) + len(photos)
step = len(gaps) / n
chosen = [gaps[int(i * step)] for i in range(n)]
sched = []; ri = pi = 0
for i, d in enumerate(chosen):
    if (i % 2 == 0 and ri < len(R)) or pi >= len(photos): sched.append(('reel', R[ri], d)); ri += 1
    else: sched.append(('photo', photos[pi], d)); pi += 1
reel_date = {s[1][0]: s[2] for s in sched if s[0] == 'reel'}
pslots = [s[2] for s in sched if s[0] == 'photo']; pending = list(photos); out = []
for d in pslots:
    gap = lambda p: (dt.date.fromisoformat(d) - dt.date.fromisoformat(reel_date[p[0]])).days
    ok = [p for p in pending if gap(p) >= 14] or [p for p in pending if abs(gap(p)) >= 21] or sorted(pending, key=lambda p: -abs(gap(p)))
    p = ok[0]; pending.remove(p); out.append((p, d))

def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))

clips = []
for s in sched:
    if s[0] != 'reel': continue
    k, ph, hook, sub, cta, vo, cap, _ = s[1]
    src = f'src/{k}.mp4'
    if not os.path.exists(src):
        tmp = f'build/pre_vo_{k}.mp3'
        subprocess.run([sys.executable, os.path.join(BS, 'gen_vo.py'), '--text', vo, '--out', tmp], check=True, cwd=BS if False else None)
        total = dur(tmp) + 1.5 + 0.6
        per = total / len(ph); frames = int(per * 30) + 1
        inputs, filt = [], []
        for i, p in enumerate(ph):
            inputs += ['-i', SM + p + '.jpg']   # single frame in; zoompan emits `frames` frames
            z = 'min(zoom+0.0010,1.25)' if i % 2 == 0 else 'if(eq(on,0),1.18,max(zoom-0.0010,1.0))'
            filt.append(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=1620:2880,"
                        f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,setsar=1[v{i}]")
        filt.append(''.join(f'[v{i}]' for i in range(len(ph))) + f'concat=n={len(ph)}:v=1:a=0,format=yuv420p[o]')
        subprocess.run(['ffmpeg','-y','-loglevel','error',*inputs,'-filter_complex',';'.join(filt),'-map','[o]','-r','30',
                        '-c:v','libx264','-preset','veryfast','-crf','20', src], check=True)
        print('rendered', k, round(dur(src), 1), 's', flush=True)
    clips.append({"key": "P2_" + k, "type": "video", "source": f"pack2/src/{k}.mp4", "trim_start": "00:00:00", "trim_end": "00:01:00",
                  "hook": hook, "subline": sub, "cta": cta, "vo_script": vo,
                  "caption": cap + " #SlugABug #PestControlBrisbane #BrisbaneLife #PestTips",
                  "schedule_date": s[2], "schedule_time": "18:00:00",
                  "networks": {"facebook": True, "instagram": True, "tiktok": True, "youtube": True, "gbp": False, "linkedin": False}})
spots = [{"key": "S_" + p[0], "photo": SM + p[1][0] + ".jpg", "question": p[7], "reel_caption": p[6], "date": d} for p, d in out]
json.dump({"pack_name": "SAB Pack 2", "clips": clips}, open('manifest.json', 'w'), indent=1, ensure_ascii=False)
json.dump(spots, open('spots.json', 'w'), indent=1, ensure_ascii=False)
for c in clips: print('REEL ', c['schedule_date'], c['key'])
for s in spots: print('PHOTO', s['date'], s['key'])
