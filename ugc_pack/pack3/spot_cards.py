import json,sys,os
sys.path.insert(0,'../build_scripts')
from pipeline_lib import FONT_BOLD,FONT_REGULAR,RED,FOOTER_LINE
from PIL import Image,ImageDraw,ImageFont,ImageOps
W,H=1080,1350
os.makedirs('spots',exist_ok=True)
def wrap(d,t,f,maxw):
  out=[];line=''
  for w in t.split():
    s=(line+' '+w).strip()
    if d.textlength(s,font=f)<=maxw: line=s
    else: out.append(line); line=w
  out.append(line); return out
for s in json.load(open('spots.json')):
  im=ImageOps.exif_transpose(Image.open(s['photo'])).convert('RGB')
  im=ImageOps.fit(im,(W,H-330),centering=(0.5,0.5))
  c=Image.new('RGB',(W,H),(18,18,18)); c.paste(im,(0,170)); d=ImageDraw.Draw(c)
  tab=ImageFont.truetype(FONT_BOLD,34); d.rectangle([0,0,W,170],fill=(18,18,18))
  tw=d.textlength('SLUG-A-BUG PEST CONTROL',font=tab); d.rectangle([40,30,40+tw+36,30+60],fill=RED[:3]); d.text((58,38),'SLUG-A-BUG PEST CONTROL',font=tab,fill='white')
  d.text((40,105),'SPOT THE PROBLEM',font=ImageFont.truetype(FONT_BOLD,50),fill='white')
  q=ImageFont.truetype(FONT_BOLD,52); y=H-150
  lines=wrap(d,s['question'].upper(),q,W-80); y=H-160-(len(lines)-1)*30
  d.rectangle([0,H-160-(len(lines)-1)*60-10,W,H],fill=(18,18,18))
  for l in lines: d.text(((W-d.textlength(l,font=q))/2,y),l,font=q,fill='white'); y+=60
  f=ImageFont.truetype(FONT_REGULAR,24); d.text(((W-d.textlength(FOOTER_LINE,font=f))/2,H-50),FOOTER_LINE,font=f,fill=(170,170,170))
  c.save(f"spots/{s['key']}.jpg",quality=90)
print('ok')
