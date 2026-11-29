"""Build a real open-access artwork catalog from a pinned NGA dataset.
No artwork is fabricated or downloaded in bulk; images are loaded lazily from the source.
"""
import csv, json, re, os, tempfile, urllib.request, time, unicodedata
from pathlib import Path
from collections import Counter, defaultdict
from html import escape
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"poster-library"
REV="343e6d65fc7d3e8f7ab6465af6e1a93ea30d8f38"
DATA=f"https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/{REV}/data/"
TARGET=20000
SIZE=48
BASE=os.environ.get("PRINTBUDDY_BASE_URL","https://print-buddy.github.io/PrintsBuddy/").rstrip("/")+"/"
CATEGORIES=[
 ("vintage","Vintage posters & prints",r"\b(poster|advertisement|advertising|broadsheet|playbill|placard|billboard|lithograph)\b"),
 ("nature","Nature & botanicals",r"\b(flower|flowers|botanical|garden|rose|roses|plant|tree|trees|forest|leaves|bird|birds|butterfl|insect|animal|animals|horse|horses|cat|dog)\w*\b"),
 ("landscape","Landscapes & travel",r"\b(landscape|mountain|mountains|river|lake|ocean|sea|coast|beach|valley|sunset|sunrise|harbor|harbour|view|village|city|street|architecture|bridge|building)\b"),
 ("japanese","Japanese & Asian art",r"\b(japan|japanese|hokusai|hiroshige|utamaro|asia|asian|chinese|china|india|indian|ukiyo|woodblock)\b"),
 ("abstract","Abstract & decorative",r"\b(abstract|geometric|pattern|ornament|decorative|design|composition|modernism)\b"),
 ("photo","Photography",r"\b(photograph|photographic|gelatin silver|daguerreotype|albumen|cyanotype)\b"),
 ("portrait","Portraits & character studies",r"\b(portrait|self.portrait|head of|figure|study of|woman|man|girl|boy)\b"),
 ("myth","Mythology & spiritual",r"\b(mythology|mythological|angel|saint|buddha|deity|madonna|christ|venus|apollo|allegory|religious)\b"),
 ("still","Still life & everyday art",r"\b(still life|fruit|vase|interior|table|book|music|musician|dance)\b"),
 ("classic","Classic art & illustrations",r".*")
]
def get_file(name,dest):
    for attempt in range(3):
        try:
            req=urllib.request.Request(DATA+name,headers={"User-Agent":"PrintBuddy-open-access-catalog/1.0"})
            with urllib.request.urlopen(req,timeout=90) as r, dest.open("wb") as f:
                while block:=r.read(1024*1024): f.write(block)
            return
        except Exception:
            if attempt==2: raise
            time.sleep(2**attempt)
