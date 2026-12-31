#!/usr/bin/env python3
"""Render an original, self-contained GitHub-safe animated SVG. Standard library only."""
import argparse, datetime as dt, html, json, os, re, urllib.request, urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET

def get(url, token=None):
    headers={"User-Agent":"yeichnicholas-founder-office"}
    if token: headers["Authorization"]="Bearer "+token
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=12) as r:
        return json.load(r)

def snapshot(activity_path):
    data={"contributions":"—","prs":"—","projects":"—","date":"Unavailable","commits":["Public activity unavailable"],"weather":"Weather unavailable","temperature":"—","night":False,"condition":"unknown"}
    try:
        tree=ET.parse(activity_path)
        ts=[(e.text or "").strip() for e in tree.iter() if e.tag.endswith("}text")]
        data.update(date=ts[1].replace(" UTC",""),contributions=ts[2],prs=ts[4],projects=ts[6])
    except (OSError, ET.ParseError, IndexError): pass
    now=dt.datetime.now(ZoneInfo("America/Chicago"))
    data["night"]=now.hour<7 or now.hour>=19
    try:
        weather=get("https://api.open-meteo.com/v1/forecast?latitude=27.8006&longitude=-97.3964&current=temperature_2m,weather_code,is_day&temperature_unit=fahrenheit&timezone=America%2FChicago")["current"]
        code=weather["weather_code"]
        condition="clear" if code==0 else "cloudy" if code<=48 else "rain"
        data.update(temperature=f'{round(weather["temperature_2m"])}°F',weather={"clear":"Clear skies","cloudy":"Cloudy skies","rain":"Precipitation"}[condition],night=not bool(weather["is_day"]),condition=condition)
    except Exception: pass
    try:
        events=get("https://api.github.com/users/yeichnicholas/events/public?per_page=50",os.getenv("GITHUB_TOKEN"))
        commits=[]
        for e in events:
            if e.get("type")=="PushEvent":
                repo=e["repo"]["name"].split("/",1)[-1]
                if repo not in commits: commits.append(repo)
        if commits: data["commits"]=commits[:4]
    except Exception: pass
    return data

