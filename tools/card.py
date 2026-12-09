"""UU card maker. Usage: python3 card.py items.json
import html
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
.hl.ph{font-size:76px;margin-top:10px}.take.ph{font-size:36px}
.pic{margin-top:22px;position:relative}.pic img{display:block;width:100%;height:330px;object-fit:cover;border:3px solid #111}
.pic .cr{font:italic 400 19px 'Lora',serif;margin-top:6px;opacity:.8}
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
.body{position:relative;margin-top:22px;font:500 30px/1.4 'Inter';color:#2A241C}.hl.hb{font-size:78px}.hl.hb.ph{font-size:64px}.body.ph{font-size:28px;margin-top:18px}.ph+.rule,.rule.ph{margin:26px 0 22px}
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
.tb .tfoot .s{font:500 22px 'Inter';max-width:620px;text-align:right;margin-left:24px}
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
GN_CSS="""
.gn{width:1080px;height:1350px;position:relative;overflow:hidden;background:radial-gradient(circle at 20% 10%,#3B2A86,transparent 55%),radial-gradient(circle at 90% 95%,#0E7C86,transparent 50%),#1D1442;color:#fff;padding:70px 70px 0}
.gn .conf{position:absolute;inset:0}
.gn .top{position:relative;display:flex;align-items:center;justify-content:space-between}
.gn .pill{background:#FFD23F;color:#1D1442;font:900 34px 'Archivo Black';padding:14px 30px;border-radius:999px;letter-spacing:1px}
.gn .room{font:700 24px 'Inter';letter-spacing:3px;text-transform:uppercase;color:#B9A8FF}
.gn .ttl{position:relative;margin-top:80px;font:400 124px/1 'Archivo Black';letter-spacing:-2px}
.gn .ttl em{font-style:normal;color:#FF5DA2}
.gn .sub{position:relative;margin-top:20px;font:600 38px 'Inter';color:#CFC4FF}
.gn .pr{position:relative;margin-top:80px;font:800 80px/1.12 'Inter';letter-spacing:-1px;text-wrap:balance}
.gn.long .pr{font-size:66px}
.gn .opts{position:relative;margin-top:60px;display:grid;gap:38px}
.gn .opt{display:flex;gap:28px;align-items:center;background:#fff;color:#1D1442;border-radius:32px;padding:38px 36px;box-shadow:0 10px 0 rgba(0,0,0,.35)}
.gn .opt .l{flex:none;min-width:110px;height:110px;padding:0 14px;border-radius:22px;display:flex;align-items:center;justify-content:center;font:400 56px/1 'Archivo Black';background:#FFD23F;color:#1D1442}
.gn .opt:nth-child(2) .l{background:#FF5DA2;color:#fff}.gn .opt:nth-child(3) .l{background:#22C7D4;color:#1D1442}
.gn .opt .h{font:800 54px/1.12 'Inter';letter-spacing:-.5px;text-wrap:balance}
.gn:not(.hasopt) .pr{font-size:96px;margin-top:110px}.gn.three .ttl{font-size:100px;margin-top:56px}.gn.three .pr{margin-top:36px;font-size:60px}.gn.three .opts{margin-top:36px;gap:28px}.gn.three .opt{padding:26px 32px}.gn.three .opt .h{font-size:46px}.gn.three .opt .l{min-width:96px;height:96px}
.gn.hasopt .pr{margin-top:56px}.gn.hasopt.long .pr{font-size:60px}
.gn .gfoot{position:absolute;left:70px;right:70px;bottom:64px;display:flex;justify-content:space-between;align-items:center;border-top:3px solid rgba(255,255,255,.25);padding-top:18px;font:700 28px 'Inter'}
.gn .gfoot .s{font:800 26px 'Inter';color:#FFD23F}
"""
ED_CSS="""
.ed .strip span:first-child{color:#8E2A1B}
.ed .list{position:relative;margin-top:30px;display:grid;gap:26px}
.ed .it{border-bottom:1px solid rgba(22,19,16,.35);padding-bottom:20px}
.ed .it .k{font:700 20px 'Inter';letter-spacing:2.5px;text-transform:uppercase;color:#8E2A1B}
.ed .it .h{font:400 50px/1.05 'Anton';text-transform:uppercase;margin-top:6px;text-wrap:balance}
.ed .it .t{font:italic 500 28px/1.3 'Lora';margin-top:8px;color:#2A241C}
"""
AQ_CSS="""
.aq{width:1080px;height:1350px;position:relative;overflow:hidden;padding:70px 80px 150px;display:flex;flex-direction:column;justify-content:center;background:radial-gradient(circle at 85% 8%,#2B3A78 0,#141A3A 45%,#0B0F24 100%);color:#F4F1FF;font-family:'Inter'}
.aq .stars{position:absolute;inset:0}
.aq .top{position:relative;display:flex;align-items:center;gap:22px}
.aq .pill{white-space:nowrap;font:400 40px/1 'Archivo Black';letter-spacing:1px;background:var(--pb);color:var(--pf);padding:16px 26px 14px;border-radius:16px}
.aq .sub{font:600 26px 'Inter';color:var(--sb)}
.aq .q{position:relative;margin-top:44px;font:800 58px/1.13 'Inter';letter-spacing:-1px;text-wrap:balance}
.aq .lbl{position:relative;margin-top:40px;font:800 24px 'Inter';letter-spacing:3px;text-transform:uppercase;color:var(--ac)}
.aq .pts{position:relative;margin-top:18px;display:grid;gap:18px}
.aq .pt{display:flex;gap:22px;align-items:flex-start;font:500 33px/1.3 'Inter';color:var(--bd)}
.aq .pt .n{flex:none;width:52px;height:52px;border-radius:50%;background:var(--pb);color:var(--pf);font:800 28px/52px 'Inter';text-align:center;margin-top:-4px}

.aq .pl{position:relative;margin-top:36px;font:800 44px/1.2 'Inter';color:var(--ac);white-space:pre-line}
.aq .afoot{position:absolute;left:80px;right:80px;bottom:56px;display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid currentColor;padding-top:16px;font:700 28px 'Inter';opacity:.8}
.aq .afoot .s{font:500 21px 'Inter';max-width:560px;text-align:right}
.aq .pic{margin-top:30px;width:100%;align-self:stretch}.aq .pic img{width:100%;height:290px;border:none;border-radius:0;box-shadow:0 10px 30px rgba(0,0,0,.35)}.aq .pic .cr{display:none}
.aq.cl{padding-top:56px}.aq.cl .q{margin-top:30px;font-size:50px}.aq.cl .lbl{margin-top:28px}.aq.cl .pts{gap:14px}.aq.cl .pt{font-size:30px}.aq.cl .pl{margin-top:26px;font-size:40px}
"""
AL_CSS="""
.al{width:1080px;height:1350px;position:relative;overflow:hidden;padding:0 80px;display:flex;flex-direction:column;justify-content:center;background:radial-gradient(circle at 20% 0%,#5A0C12 0,#24070A 55%,#120406 100%);color:#fff;font-family:'Inter'}
.al .bar{position:absolute;left:0;right:0;top:0;height:120px;background:#D7141E;display:flex;align-items:center;gap:22px;padding:0 80px;box-shadow:0 8px 0 rgba(0,0,0,.35)}
.al .bar b{font:400 64px/1 'Archivo Black';letter-spacing:3px}
.al .bar .dot{width:30px;height:30px;border-radius:50%;background:#fff;animation:pulse 1s ease-in-out infinite}
.al .bar span{margin-left:auto;font:800 26px 'Inter';letter-spacing:4px;opacity:.9}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.25;transform:scale(.7)}}
.al .src0{font:800 26px 'Inter';letter-spacing:4px;color:#FF6B72;text-transform:uppercase}
.al .h{margin-top:26px;font:800 82px/1.08 'Inter';letter-spacing:-1.5px;text-wrap:balance}
.al .body{margin-top:26px;font:400 34px/1.42 'Inter';color:#F1D9DA}.al .h.hb{font-size:68px}.al .body+.dev{margin-top:40px}
.al .dev{margin-top:54px;border-left:8px solid #D7141E;padding:6px 0 6px 30px}
.al .dev .k{font:800 26px 'Inter';letter-spacing:4px;color:#FF6B72;text-transform:uppercase}
.al .dev p{margin-top:12px;font:500 46px/1.25 'Inter';color:#F4DADB;white-space:pre-line}
.al .ticker{position:absolute;left:0;right:0;bottom:120px;height:64px;background:#fff;color:#120406;overflow:hidden;display:flex;align-items:center}
.al .ticker .t{white-space:nowrap;font:800 28px 'Inter';letter-spacing:1px;padding-left:40px}
.al .afoot{position:absolute;left:80px;right:80px;bottom:44px;display:flex;justify-content:space-between;font:700 28px 'Inter';opacity:.8}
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
.anim .i1{animation:up .5s ease-out 1.0s both}.anim .i2{animation:up .5s ease-out 1.6s both}.anim .i3{animation:up .5s ease-out 2.2s both}.anim .i4{animation:up .5s ease-out 2.8s both}.anim .i5{animation:up .5s ease-out 3.4s both}.anim .aq .i1{animation-delay:1.8s}.anim .aq .i2{animation-delay:2.8s}.anim .aq .i3{animation-delay:3.8s}.anim .aq .i4{animation-delay:4.8s}.anim .aq .a5{animation-delay:6s}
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
.src{position:absolute;left:100px;right:100px;bottom:150px;font:500 26px 'Inter';color:var(--mu)}
.c .pic{margin:0 0 40px;width:100%}.c .pic img{width:100%;height:340px;border:none;border-radius:0;box-shadow:0 10px 30px rgba(0,0,0,.3)}.c .pic .cr{display:none}
.c.cl .fact{font-size:56px}.c.cl .joke{margin-top:34px;font-size:38px}
.tb .photo .pic{position:absolute;inset:0;margin:0}.tb .photo .pic img{width:100%;height:100%;object-fit:cover;border:none;filter:grayscale(1) contrast(1.3)}.tb .photo .pic .cr{display:none}"""
def photo_html(d):
    """Optional real photo on a news card: d['photo'] = local image path, d['credit'] = credit line (public-domain or free-to-use images only)."""
    if not d.get("photo"): return ""
    import base64,mimetypes
    mt=mimetypes.guess_type(d["photo"])[0] or "image/jpeg"
    b=base64.b64encode(open(d["photo"],"rb").read()).decode()
    return f'<div class="pic a3"><img src="data:{mt};base64,{b}"><div class="cr">{html.escape(d.get("credit",""))}</div></div>'

def page(d):
    e=html.escape; bg,ink,mu,ac,svg=THEMES[d.get("theme","coffee")]
    if d["kind"] in ("play","game"):
        if d["kind"]=="game":
            d=dict(d); d.update(title="Real or [Unbound?]",sub="One is true. One I made up.",prompt="Which one is real?",options=[{"l":"A","t":d["a"]},{"l":"B","t":d["b"]}],cta="Reply A or B. Answer tonight.")
        opts=''.join(f'<div class="opt"><div class="l">{e(o["l"])}</div><div class="h">{e(o["t"])}</div></div>' for o in d.get("options",[]))
        opts=f'<div class="opts a6">{opts}</div>' if opts else ''
        title=e(d["title"]).replace("[","<em>").replace("]","</em>")
        xc=("hasopt " if d.get("options") else "")+("long " if len(d["prompt"])>48 else "")+("three " if len(d.get("options",[]))>2 else "")
        import random as _r; rr=_r.Random(len(d["prompt"])); cols=["#FFD23F","#FF5DA2","#22C7D4","#B9A8FF","#ffffff"]
        conf=''.join(f'<rect x="{rr.randint(0,1080)}" y="{rr.randint(0,1350)}" width="{rr.randint(8,18)}" height="{rr.randint(18,34)}" rx="4" fill="{rr.choice(cols)}" opacity="{rr.uniform(.18,.45):.2f}" transform="rotate({rr.randint(0,180)})"/>' for _ in range(46))
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{GN_CSS}{ANIM_CSS}</style></head><body><div class="gn {xc}{d.get("_anim","")}"><svg class="conf" viewBox="0 0 1080 1350">{conf}</svg><div class="top a1"><span class="pill">GAME NIGHT</span><span class="room">Just for fun</span></div><div class="ttl a1">{title}</div><div class="sub a1">{e(d.get("sub",""))}</div><div class="pr a2">{e(d["prompt"])}</div>{opts}<div class="gfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">{e(d["cta"])}</span></div></div></body></html>'
    if d["kind"]=="edition":
        items=''.join(f'<div class="it i{i+1}"><div class="k">{e(x.get("kicker",""))}</div><div class="h">{e(x["headline"])}</div><div class="t">{e(x["take"])}</div></div>' for i,x in enumerate(d["items"][:5]))
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{NEWS_CSS}{ED_CSS}{ANIM_CSS}</style></head><body><div class="np ed {d.get("_anim","")}"><div class="mast a1"><h1>The Unbridled Times</h1><div class="motto">All the news I got out of bed for</div></div><div class="strip a1"><span>Sunday Edition</span><span>{e(d["date"])}</span></div><div class="list">{items}</div><div class="nfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">The week, in case you were napping</span></div></div></body></html>'
    if d["kind"]=="alert":
        src=d.get("source","me"); tick=e(d.get("ticker",("REPORTED BY "+src.upper()+"  •  " if d.get("source") else "MORE AT 11  •  NOBODY ASKED  •  SHE IS FINE  •  PROBABLY  •  ")))*4
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{AL_CSS}{ANIM_CSS}</style></head><body><div class="al {d.get("_anim","")}"><div class="bar a1"><div class="dot"></div><b>BREAKING</b><span>UNBOUND ALERT</span></div><div class="src0 a1">{e(d.get("label","Live from the couch"))}</div><div class="h a2{' hb' if d.get('body') else ''}">{e(d["headline"])}</div>{('<div class="body a3">'+e(d['body'])+'</div>') if d.get('body') else ''}<div class="dev a5"><div class="k">{e(d.get("dev_label","Developing"))}</div><p>{e(d["dev"])}</p></div><div class="ticker a1"><div class="t">{tick}</div></div><div class="afoot a1"><span><b>X</b> @unbridldUnbound</span><span>Sources: {e(src)}</span></div></div></body></html>'
    if d["kind"]=="ask":
        SER={"3am":("radial-gradient(circle at 85% 8%,#2B3A78 0,#141A3A 45%,#0B0F24 100%)","#FFC94A","#141A3A","#FFC94A","#2E3B80","#F4F1FF","#E3E6FA","#AEB6E8","3 A.M. QUESTIONS","Asked instead of sleeping","stars"),
             "friend":("linear-gradient(160deg,#FFE3EC 0,#FFD0DE 100%)","#2B1630","#FFE3EC","#C2185B","#2B1630","#2B1630","#4A2D4F","#8A5A78","ASKING FOR A FRIEND","The friend is me","hearts"),
             "couch":("linear-gradient(170deg,#3B2416 0,#24150C 100%)","#FF8A3D","#24150C","#FFB067","#5A3622","#FFF3E6","#F1DDC8","#C9A88C","COUCH QUESTIONS","Answered without getting up","dots"),
             "nobody":("linear-gradient(165deg,#E9F7C8 0,#CDEB8B 100%)","#18300F","#E9F7C8","#2E7D32","#18300F","#18300F","#2C4421","#55703F","QUESTIONS NOBODY ASKED","Answered anyway","grid")}
        bg,pb,pf,acc,nb,ink,body,subc,label,subt,deco=SER[d.get("series","3am")]
        d=dict(d); d.setdefault("sub",subt)
        import random as _r; rr=_r.Random(len(d["question"]))
        if deco=="stars": stars=''.join(f'<circle cx="{rr.randint(0,1080)}" cy="{rr.randint(0,1350)}" r="{rr.uniform(1,3):.1f}" fill="#fff" opacity="{rr.uniform(.15,.6):.2f}"/>' for _ in range(70))+'<circle cx="1010" cy="62" r="34" fill="#FFE9A8" opacity=".9"/><circle cx="994" cy="52" r="31" fill="#18204A"/>'
        elif deco=="hearts": stars=''.join(f'<text x="{rr.randint(0,1040)}" y="{rr.randint(40,1350)}" font-size="{rr.randint(26,60)}" fill="#E57FA3" opacity="{rr.uniform(.12,.3):.2f}" transform="rotate({rr.randint(-25,25)})">&#9829;</text>' for _ in range(26))
        elif deco=="dots": stars=''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="#FF8A3D" opacity=".08"/>' for x in range(20,1080,48) for y in range(20,1350,48))
        else: stars=''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="1350" stroke="#2E7D32" stroke-width="1" opacity=".1"/>' for x in range(0,1080,54))+''.join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="#2E7D32" stroke-width="1" opacity=".1"/>' for y in range(0,1350,54))
        pts=''.join(f'<div class="pt i{i+1}"><div class="n">{i+1}</div><div>{e(x)}</div></div>' for i,x in enumerate(d["points"][:5]))
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{AQ_CSS}{ANIM_CSS}</style></head><body><div class="aq{' cl' if d.get('photo') else ''} {d.get("_anim","")}" style="background:{bg};color:{ink};--pb:{pb};--pf:{pf};--ac:{acc};--nb:{nb};--bd:{body};--sb:{subc}"><svg class="stars" viewBox="0 0 1080 1350">{stars}</svg><div class="top a1"><span class="pill"{' style="font-size:32px"' if len(label)>18 else ''}>{label}</span><span class="sub">{e(d["sub"])}</span></div>{photo_html(d).replace('pic a3','pic a1')}<div class="q a2">{e(d["question"])}</div><div class="lbl a1">The actual answer</div><div class="pts">{pts}</div><div class="pl a5">{e(d["punch"])}</div><div class="afoot a1"><span><b>X</b> @unbridldUnbound</span><span class="s">Sources: {e(d["source"])}</span></div></div></body></html>'
    foot='<div class="foot"><b>X</b> @unbridldUnbound</div>'
    if d["kind"]=="tabloid":
        burst='<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><polygon fill="#FFD400" stroke="#111" stroke-width="1.5" points="'+' '.join(f"{50+(48 if i%2==0 else 34)*__import__('math').cos(i*3.14159/12):.1f},{50+(48 if i%2==0 else 34)*__import__('math').sin(i*3.14159/12):.1f}" for i in range(24))+'"/></svg>'
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{TAB_CSS}{ANIM_CSS}</style></head><body><div class="tb {d.get("_anim","")}"><div class="band a1"><h1>Oddity Unbound</h1><small>The world’s most believable tabloid*</small></div><div class="burst a4">{burst}<span>{e(d.get("burst","TRUE!"))}</span></div><div class="hl a2">{d["headline_html"]}</div><div class="row"><div class="a3"><div class="photo">{photo_html(d).replace("pic a3","pic") if d.get("photo") else '<div class="em">'+e(d.get("emoji",""))+'</div>'}</div><div class="cap">{e(d.get("caption","Photo: an artist’s best guess"))}</div></div><div class="body a5"><b>{e(d["fact"])}</b><p>{e(d["joke"])}</p></div></div><div class="tfoot a1"><span><b>X</b> @unbridldUnbound</span><span class="s">*It’s true. Source: {e(d["source"])}</span></div></div></body></html>'
    if d["kind"]=="news":
        return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{NEWS_CSS}{ANIM_CSS}</style></head><body><div class="np {d.get("_anim","")}"><div class="mast a1"><h1>The Unbridled Times</h1><div class="motto">All the news I got out of bed for</div></div><div class="strip a1"><span>{e(d["date"])}</span><span>Late edition, as usual</span></div><div class="kick a2">{e(d.get("kicker","Today"))}</div><div class="hl a2{' ph' if d.get('photo') else ''}{' hb' if d.get('body') else ''}">{e(d["headline"])}</div>{photo_html(d)}{('<div class="body a3'+(' ph' if d.get('photo') else '')+'">'+e(d['body'])+'</div>') if d.get('body') else ''}<div class="rule a3"></div><div class="take a3{' ph' if d.get('photo') else ''}">{e(d["take"])}</div><div class="nfoot a5"><span><b>X</b> @unbridldUnbound</span><span class="s">Reported by {e(d["source"])}</span></div></div></body></html>'
    if d["kind"]=="life":
        paras=d["text"].split("\n\n")
        cls=lambda i:"a2" if i==0 else ("a5" if i==len(paras)-1 and len(paras)>2 else "a3")
        n=sum(len(x) for x in paras); fs=92 if n<70 else 80 if n<120 else 70 if n<170 else 62 if n<220 else 56
        # the whole joke is on the card (posts go out with no caption): setup a little smaller, punchline full size
        st=lambda i:'' if i==len(paras)-1 or len(paras)==1 else ' style="font-size:.8em;font-weight:500;opacity:.82"'
        inner=f'<div class="life" style="font-size:{fs}px">'+''.join(f'<p class="{cls(i)}"{st(i)}>{e(x)}</p>' for i,x in enumerate(paras))+'</div>'
    else:
        inner=f'<div class="tag a1">Strange but true</div>{photo_html(d).replace("pic a3","pic a1")}<div class="fact a2">{e(d["fact"])}</div><div class="joke a3">{e(d["joke"])}</div><div class="src">Source: {e(d["source"])}</div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{ANIM_CSS}</style></head><body><div class="c{' cl' if d.get('photo') and d['kind']!='life' else ''} {d.get("_anim","")}" style="--bg:{bg};--ink:{ink};--mu:{mu};--ac:{ac}"><svg class="m" viewBox="0 0 1080 1350">{svg}</svg>{inner}{foot}</div></body></html>'
import subprocess, os, tempfile, re
def hl_html(d):
    import html as H
    h=H.escape(d["headline"])
    for w in d.get("red",[]): h=h.replace(H.escape(w),f"<em>{H.escape(w)}</em>",1)
    return h
async def render(pg,d):
    if d["kind"]=="tabloid": d["headline_html"]=hl_html(d)
    out=d["out"]
    clip=d.get("clip"); box=None
    if clip:   # a free-to-use video clip (e.g. NASA) plays inside the photo slot
        fr=tempfile.mktemp(suffix=".jpg")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(d.get("clip_start",0)),"-i",clip,"-frames:v","1",fr],check=True)
        d["photo"]=fr
    if out.endswith(".mp4"):
        png=out[:-4]+".png"
        await pg.set_content(page(d)); await pg.wait_for_timeout(150)
        if clip:
            box=await pg.evaluate("()=>{const r=document.querySelector('.pic img').getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]}")
        await pg.screenshot(path=png,type="png")   # finished card: the still, and the video's opening frame
        d["_anim"]="anim"; await pg.set_content(page(d)); await pg.wait_for_timeout(200)
        fps=24; dur=d.get("seconds",8); hold=d.get("hold",1.5); fade=0.3; tmp=tempfile.mkdtemp()
        for f in range(int(fps*dur)):
            t=f*1000/fps
            await pg.evaluate("t=>{for(const a of document.getAnimations()){a.pause();a.currentTime=t}}",t)
            await pg.screenshot(path=f"{tmp}/f{f:04d}.png",type="png")
        # open on the finished card (so previews always show words), fade into the animation, end on the finished card
        subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate",str(fps),"-t",str(hold),"-i",png,"-framerate",str(fps),"-i",f"{tmp}/f%04d.png","-f","lavfi","-i","anullsrc=r=44100:cl=stereo",
            "-filter_complex",f"[0:v]format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration={d.get('read_hold', 10 if d['kind'] in ('news','alert','ask','edition','tabloid') else 5)}[b];[a][b]xfade=transition=fade:duration={fade}:offset={hold-fade}[v]",
            "-map","[v]","-map","2:a","-shortest","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","64k","-movflags","+faststart",out],check=True)
        subprocess.run(["rm","-rf",tmp])
        if clip and box:
            x,y,w,h=box; base=out[:-4]+"_base.mp4"; os.replace(out,base)
            subprocess.run(["ffmpeg","-y","-loglevel","error","-i",base,"-stream_loop","-1","-ss",str(d.get("clip_start",0)),"-i",clip,
                "-filter_complex",f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps=24{',hue=s=0,eq=contrast=1.3' if d['kind']=='tabloid' else ''}[c];[0:v][c]overlay={x}:{y}:shortest=1[v]",
                "-map","[v]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out],check=True)
            os.remove(base)
        d["_anim"]=""
        return
    await pg.set_content(page(d)); await pg.wait_for_timeout(150)
    await pg.screenshot(path=out,type="png")
async def main():
    items=json.load(open(sys.argv[1]))
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1350})
        for d in items: await render(pg,d)
        await b.close()
if __name__=="__main__": asyncio.run(main())
