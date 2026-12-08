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
NEWS_CSS="""
.np{width:1080px;height:1350px;position:relative;background:#EFE6D2;color:#161310;padding:70px 80px;font-family:'Lora'}
.np:before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 20% 15%,rgba(120,90,40,.10),transparent 40%),radial-gradient(circle at 85% 80%,rgba(120,90,40,.12),transparent 45%)}
.mast{position:relative;text-align:center;border-bottom:6px double #161310;padding-bottom:18px}
.mast h1{font:400 104px/1 'Anton';letter-spacing:2px;text-transform:uppercase}.motto{font:italic 500 30px 'Lora';margin-top:10px}
.strip{position:relative;display:flex;justify-content:space-between;font:600 24px 'Inter';text-transform:uppercase;letter-spacing:1.5px;border-bottom:2px solid #161310;padding:12px 0}
.kick{position:relative;margin-top:54px;font:700 26px 'Inter';letter-spacing:3px;text-transform:uppercase;color:#8E2A1B}
.hl{position:relative;margin-top:18px;font:400 104px/1.02 'Anton';text-transform:uppercase;text-wrap:balance}
.rule{position:relative;height:3px;background:#161310;margin:40px 0 34px;width:180px}
.take{position:relative;font:italic 500 46px/1.32 'Lora';white-space:pre-line;color:#2A241C}
.nfoot{position:absolute;left:80px;right:80px;bottom:70px;display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #161310;padding-top:16px;font:600 26px 'Inter'}
.nfoot .s{font:500 22px 'Inter';opacity:.7;max-width:560px;text-align:right}
"""
TAB_CSS="""
.tb{width:1080px;height:1350px;position:relative;background:#F4F0E6;color:#111;overflow:hidden}
.tb .band{background:#D1191F;color:#fff;padding:26px 60px 22px;display:flex;justify-content:space-between;align-items:flex-end}
.tb .band h1{font:400 104px/0.95 'Anton';letter-spacing:1px;transform:skewX(-6deg);white-space:nowrap}
.tb .band small{font:700 20px/1.2 'Inter';text-transform:uppercase;letter-spacing:1px;text-align:right;max-width:260px}
.tb .burst{position:absolute;right:46px;top:232px;width:250px;height:250px;z-index:3}
.tb .burst span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:400 64px/1 'Anton';color:#111;transform:rotate(-12deg)}
.tb .hl{padding:44px 60px 0;font:400 112px/0.98 'Anton';text-transform:uppercase;text-wrap:balance;max-width:880px;position:relative;z-index:2}
.tb .hl em{font-style:normal;color:#D1191F}
.tb .row{display:flex;gap:40px;padding:36px 60px 0;align-items:flex-start}
.tb .photo{flex:none;width:440px;height:440px;background:#222;position:relative;overflow:hidden;border:6px solid #111}
.tb .photo .em{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:300px;filter:grayscale(1) contrast(1.6) brightness(1.05)}
.tb .photo:after{content:"";position:absolute;inset:0;background:radial-gradient(circle,rgba(0,0,0,.55) 1.6px,transparent 2.2px) 0 0/9px 9px;mix-blend-mode:multiply}
.tb .cap{font:italic 600 22px 'Lora';margin-top:10px}
.tb .body{font:500 36px/1.32 'Lora'}
.tb .body b{display:block;font:800 30px/1.25 'Inter';text-transform:uppercase;margin-bottom:18px}
.tb .body p{white-space:pre-line;margin-top:14px}
.tb .tfoot{position:absolute;left:60px;right:60px;bottom:56px;display:flex;justify-content:space-between;border-top:4px solid #111;padding-top:14px;font:700 26px 'Inter'}
.tb .tfoot .s{font:500 22px 'Inter'}
"""
GAME_CSS="""
.gm .q{padding:40px 60px 10px;font:400 120px/0.95 'Anton';text-transform:uppercase}
.gm .q em{font-style:normal;color:#D1191F}
.gm .sub{padding:0 60px;font:italic 600 32px 'Lora'}
.gm .opts{padding:64px 60px 0;display:grid;gap:48px}
.gm .opt{display:flex;gap:32px;align-items:center;border:6px solid #111;background:#fff;padding:46px 36px;box-shadow:12px 12px 0 #111}
.gm .opt .l{flex:none;width:120px;height:120px;display:flex;align-items:center;justify-content:center;font:400 72px/1 'Anton';color:#111;background:#FFD400;border:4px solid #111}
.gm .opt.b .l{background:#D1191F;color:#fff}
.gm .opt .h{font:400 70px/1.02 'Anton';text-transform:uppercase;text-wrap:balance}
"""
PLAY_CSS="""
.pl .ttl{position:relative;margin-top:64px;font:400 128px/0.95 'Anton';text-transform:uppercase}
.pl .ttl em{font-style:normal;color:#D1191F}
.pl .sub{position:relative;margin-top:14px;font:italic 600 38px 'Lora'}
.pl .pr{position:relative;margin-top:60px;font:400 100px/1.02 'Anton';text-transform:uppercase;text-wrap:balance}
.pl .pr.soft{font:600 64px/1.2 'Lora';text-transform:none}
.pl .opts{position:relative;margin-top:56px;display:grid;gap:40px}
.pl .opt{display:flex;gap:30px;align-items:center;border:6px solid #111;background:#fff;padding:40px 34px;box-shadow:12px 12px 0 #111}
.pl .opt .l{flex:none;min-width:116px;height:116px;padding:0 16px;display:flex;align-items:center;justify-content:center;font:400 70px/1 'Anton';background:#FFD400;border:4px solid #111}
.pl .opt:nth-child(2) .l{background:#D1191F;color:#fff}.pl .opt:nth-child(3) .l{background:#111;color:#fff}
.pl .opt .h{font:400 64px/1.04 'Anton';text-transform:uppercase;text-wrap:balance}
.tb.pl{padding:0}.tb.pl .in{padding:0 60px}
.pl .pr+.opts{margin-top:56px}
.pl.few .pr{font-size:118px}
.np.pl.hasopt .ttl{font-size:96px;margin-top:36px}.np.pl.hasopt .sub{font-size:30px}
.np.pl.hasopt .pr{font-size:70px;margin-top:30px}
.np.pl.hasopt .opts{margin-top:34px;gap:26px}.np.pl.hasopt .opt{padding:22px 28px;box-shadow:9px 9px 0 #111}
.np.pl.hasopt .opt .l{min-width:88px;height:88px;font-size:54px}.np.pl.hasopt .opt .h{font-size:48px}
.pl.long .pr{font-size:82px}
"""
ED_CSS="""
.ed .strip span:first-child{color:#8E2A1B}
.ed .list{position:relative;margin-top:30px;display:grid;gap:26px}
.ed .it{border-bottom:1px solid rgba(22,19,16,.35);padding-bottom:20px}
.ed .it .k{font:700 20px 'Inter';letter-spacing:2.5px;text-transform:uppercase;color:#8E2A1B}
.ed .it .h{font:400 50px/1.05 'Anton';text-transform:uppercase;margin-top:6px;text-wrap:balance}
.ed .it .t{font:italic 500 28px/1.3 'Lora';margin-top:8px;color:#2A241C}
"""
ANIM_CSS="""
@keyframes up{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes slam{0%{opacity:0;transform:scale(1.35)}60%{opacity:1;transform:scale(.97)}100%{opacity:1;transform:scale(1)}}
@keyframes spin{from{opacity:0;transform:scale(0) rotate(-90deg)}to{opacity:1;transform:none}}
.anim .a1{animation:up .5s ease-out .2s both}
.anim .a2{animation:slam .6s ease-out .8s both}
.anim .a3{animation:up .6s ease-out 2.4s both}
.anim .a4{animation:spin .5s ease-out 1.5s both}
.anim .a5{animation:up .6s ease-out 3.2s both}
.anim .a6{animation:slam .6s ease-out 1.6s both}
.anim .i1{animation:up .5s ease-out 1.0s both}.anim .i2{animation:up .5s ease-out 1.6s both}.anim .i3{animation:up .5s ease-out 2.2s both}.anim .i4{animation:up .5s ease-out 2.8s both}.anim .i5{animation:up .5s ease-out 3.4s both}
"""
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
    if d["kind"]=="game":
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{TAB_CSS}{GAME_CSS}{ANIM_CSS}</style></head><body><div class="tb gm {d.get("_anim","")}"><div class="band a1"><h1>Oddity Unbound</h1><small>The world&#8217;s most believable tabloid*</small></div><div class="q a1">Real or <em>Unbound?</em></div><div class="sub a1">One is true. One we made up. You decide.</div><div class="opts"><div class="opt a2"><div class="l">A</div><div class="h">{e(d["a"])}</div></div><div class="opt b a6"><div class="l">B</div><div class="h">{e(d["b"])}</div></div></div><div class="tfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">*Answer tonight. Reply A or B.</span></div></div></body></html>'
    if d["kind"]=="play":
        opts=''.join(f'<div class="opt"><div class="l">{e(o["l"])}</div><div class="h">{e(o["t"])}</div></div>' for o in d.get("options",[]))
        opts=f'<div class="opts a6">{opts}</div>' if opts else ''
        pr=f'<div class="pr {"soft" if d.get("soft") else ""} a2">{e(d["prompt"])}</div>'
        title=e(d["title"]).replace("[","<em>").replace("]","</em>")
        xc=("hasopt " if d.get("options") else "")+("long " if len(d["prompt"])>48 else "")
        if d.get("look")=="oddity":
            return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{TAB_CSS}{PLAY_CSS}{ANIM_CSS}</style></head><body><div class="tb pl {xc}{d.get("_anim","")}"><div class="band a1"><h1>Oddity Unbound</h1><small>The world&#8217;s most believable tabloid*</small></div><div class="in"><div class="ttl a1">{title}</div><div class="sub a1">{e(d.get("sub",""))}</div>{pr}{opts}</div><div class="tfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">*{e(d["cta"])}</span></div></div></body></html>'
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{NEWS_CSS}{TAB_CSS}{PLAY_CSS}{ANIM_CSS}</style></head><body><div class="np pl {xc}{d.get("_anim","")}"><div class="mast a1"><h1>The Unbridled Times</h1><div class="motto">All the news I got out of bed for</div></div><div class="strip a1"><span>{e(d.get("date",""))}</span><span>Reader participation section</span></div><div class="ttl a1">{title}</div><div class="sub a1">{e(d.get("sub",""))}</div>{pr}{opts}<div class="nfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">{e(d["cta"])}</span></div></div></body></html>'
    if d["kind"]=="edition":
        items=''.join(f'<div class="it i{i+1}"><div class="k">{e(x.get("kicker",""))}</div><div class="h">{e(x["headline"])}</div><div class="t">{e(x["take"])}</div></div>' for i,x in enumerate(d["items"][:5]))
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{NEWS_CSS}{ED_CSS}{ANIM_CSS}</style></head><body><div class="np ed {d.get("_anim","")}"><div class="mast a1"><h1>The Unbridled Times</h1><div class="motto">All the news I got out of bed for</div></div><div class="strip a1"><span>Sunday Edition</span><span>{e(d["date"])}</span></div><div class="list">{items}</div><div class="nfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">The week, in case you were napping</span></div></div></body></html>'
    foot='<div class="foot"><b>X</b> @unbridldUnbound</div>'
    if d["kind"]=="tabloid":
        burst='<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><polygon fill="#FFD400" stroke="#111" stroke-width="1.5" points="'+' '.join(f"{50+(48 if i%2==0 else 34)*__import__('math').cos(i*3.14159/12):.1f},{50+(48 if i%2==0 else 34)*__import__('math').sin(i*3.14159/12):.1f}" for i in range(24))+'"/></svg>'
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{TAB_CSS}{ANIM_CSS}</style></head><body><div class="tb {d.get("_anim","")}"><div class="band a1"><h1>Oddity Unbound</h1><small>The world’s most believable tabloid*</small></div><div class="burst a4">{burst}<span>{e(d.get("burst","TRUE!"))}</span></div><div class="hl a2">{d["headline_html"]}</div><div class="row"><div class="a3"><div class="photo"><div class="em">{e(d["emoji"])}</div></div><div class="cap">{e(d.get("caption","Photo: an artist’s best guess"))}</div></div><div class="body a5"><b>{e(d["fact"])}</b><p>{e(d["joke"])}</p></div></div><div class="tfoot a1"><span><b>X</b> @unbridldUnbound</span><span class="s">*It’s true. Source: {e(d["source"])}</span></div></div></body></html>'
    if d["kind"]=="news":
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{NEWS_CSS}{ANIM_CSS}</style></head><body><div class="np {d.get("_anim","")}"><div class="mast a1"><h1>The Unbridled Times</h1><div class="motto">All the news I got out of bed for</div></div><div class="strip a1"><span>{e(d["date"])}</span><span>Late edition, as usual</span></div><div class="kick a2">{e(d.get("kicker","Today"))}</div><div class="hl a2">{e(d["headline"])}</div><div class="rule a3"></div><div class="take a3">{e(d["take"])}</div><div class="nfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">Reported by {e(d["source"])}</span></div></div></body></html>'
    if d["kind"]=="life":
        paras=d["text"].split("\n\n")
        cls=lambda i:"a2" if i==0 else ("a5" if i==len(paras)-1 and len(paras)>2 else "a3")
        inner='<div class="life">'+''.join(f'<p class="{cls(i)}">{e(x)}</p>' for i,x in enumerate(paras))+'</div>'
    else:
        inner=f'<div class="tag a1">Strange but true</div><div class="fact a2">{e(d["fact"])}</div><div class="joke a3">{e(d["joke"])}</div><div class="src">Source: {e(d["source"])}</div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{ANIM_CSS}</style></head><body><div class="c {d.get("_anim","")}" style="--bg:{bg};--ink:{ink};--mu:{mu};--ac:{ac}"><svg class="m" viewBox="0 0 1080 1350">{svg}</svg>{inner}{foot}</div></body></html>'