def render(d):
    s=[]
    def add(x): s.append(x)
    def rect(x,y,w,h,c,extra=""): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')
    def path(p,c,extra=""): add(f'<path d="{p}" fill="{c}" {extra}/>')
    def text(x,y,t,size=6,c="#dce8e3",extra=""): add(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" {extra}>{html.escape(str(t))}</text>')
    def line(x,y,x2,y2,c,w=1): add(f'<path d="M{x} {y}H{x2}V{y2}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    def group(ex=""): add(f"<g {ex}>")
    def end(): add("</g>")
    def anim(attr, vals, dur): add(f'<animate attributeName="{attr}" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>')
    def dot(x,y,c): rect(x,y,2,2,c)
    night=d["night"]
    sky="#1d3b59" if night else "#81bdc8"
    ocean="#244d65" if night else "#287e8a"
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="640" viewBox="0 0 600 320" role="img" aria-labelledby="title desc">')
    add('<title id="title">The coastal founder studio of Nicholas Yeich</title><desc id="desc">Original pixel art office with GitHub activity, a coastal window, surfboard, dual monitors, and animated ocean.</desc>')
    add('<defs><clipPath id="card"><rect width="600" height="320" rx="11"/></clipPath><clipPath id="window"><rect x="43" y="64" width="258" height="126"/></clipPath><clipPath id="screen"><rect x="343" y="125" width="104" height="56"/></clipPath><clipPath id="feed"><rect x="462" y="148" width="92" height="23"/></clipPath><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#173746"/><stop offset="1" stop-color="#102633"/></linearGradient></defs>')
    group('clip-path="url(#card)" font-family="monospace" shape-rendering="crispEdges"')
    rect(0,0,600,320,"#0b2030")
    # header
    rect(0,0,600,39,"#102937");rect(0,38,600,1,"#345465")
    rect(15,13,5,5,"#7be4cc");rect(20,18,5,5,"#7be4cc");rect(15,23,5,5,"#7be4cc")
    text(33,18,"NICHOLAS YEICH",11,"#e5f0eb",'font-weight="bold" letter-spacing="1"')
    text(33,29,"COASTAL FOUNDER STUDIO",6,"#83a5ab",'letter-spacing="1.2"')
    group();rect(449,10,137,20,"#1a3b48");rect(455,17,4,4,"#7be4cc");anim("opacity","1;1;.55;1","3");end()
    text(465,22,"CORPUS CHRISTI, TX",7,"#d4e2df")
    # studio architecture
    rect(0,39,600,221,"url(#wall)");rect(0,236,600,7,"#19242b")
    for x in (17,323,577):rect(x,39,2,196,"#274552")
    rect(0,243,600,44,"#4b3833");rect(0,243,600,2,"#9a7255")
    for y in (258,272,285):rect(0,y,600,1,"#332b2b")
    for x in range(-240,900,65):path(f"M{x} 243h1l{(x-300)*.27} 44h-2Z","#372d2c")
    # panorama window casing
    rect(34,55,276,144,"#0b1822");rect(39,60,266,134,"#55747b");rect(43,64,258,126,sky)
    group('clip-path="url(#window)"')
    rect(43,64,258,126,sky)
    rect(43,111,258,10,"#a5c8c6" if not night else "#34546e")
    # sun or moon with pixel stepped outline
    if night:
        path("M230 77h16v4h5v18h-5v5h-16v-5h-5V81h5Z","#eecb9b")
        rect(238,78,14,10,sky)
        for x,y in [(68,78),(91,87),(114,73),(148,91),(180,74),(265,85),(286,73)]:dot(x,y,"#c4dee1")
    else:
        path("M230 76h16v4h6v18h-6v5h-16v-5h-6V80h6Z","#f8d58a")
        rect(230,95,16,3,"#efb473")
    # animated clouds
    group()
    path("M55 91h12v-5h13v-4h14v5h12v5h17v5H55Z","#d1e2d8" if not night else "#436378")
    path("M168 76h11v-4h15v5h12v5h-38Z","#bfd6d2" if not night else "#3c5a73")
    add('<animateTransform attributeName="transform" type="translate" values="0 0;9 0;0 0" dur="18s" repeatCount="indefinite"/>');end()
    rect(43,121,258,69,ocean)
    path("M43 126H102v-3h25v3h31v-2h65v3h78v3H43Z","#4d9ea2" if not night else "#32687e")
    for i,(x,y,w) in enumerate([(52,137,52),(138,132,47),(204,142,74),(81,153,54),(173,160,65),(47,170,37),(243,174,49)]):
        group();rect(x,y,w,2,"#98c6be" if not night else "#4c7481");rect(x+5,y+3,w-13,1,"#5ba7ab" if not night else "#416c83");add(f'<animateTransform attributeName="transform" type="translate" values="0 0;{7 if i%2 else -7} 0;0 0" dur="{5+i*.8}s" repeatCount="indefinite"/>');end()
    # dune strip
    path("M43 178h28v-4h23v4h32v6h33v-1h51v-4h48v-4h43v15H43Z","#c2a17c" if not night else "#675d62")
    path("M43 187h28v-3h52v3h53v-2h78v-2h47v7H43Z","#e0bc8d" if not night else "#81716d")
    if d["condition"]=="rain":
        group('opacity=".65"')
        for x in range(50,310,12):
            path(f"M{x} 76l-5 10h2l5-10Z","#d2e7e7")
            path(f"M{x-4} 109l-5 10h2l5-10Z","#d2e7e7")
        add('<animateTransform attributeName="transform" type="translate" values="0 0;-8 18;0 0" dur="1.4s" repeatCount="indefinite"/>');end()
    end()
    # mullions and ledge
    for x in (127,215):rect(x,64,4,126,"#38505a");rect(x,64,1,126,"#91a9a5")
    rect(43,119,258,3,"#466570");rect(34,194,276,5,"#728c8e");rect(30,199,284,4,"#233c48")
    # weather panel on window sill
    rect(51,166,100,18,"#102f3b",'opacity=".88"');text(56,174,d["temperature"],8,"#e1eee8",'font-weight="bold"');text(56,181,d["weather"][:25],5,"#b6d5ce")
    # tall surfboard with striped stringer
    path("M18 137h5l4 8v12l-5 91h-8l-5-91v-12l4-8Z","#0b1920")
    path("M17 139h5l3 8v12l-5 85h-6l-3-85v-12l3-8Z","#e5c294")
    path("M17 141h2v99h-2Z","#ab7850");path("M11 170h14l-1 10H12Z","#397d83");path("M12 182h12l-1 4H13Z","#78aea8")
    # shelf
    rect(330,52,236,35,"#102632");rect(330,86,236,4,"#a67b59");rect(336,90,225,2,"#091a22")
    # project books + award
    books=[(340,64,12,22,"#217966","L"),(354,60,13,26,"#a86947","U"),(369,67,10,19,"#647d96","Y"),(382,56,14,30,"#536b77","AI"),(398,61,11,25,"#b3955b","PM")]
    for x,y,w,h,c,t in books:
        rect(x,y,w,h,c);rect(x+2,y+2,1,h-4,"#d5bea1");text(x+w/2,y+10,t,5,"#f2e8d9",'text-anchor="middle"');rect(x+2,y+h-4,w-4,1,"#ead9ba")
    rect(430,78,23,8,"#6a4b32");rect(437,74,9,4,"#bba266");path("M432 60h20v11h-4v4h-12v-4h-4Z","#deb66b");rect(429,62,3,7,"#a78857");rect(452,62,3,7,"#a78857")
    # shelf wall framed brands
    rect(470,57,42,24,"#0b1e27");rect(472,59,38,20,"#223d48");path("M479 73l7-10v10Z","#b5e1d5");path("M487 64l6 9h-6Z","#e7d1a7");text(495,75,"U",6,"#d6eee6")
    rect(518,57,37,24,"#0b1e27");rect(520,59,33,20,"#193d3a");path("M526 64h7v3h-4v7h-3Z","#7be4cc");path("M535 70h8v4h-8Z","#7be4cc");text(546,75,"L",6,"#d6eee6")
    # pinned label wall
    text(331,104,"BUILD  /  OPERATE  /  SHIP",6,"#7fa8a9",'letter-spacing=".7"')
    # desk
    rect(315,207,254,7,"#0b1b22");rect(308,201,273,7,"#a57958");rect(308,201,273,2,"#c79b71");rect(320,214,10,57,"#24333a");rect(558,214,10,57,"#24333a")
    rect(321,268,20,4,"#19272f");rect(548,268,20,4,"#19272f")
    # left monitor 1
    rect(339,119,112,66,"#091b25");rect(341,121,108,62,"#536b73");rect(343,123,104,58,"#102831")
    group('clip-path="url(#screen)"')
    rect(343,123,104,9,"#23444b");text(347,129,"GITHUB / ACTIVITY",5,"#8fe6d2");dot(442,126,"#71d4b0")
    text(348,141,"CONTRIBUTIONS",5,"#9db7b6");text(348,152,d["contributions"],13,"#c0ece0",'font-weight="bold"')
    text(348,162,d["prs"]+" MERGED PRs",6,"#e8d1a2")
    text(348,172,d["projects"]+" ACTIVE REPOS",5.5,"#b0c9cc")
    rect(405,138,36,1,"#30545b")
    text(405,146,"SYNC",5,"#9db7b6")
    rect(433,142,4,4,"#7be4cc")
    text(405,156,"DATA",5,"#9db7b6")
    rect(433,152,4,4,"#7be4cc")
    end()
    rect(389,185,12,12,"#586b70");rect(376,197,38,3,"#52636b")
    # right monitor with project status and public pushes
    rect(458,119,100,66,"#0a1a24");rect(460,121,96,62,"#536b73");rect(462,123,92,58,"#112c36")
    rect(462,123,92,9,"#244650");text(466,129,"PUBLIC PUSHES",5.5,"#a8e2d6")
    text(466,142,"LATEST REPOSITORIES",5,"#9eb6bd")
    group('clip-path="url(#feed)"')
    names=[str(n)[:19] for n in d["commits"]]
    if not names:names=["No recent public pushes"]
    for j,n in enumerate(names):text(466,154+j*9,"› "+n,5.5,"#d1e7df")
    if len(names)>2:add(f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -{(len(names)-2)*9};0 -{(len(names)-2)*9};0 0" dur="12s" repeatCount="indefinite"/>')
    end();rect(463,173,90,8,"#173b43");text(466,179,"PUBLIC DATA ONLY",5,"#6f9d9d")
    rect(503,185,10,12,"#586b70");rect(489,197,36,3,"#52636b")
    # keyboard, Mac mini and mug
    path("M363 195h48l5 5h-58Z","#b1b6b0");rect(365,196,46,1,"#596a6e")
    for x in range(366,412,5):rect(x,198,3,1,"#667779")
    rect(532,193,18,8,"#abb8b7");rect(532,193,18,1,"#e1e7dd");dot(546,197,"#7be4cc")
    rect(425,192,8,9,"#d2a575");rect(433,193,3,5,"#d2a575");rect(434,194,1,3,"#644d43")
    group('opacity=".7"');path("M427 188h2v-4h-1v-3h2v4h-1v3h2v3h-4Z","#e6ddd0");anim("opacity",".1;.7;.1","3.5");add('<animateTransform attributeName="transform" type="translate" values="0 2;0 -4;0 -7" dur="3.5s" repeatCount="indefinite"/>');end()
    # task light
    rect(323,197,13,4,"#9b846f");rect(327,172,2,25,"#b9aa92");path("M321 172h14l4 7h-22Z","#cbaa78");rect(319,179,17,2,"#f4d696")
    # desk chair
    path("M428 221h32v5h5v25h-42v-25h5Z","#0d2028");rect(431,224,26,21,"#34575c");rect(434,227,20,15,"#3e676b");rect(442,251,5,15,"#202d32");rect(421,266,47,3,"#14262e");rect(423,269,5,3,"#0d1a20");rect(461,269,5,3,"#0d1a20")
    # plant left of desk
    rect(267,228,20,15,"#a6654b");rect(265,224,24,5,"#c38460");rect(276,196,2,29,"#51775f")
    path("M277 210h-9v-4h-7v-9h9v4h7ZM277 202h6v-8h8v-8h4v15h-7v5h-11ZM277 220h9v-5h8v-8h-9v5h-8ZM277 216h-9v-6h-8v-6h-5v9h8v7h14Z","#68a88a")
    # stack of project notebooks on low bench
    rect(82,222,150,6,"#a57958");rect(88,228,5,18,"#263d43");rect(222,228,5,18,"#263d43")
    rect(96,215,37,7,"#3b756b");rect(97,216,35,2,"#baccb7");rect(101,208,27,7,"#ac7653");rect(102,209,25,2,"#edcf9d");rect(148,207,32,15,"#172f3a");rect(150,209,28,11,"#4b6c72");text(164,216,"NOTES",5,"#d4e5d9",'text-anchor="middle"')
    # sleepy ginger cat on the bench, with subtly animated breathing and Z
    path("M195 214h7v-5h18v3h9v7h-5v3h-29Z","#1b292a")
    group()
    path("M194 214h7v-4h17v2h8v6h-5v3h-27Z","#c68654")
    rect(202,211,3,3,"#945b3e");rect(210,211,3,3,"#945b3e")
    path("M191 213h3v-4h4v4h5v6h-13v-4h1Z","#e1ac70")
    rect(193,216,2,1,"#493d36");rect(198,216,2,1,"#493d36")
    path("M219 217h6v-3h3v5h-4v2h-5Z","#e1ac70")
    add('<animateTransform attributeName="transform" type="translate" values="0 0;0 -.6;0 0" dur="3.2s" repeatCount="indefinite"/>');end()
    group();text(211,204,"z",5,"#a9c4c2");text(216,199,"z",6,"#a9c4c2");anim("opacity",".15;1;.15","4");end()
    # rug, floor accent
    path("M155 253h127l27 28H126Z","#254f55");path("M158 255h121l23 23H135Z","#448087");path("M165 259h108l10 12H151Z","#2b6067");path("M179 261h11l-7 7h-11ZM211 261h12v7h-12ZM245 261h11l7 7h-11Z","#9cc6b9")
    # footer
    rect(0,287,600,33,"#0c2331");rect(0,287,600,1,"#416573")
    rect(15,300,4,4,"#7be4cc");text(24,305,"UNDERSAIL",7,"#dceae5",'font-weight="bold"');rect(88,300,4,4,"#7be4cc");text(97,305,"LEASELOOM",7,"#dceae5",'font-weight="bold"')
    text(200,305,"PRODUCT  •  OPERATIONS  •  AI AGENTS",6,"#87a7ad")
    text(585,305,"DATA: "+str(d["date"]),6,"#9eb7ba",'text-anchor="end"')
    end();add("</svg>")
    return "".join(s)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--activity",default="activity.svg");p.add_argument("--output",default="founder-office.svg")
    p.add_argument("--preview",action="store_true")
    a=p.parse_args()
    d=({"contributions":"17,814","prs":"475+","projects":"6","date":"2026-12-30","commits":["Preview only","Live on publish"],"temperature":"—","weather":"Weather preview","night":False,"condition":"clear"} if a.preview else snapshot(a.activity))
    Path(a.output).write_text(render(d),encoding="utf-8")
if __name__=="__main__":main()