def rows(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            yield {k.lower(): (v or "").strip() for k,v in row.items() if k is not None and isinstance(v,str)}
def clean(s,n=220):
    return " ".join(s.replace("_","").split())[:n]
def iiif(s):
    u=urlsplit(s)
    if u.scheme=="https" and u.hostname in ("api.nga.gov","images.nga.gov","media.nga.gov") and u.path and not u.query and not u.fragment:
        return s.rstrip("/")
    return ""
def slug(s):
    return re.sub(r"[^a-z0-9]+","-",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()).strip("-")[:110].rstrip("-")
def category(obj):
    t=" ".join(obj.get(k,"") for k in ("title","attribution","medium","classification","subclassification")).lower()
    # Give subject-specific categories priority over generic print media.
    for key,_,rx in CATEGORIES[1:]:
        if key!="classic" and re.search(rx,t): return key
    return "vintage" if re.search(CATEGORIES[0][2],t) else "classic"
def eligible(images,objects):
    by_id={}
    seen_images=set()
    seen_objects=set()
    for row in images:
        oid=row.get("depictstmsobjectid","")
        url=iiif(row.get("iiifurl",""))
        if row.get("openaccess")!="1" or row.get("viewtype","").lower()!="primary" or not oid.isdigit() or not url: continue
        if oid in by_id or url in seen_images: continue
        try: w,h=int(row["width"]),int(row["height"])
        except (KeyError,ValueError): continue
        if min(w,h)<600: continue
        by_id[oid]=(row,url,w,h);seen_images.add(url)
    groups=defaultdict(list)
    for obj in objects:
        oid=obj.get("objectid","")
        if oid not in by_id or oid in seen_objects: continue
        title=clean(obj.get("title",""))
        if not title or title.lower() in ("untitled","unknown","no title"): continue
        cls=" ".join(obj.get(k,"") for k in ("classification","visualbrowserclassification","subclassification")).lower()
        if re.search(r"\b(sculpture|furniture|ceramic|textile|coin|medal|armor|bookbinding)\b",cls): continue
        row,url,w,h=by_id[oid]
        cat=category(obj)
        # Object IDs and image URLs are unique, not perceptual duplicate guarantees.
        seen_objects.add(oid)
        groups[cat].append({"id":"nga-"+oid,"title":title,"artist":clean(obj.get("attribution","") or "Artist not recorded",140),"date":clean(obj.get("displaydate",""),80),"category":cat,"source":"National Gallery of Art","rights":"Open access (public domain)","preview":url+"/full/!400,400/0/default.jpg","image":url+"/full/full/0/default.jpg","record":"https://www.nga.gov/collection/art-object-page."+oid+".html","width":w,"height":h,"added":row.get("created",""),"license":"https://www.nga.gov/artworks/free-images-and-open-access"})
    for group in groups.values():group.sort(key=lambda a:(a["added"],a["id"]),reverse=True)
    # Round robin across available themes, then order by source image creation date.
    result=[]
    while len(result)<TARGET:
        progressed=False
        for key,_,_ in CATEGORIES:
            if groups[key] and len(result)<TARGET:
                result.append(groups[key].pop(0));progressed=True
        if not progressed:break
    result.sort(key=lambda a:(a["added"],a["id"]),reverse=True)
    assert len(result)>=10000, f"Only {len(result)} eligible artworks, not publishing a false 10k claim"
    assert len({a["id"] for a in result})==len(result)==len({a["preview"] for a in result})
    return result
def card(a):
    e=lambda s:escape(str(s),quote=True)
    return f'<article class="pl-card" data-art-id="{e(a["id"])}"><a class="pl-art" href="{e(a["record"])}" target="_blank" rel="noopener noreferrer"><img src="{e(a["preview"])}" alt="{e(a["title"])}" loading="lazy" decoding="async" width="{a["width"]}" height="{a["height"]}"></a><div class="pl-info"><h2>{e(a["title"])}</h2><p>{e(a["artist"])} · {e(a["date"] or "Date not recorded")}</p><p class="pl-rights">NGA · Open access · {a["width"]} × {a["height"]} px source</p><div class="pl-actions"><a href="{e(a["record"])}" target="_blank" rel="noopener noreferrer">Artwork source</a><a href="{e(a["image"])}" target="_blank" rel="noopener noreferrer">Full image / save</a></div></div></article>'
def path_for(n):return "index.html" if n==1 else f"page-{n:03}.html"
def page(items,n,pages,count,counts):
    options="".join(f'<option value="{k}">{escape(label)} ({counts[k]:,})</option>' for k,label,_ in CATEGORIES if counts[k])
    prev=f'<a href="{path_for(n-1)}">← Previous</a>' if n>1 else ""
    next_=f'<a href="{path_for(n+1)}">Next →</a>' if n<pages else ""
    nav=f'<nav class="pl-pagination" aria-label="Catalog pages">{prev}<span>Page {n} of {pages}</span>{next_}</nav>'
    title=f"Real wall art & poster library — page {n}"
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} | PrintBuddy</title><meta name="description" content="Browse {count:,} real open-access artworks for room decor, with original museum sources and high-resolution images. Page {n}."><link rel="canonical" href="{BASE}poster-library/{path_for(n)}"><link rel="stylesheet" href="../assets/css/poster-library.css"></head><body><header class="pl-header"><a href="../index.html">Print$Buddy</a><nav><a href="../wall-of-buddy.html">Wall of Buddy</a><a href="../games.html">Games</a></nav></header><main><section class="pl-hero"><p class="pl-kicker">Wall of Buddy / open-access collection</p><h1>Real art for your walls.</h1><p>{count:,} distinct National Gallery of Art object records with open-access image links. Browse the latest source-image dates first. These are museum artworks suitable for wall prints, not all commercial poster designs. Source dates are not artwork creation dates.</p><p><a href="https://www.nga.gov/artworks/free-images-and-open-access" target="_blank" rel="noopener noreferrer">Open-access policy</a> · <a href="../wall-of-buddy.html#anime-wall">Anime posters</a> · <a href="../catalog/study/index.html">Original motivational designs</a></p></section><section class="pl-controls"><label>Search all artworks<input id="pl-search" type="search" placeholder="Van Gogh, mountains, vintage…" maxlength="120"></label><label>Theme<select id="pl-category"><option value="">All themes</option>{options}</select></label><button id="pl-apply" type="button">Search library</button><button id="pl-reset" type="button">Reset</button></section><p id="pl-status" role="status">{count:,} artworks · page {n} · thumbnails load as you scroll</p>{nav}<section id="pl-grid" class="pl-grid" aria-label="Artwork gallery">{"".join(map(card,items))}</section>{nav}<nav id="pl-results-nav" class="pl-pagination" hidden><button id="pl-prev">← Previous results</button><span id="pl-page"></span><button id="pl-next">Next results →</button></nav></main><footer>PrintBuddy · Former student-run startup at MNIT Jaipur · Permanently closed. Image service operated by NGA. Open source records to confirm details and download options.</footer><script src="../js/poster-library.js" defer></script></body></html>'''
def main():
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        for name in ("published_images.csv","objects.csv"):get_file(name,p/name)
        items=eligible(rows(p/"published_images.csv"),rows(p/"objects.csv"))
    wall=ROOT/"wall-of-buddy.html"
    markup=wall.read_text(encoding="utf-8")
    previews='<div class="pl-top-preview">'+''.join(f'<a href="{escape(a["record"],quote=True)}" target="_blank" rel="noopener noreferrer"><img src="{escape(a["preview"],quote=True)}" alt="{escape(a["title"],quote=True)}" loading="lazy" decoding="async"><span>{escape(a["title"])}</span></a>' for a in items[:8])+'</div>'
    marker="<!-- REAL_LIBRARY_PREVIEWS -->"
    if marker in markup: wall.write_text(markup.replace(marker,marker+"<!-- START REAL PREVIEWS -->"+previews+"<!-- END REAL PREVIEWS -->") if "<!-- START REAL PREVIEWS -->" not in markup else re.sub(r"<!-- START REAL PREVIEWS -->.*?<!-- END REAL PREVIEWS -->","<!-- START REAL PREVIEWS -->"+previews+"<!-- END REAL PREVIEWS -->",markup,flags=re.S),encoding="utf-8")
    count=len(items);counts=Counter(a["category"] for a in items);pages=(count+SIZE-1)//SIZE
    for old in OUT.glob("page-*.html"):old.unlink()
    for n in range(1,pages+1):
        (OUT/path_for(n)).write_text(page(items[(n-1)*SIZE:n*SIZE],n,pages,count,counts),encoding="utf-8")
    (OUT/"index.json").write_text(json.dumps(items,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps({"count":count,"categories":counts,"source_commit":REV,"pages":pages,"page_size":SIZE,"dedupe":"object ID and image URL"},indent=2),encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9";ET.register_namespace("",ns)
    tree=ET.parse(ROOT/"sitemap.xml");root=tree.getroot()
    for n in range(1,pages+1):
        u=ET.SubElement(root,f"{{{ns}}}url");ET.SubElement(u,f"{{{ns}}}loc").text=BASE+"poster-library/"+path_for(n)
    tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
    print(f"Real poster library: {count} unique object IDs and image URLs; {pages} crawlable pages; categories {dict(counts)}.")
if __name__=="__main__":main()
