"""UU card maker. Usage: python3 card.py items.json
Each item: {"theme": one of THEMES, "kind": "life"|"fact", "text": "..." (life) or "fact"/"joke"/"source" (fact), "out": "file.png"}"""
import sys, json, html, asyncio, random
from playwright.async_api import async_playwright

def dots(seed,n,color,rmin,rmax,omin,omax):
    r=random.Random(seed); s=''
    for _ in range(n):
        s+=f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(0,1350)}" r="{r.uniform(rmin,rmax):.1f}" fill="{color}" opacity="{r.uniform(omin,omax):.2f}"/>'
    return s
# theme: background, ink, muted, accent, svg motif
THEMES={
 "coffee":   ("#F3EDE2","#1C1A17","#8A6A48","#8A6A48",'<circle cx="980" cy="110" r="210" fill="none" stroke="#784f28" stroke-opacity=".13" stroke-width="26"/><circle cx="930" cy="150" r="140" fill="none" stroke="#784f28" stroke-opacity=".07" stroke-width="8"/>'),
 "space":    ("#0E1626","#EEF2F7","#AFC0D6","#F2C14E",dots(7,110,"#fff",1,2.6,.15,.6)+'<circle cx="930" cy="230" r="110" fill="#F2C14E" opacity=".12"/><circle cx="960" cy="210" r="110" fill="#0E1626"/>'),
 "ocean":    ("#0B3A4A","#EAF7F8","#9FD3D9","#7FE3D2",''.join(f'<path d="M0 {y} Q 135 {y-30} 270 {y} T 540 {y} T 810 {y} T 1080 {y}" fill="none" stroke="#7FE3D2" stroke-opacity="{o}" stroke-width="4"/>' for y,o in [(1080,.25),(1140,.18),(1200,.12),(1260,.08)])),
 "snow":     ("#E8F1F7","#14283A","#4F6F8A","#2C7BB6",dots(3,80,"#9CC3DE",3,9,.25,.6)),
 "food":     ("#F7E3C9","#2A1A12","#9A5B2E","#D9572B",'<circle cx="960" cy="140" r="170" fill="#D9572B" opacity=".14"/><circle cx="1010" cy="260" r="90" fill="#F2A93B" opacity=".18"/>'),
 "nature":   ("#E6EEDC","#18281A","#557553","#3E8E4E",'<path d="M880 60 C 1040 80 1060 260 980 330 C 880 300 840 160 880 60Z" fill="#3E8E4E" opacity=".16"/><path d="M800 180 C 900 170 940 290 890 340 C 820 320 790 240 800 180Z" fill="#3E8E4E" opacity=".1"/>'),
 "animal":   ("#FBE9D7","#2B1D14","#97674A","#C9743D",''.join(f'<ellipse cx="{x}" cy="{y}" rx="26" ry="32" fill="#C9743D" opacity=".14"/>' for x,y in [(860,120),(930,90),(1000,120),(930,190)])),
 "body":     ("#F8E4E6","#2B1418","#9A5A65","#D2475E",'<path d="M930 300 C 780 200 800 70 900 70 C 950 70 930 120 930 120 C 930 120 910 70 960 70 C 1060 70 1080 200 930 300Z" fill="#D2475E" opacity=".14"/>'),
 "history":  ("#EADBC0","#2A2116","#7E6640","#8C5A2B",'<rect x="60" y="60" width="960" height="1230" fill="none" stroke="#7E6640" stroke-opacity=".3" stroke-width="4"/><rect x="76" y="76" width="928" height="1198" fill="none" stroke="#7E6640" stroke-opacity=".18" stroke-width="2"/>'),
 "science":  ("#EEF0FB","#151A3A","#5A6296","#5B5BD6",''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="1350" stroke="#5B5BD6" stroke-opacity=".07" stroke-width="2"/>' for x in range(0,1081,60))+''.join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="#5B5BD6" stroke-opacity=".07" stroke-width="2"/>' for y in range(0,1351,60))),
 "tech":     ("#111418","#E9EEF2","#8C99A6","#43D17A",''.join(f'<rect x="{x}" y="{y}" width="8" height="8" fill="#43D17A" opacity=".12"/>' for x in range(820,1060,36) for y in range(60,300,36))),
 "night":    ("#1C1530","#F1ECFA","#B4A6D6","#E7B4FF",dots(11,60,"#E7B4FF",1,2.2,.15,.5)+'<circle cx="940" cy="200" r="90" fill="#F5E9C8" opacity=".85"/><circle cx="980" cy="180" r="90" fill="#1C1530"/>'),
}
CSS="""*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden}
.c{width:1080px;height:1350px;position:relative;padding:150px 100px 170px;display:flex;flex-direction:column;justify-content:center;background:var(--bg);color:var(--ink)}
.m{position:absolute;inset:0}
.tag{position:absolute;left:100px;top:108px;font:700 28px 'Inter';color:var(--ac);letter-spacing:.4px}
.life{font:600 66px/1.22 'Inter Display';letter-spacing:-1px;max-width:860px;position:relative}.life p{text-wrap:balance;white-space:pre-line}.life p+p{margin-top:46px}
.fact{font:700 70px/1.15 'Inter Display';letter-spacing:-1.5px;text-wrap:balance;position:relative}
.joke{margin-top:54px;font:500 44px/1.3 'Inter';color:var(--mu);white-space:pre-line;position:relative}
.foot{position:absolute;left:100px;bottom:92px;font:600 30px 'Inter';color:var(--ink);opacity:.62}
.foot b{font:800 30px 'Inter';margin-right:6px}
.src{position:absolute;right:100px;bottom:94px;font:500 26px 'Inter';color:var(--mu)}"""
def page(d):
    e=html.escape; bg,ink,mu,ac,svg=THEMES[d.get("theme","coffee")]
    foot='<div class="foot"><b>X</b> @unbridldUnbound</div>'
    if d["kind"]=="life":
        inner='<div class="life">'+''.join(f'<p>{e(x)}</p>' for x in d["text"].split("\n\n"))+'</div>'
    else:
        inner=f'<div class="tag">Strange but true</div><div class="fact">{e(d["fact"])}</div><div class="joke">{e(d["joke"])}</div><div class="src">Source: {e(d["source"])}</div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="c" style="--bg:{bg};--ink:{ink};--mu:{mu};--ac:{ac}"><svg class="m" viewBox="0 0 1080 1350">{svg}</svg>{inner}{foot}</div></body></html>'
async def main():
    items=json.load(open(sys.argv[1]))
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1350})
        for d in items:
            await pg.set_content(page(d)); await pg.wait_for_timeout(120)
            await pg.screenshot(path=d['out'],type='png')
        await b.close()
if __name__=="__main__": asyncio.run(main())
