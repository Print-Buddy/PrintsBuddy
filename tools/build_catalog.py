"""Build original vector poster artwork and crawlable collection pages offline."""
from pathlib import Path
from html import escape
from itertools import product
import math
import random
import os
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "catalog"
BASE = os.environ.get("PRINTBUDDY_BASE_URL", "https://print-buddy.github.io/PrintsBuddy/").rstrip("/") + "/"
GROUPS = [
 ("abstract","Abstract & geometric",["Orbit","Fold","Rhythm","Balance","Prism","Echo","Spectrum"]),
 ("nature","Nature & botanical",["Fern","Meadow","Monstera","Rainforest","Leaf study","Wildflower","Garden"]),
 ("mountains","Mountains & landscapes",["Summit","Alpine dawn","Desert ridge","Blue hills","Valley","Horizon","Highland"]),
 ("space","Space & astronomy",["Moonrise","Planet rings","Nebula","Eclipse","Starfield","Comet","Solar orbit"]),
 ("minimal","Minimalist & neutral",["Quiet lines","Still life","Arc","Solitude","Soft geometry","Calm","Negative space"]),
 ("retro","Retro & vintage",["Sunset drive","Disco","Daybreak","Analog","Seventies","Vinyl","Vintage waves"]),
 ("study","Study & motivation",["Keep learning","Make it count","Stay curious","Small steps","Create today","Focus","Begin again"]),
 ("tech","Technology & coding",["Circuit","Binary","Signal","Grid","Terminal","Data flow","Logic"]),
 ("music","Music & rhythm",["Sound wave","Frequency","Beat","Harmony","Pulse","Tempo","Resonance"]),
 ("campus","Campus & hostel life",["Room stories","Late night study","Campus days","Friendship","New chapter","Degree day","Memories"]),
 ("sports","Sports & movement",["Finish line","Momentum","Training","Sprint","Play on","Endurance","Motion"]),
 ("india","India-inspired geometry",["Jharokha","Stepwell","Lotus","Jaipur arches","Desert sun","Mandala","Festival light"]),
]
PALETTES = [
 ("Sage", "#e5e9d7","#245747","#8baa78"),("Midnight","#14233d","#e9d8a4","#6b91cb"),
 ("Terracotta","#f1d9c2","#823e2d","#d37b50"),("Ocean","#d9f0ee","#145c72","#56a5ab"),
 ("Monochrome","#f0eee8","#242424","#888888"),("Lavender","#ece4f5","#5b396b","#ae8fc5"),
 ("Amber","#f9e9bb","#69421b","#d38d31"),("Rose","#f5e1e1","#71384e","#cb8290"),
 ("Forest","#dce5cf","#223b2a","#79935f"),("Cobalt","#e1e8fd","#203f9a","#7699e6"),
 ("Sand","#f4e8d5","#674c35","#b9976d"),("Neon","#172c30","#e3ff8c","#f18bb9"),
]
def svg(group, motif, palette, seed):
    color, bg, fg, accent = palette
    r = random.Random(seed)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900"><title>{escape(motif)} — {color}</title><rect width="600" height="900" fill="{bg}"/>']
    def shape(s): parts.append(s)
    def circle(x,y,rad,c): shape(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}"/>')
    def path(d,c,stroke="none",w=0): shape(f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round"/>')
    if group in ("mountains","retro"):
        circle(r.randint(200,410),r.randint(190,330),r.randint(80,140),accent)
        for k in range(3):
            y=410+k*95
            path(f'M0 {y+125} L{r.randint(100,210)} {y-125} L{r.randint(290,410)} {y+30} L{r.randint(440,550)} {y-85} L600 {y+70} V760 H0Z',fg if k%2==0 else accent)
    elif group=="nature":
        for k in range(8):
            y=180+k*64
            side=(-1)**k
            path(f'M300 {y+100} Q{300+side*160} {y+20} {300+side*185} {y-40} Q{300+side*25} {y-25} 300 {y+100}Z',fg if k%2 else accent)
        path('M300 170 Q270 460 300 715','none',fg,5)
    elif group=="space":
        for k in range(50): circle(r.randint(40,560),r.randint(100,740),r.randint(1,5),fg)
        circle(300,390,125+seed%45,accent)
        shape(f'<ellipse cx="300" cy="390" rx="225" ry="62" fill="none" stroke="{fg}" stroke-width="12" transform="rotate(-28 300 390)"/>')
        circle(420,200,24,fg)
    elif group in ("music","tech"):
        for k in range(22):
            x=55+k*23
            h=r.randint(30,460)
            shape(f'<rect x="{x}" y="{400-h/2}" width="12" height="{h}" rx="6" fill="{fg if k%3 else accent}"/>')
        if group=="tech":
            for k in range(5):
                y=590+k*28
                path(f'M60 {y} H{r.randint(200,540)}','none',accent,4)
    elif group in ("study","campus"):
        circle(300,375,200,accent)
        shape(f'<rect x="125" y="195" width="350" height="365" rx="15" fill="{bg}" stroke="{fg}" stroke-width="5"/>')
        for k,word in enumerate(motif.upper().split()):
            shape(f'<text x="300" y="{330+k*65}" fill="{fg}" font-family="sans-serif" font-weight="bold" font-size="{min(54, 270//max(1,len(word)))}" text-anchor="middle">{escape(word)}</text>')
        for k in range(5): circle(250+k*25,510,5,fg)
    elif group=="india":
        for k in range(6):
            x=65+k*80
            path(f'M{x} 650 V370 Q{x+35} {180+k*13} {x+70} 370 V650Z',accent if k%2 else fg)
        for k in range(5):
            shape(f'<rect x="{45+k*18}" y="{115+k*18}" width="{510-k*36}" height="{650-k*36}" fill="none" stroke="{fg}" stroke-width="2"/>')
    elif group=="sports":
        for k in range(7):
            path(f'M{25+k*35} 730 L{250+k*35} 160 L{290+k*35} 160 L{65+k*35} 730Z',fg if k%2 else accent)
        circle(440,240,65,bg)
    else:
        for k in range(7):
            x=r.randint(110,490); y=r.randint(180,670); rad=r.randint(40,135)
            if (seed+k)%2: circle(x,y,rad,fg if k%3 else accent)
            else: shape(f'<rect x="{x-rad/2}" y="{y-rad/2}" width="{rad}" height="{rad}" fill="{accent}" transform="rotate({seed%90} {x} {y})"/>')
    shape(f'<text x="40" y="66" font-family="sans-serif" font-size="16" letter-spacing="4" fill="{fg}">PRINTBUDDY / ORIGINALS</text>')
    shape(f'<text x="40" y="820" font-family="sans-serif" font-size="32" font-weight="bold" fill="{fg}">{escape(motif)}</text>')
    shape(f'<text x="40" y="854" font-family="sans-serif" font-size="16" fill="{fg}">{escape(color)} / {seed:04d}</text></svg>')
    return "".join(parts)

def page(title, desc, body, prefix):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | PrintBuddy</title><meta name="description" content="{escape(desc)}"><link rel="stylesheet" href="{prefix}assets/css/printbuddy.css"></head><body class="pb"><a class="pb-skip" href="#main">Skip to content</a><header class="pb-header"><nav class="pb-nav" aria-label="Main navigation"><a class="pb-brand" href="{prefix}index.html">Print<span>Buddy.</span></a><div class="pb-links"><a href="{prefix}wall-of-buddy.html">Collections</a><a href="{prefix}custom-poster.html">Custom sizes</a><a href="{prefix}games.html">Arcade</a></div></nav></header><main id="main" class="pb-wrap">{body}</main><footer class="pb-footer"><div class="pb-wrap">PrintBuddy · Former student-run startup at MNIT Jaipur · Permanently closed · Catalog preview; printing availability not confirmed.</div></footer></body></html>'''

def main():
    OUT.mkdir(exist_ok=True)
    links=[]; count=0; urls=[]
    for slug,label,motifs in GROUPS:
        folder=OUT/slug; folder.mkdir(exist_ok=True)
        cards=[]
        for i,(motif,palette) in enumerate(product(motifs,PALETTES),1):
            count+=1
            name=f"{slug}-{i:03d}"
            (folder/f"{name}.svg").write_text(svg(slug,motif,palette,count),encoding="utf-8")
            title=f"{motif} · {palette[0]}"
            cards.append(f'<article class="pb-card"><img src="{name}.svg" width="600" height="900" loading="lazy" decoding="async" alt="{escape(title)} original vector poster"><h3>{escape(title)}</h3><p class="pb-meta">{name.upper()} · 2:3 vector art</p><a href="{name}.svg" download>Download SVG</a> · <a href="../../custom-poster.html?design={name}">Plan size</a></article>')
        body=f'<section class="pb-section"><p class="pb-kicker">Original artwork / 84 designs</p><h1>{escape(label)} posters</h1><p>Explore original vector art for hostel rooms, study spaces and wall collages. Designs are generated from original geometric templates in twelve color palettes. Print availability is not confirmed.</p><a href="../index.html">All collections</a></section><section class="pb-grid pb-gallery" aria-label="Poster designs">{"".join(cards)}</section>'
        (folder/"index.html").write_text(page(f"{label} wall posters",f"Browse 84 original {label.lower()} poster designs for hostel rooms, dorm walls and study spaces. Download scalable SVG artwork.",body,"../../"),encoding="utf-8")
        links.append(f'<article class="pb-card"><a href="{slug}/index.html"><img src="{slug}/{slug}-001.svg" loading="lazy" width="600" height="900" alt="{escape(label)} sample"><h2>{escape(label)}</h2></a><p>84 original poster variations</p></article>')
        urls.append(f"catalog/{slug}/index.html")
    assert count==1008
    body=f'<section class="pb-section"><p class="pb-kicker">12 collections · {count} designs</p><h1>Find your wall aesthetic.</h1><p>Original vector posters for student rooms and personal spaces, grouped by theme. Every design has a stable ID and a downloadable SVG. These are generated design variations, not licensed character or celebrity artwork.</p></section><section class="pb-grid">{"".join(links)}</section>'
    (OUT/"index.html").write_text(page("Original wall poster collections","Explore 1,008 original vector poster variations in 12 collections for hostel rooms, study walls and personal decor.",body,"../"),encoding="utf-8")
    public=["","wall-of-buddy.html","custom-poster.html","games.html","2048.html","snake.html","tic-tac-toe.html","arena.html","play.html","contact.html","catalog/index.html",*urls]
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    ET.register_namespace("",ns); root=ET.Element(f"{{{ns}}}urlset")
    for path in public:
        u=ET.SubElement(root,f"{{{ns}}}url"); ET.SubElement(u,f"{{{ns}}}loc").text=BASE+path
    ET.ElementTree(root).write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n",encoding="utf-8")
    print(f"Generated {count} original SVG posters, {len(urls)} category pages and sitemap.")
if __name__=="__main__":
    main()