import subprocess, os, tempfile, re
def hl_html(d):
    import html as H
    h=H.escape(d["headline"])
    for w in d.get("red",[]): h=h.replace(H.escape(w),f"<em>{H.escape(w)}</em>",1)
    return h
async def render(pg,d):
    if d["kind"]=="tabloid": d["headline_html"]=hl_html(d)
    out=d["out"]
    if out.endswith(".mp4"):
        d["_anim"]="anim"; await pg.set_content(page(d)); await pg.wait_for_timeout(200)
        fps=24; dur=d.get("seconds",8); tmp=tempfile.mkdtemp()
        for f in range(int(fps*dur)):
            t=f*1000/fps
            await pg.evaluate("t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t}}",t)
            await pg.screenshot(path=f"{tmp}/f{f:04d}.png",type="png")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(fps),"-i",f"{tmp}/f%04d.png","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-shortest","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","64k","-movflags","+faststart",out],check=True)
        subprocess.run(["rm","-rf",tmp])
        d["_anim"]=""
        png=out[:-4]+".png"
    else:
        png=out
    await pg.set_content(page(d)); await pg.wait_for_timeout(150)
    await pg.screenshot(path=png,type="png")
async def main():
    items=json.load(open(sys.argv[1]))
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1350})
        for d in items: await render(pg,d)
        await b.close()
if __name__=="__main__": asyncio.run(main())
