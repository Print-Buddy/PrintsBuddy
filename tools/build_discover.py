"""Multi-source discovery: bounded, rights-aware feeds, static SEO and 20-card initial view."""
import csv, json, re, html, os, time, hashlib, urllib.request, urllib.parse, io
from pathlib import Path
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"discover"
BASE=os.environ.get("PRINTBUDDY_BASE_URL","https://print-buddy.github.io/PrintsBuddy/").rstrip("/")+"/"
UA="PrintBuddyPosterArchive/6.0 (https://github.com/Print-Buddy/PrintsBuddy)"
LABELS={"cars":"Cars & motorsport","anime":"Anime & manga references","cinema":"Cinema & movie posters","actresses":"Actresses & glamour portraits","study":"Study & science","motivation":"Motivational & educational prints","gaming":"Gaming & arcade","sports":"Sports","music":"Music & concerts","street":"Street, noir & crime cinema","fashion":"Fashion & vintage style","space":"Space & astronomy","travel":"Travel & maps","nature":"Nature & botanicals","landscape":"Landscapes","japanese":"Japanese & Asian art","abstract":"Abstract art","photo":"Photography","portrait":"Portraits","myth":"Mythology & spiritual art","still":"Still life","classic":"Classic art","vintage":"Vintage posters","architecture":"Architecture","history":"History & rare archives"}
RULES=[
("cars",r"\b(car|cars|automobil\w*|motorcar|motorcycle|racing car|formula one|cadillac|porsche|ferrari|lamborghini)\b"),
("actresses",r"\b(actress|actresses|film star|movie star|glamour)\b"),
("cinema",r"\b(cinema|motion picture|movie|film poster|theater|theatre|silent film)\b"),
("street",r"\b(noir|gangster|crime film|street art|graffiti)\b"),
("gaming",r"\b(video game|gaming|arcade|board game|chess|games)\b"),
("sports",r"\b(sport|sports|baseball|football|basketball|athlete|olympic|tennis|boxing)\b"),
("music",r"\b(music|musical|jazz|concert|opera|musician|orchestra|sheet music)\b"),
("space",r"\b(space|astronomy|astronaut|moon|planet|saturn|nebula|telescope)\b"),
("motivation",r"\b(motivation|motivational|inspirational|encouragement|read more|reading posters|education posters|wpa posters|vacation reading club|read the books|reading club)\b"),
("study",r"\b(education|school|student|study|learning|science|scientific|mathematics|library|libraries|reading|classroom)\b"),
("fashion",r"\b(fashion|costume|dress|clothing|hat|hats|style|shoes)\b"),
("travel",r"\b(travel|map|maps|tourism|railroad|railway)\b"),
("architecture",r"\b(architecture|skyscraper|building|buildings|bridge|architect)\b"),
("nature",r"\b(nature|flower|flowers|botanical|bird|birds|animals|animal|garden)\b"),
("history",r"\b(history|historic|historical|archive|archives)\b")]
# Narrow curated Commons categories; no unrestricted adult/sexual queries.
COMMONS=[("cars","Formula One cars"),("cars","Sports automobiles"),("cars","Automobile advertisements"),("actresses","Portrait photographs of actresses"),("actresses","Black and white portrait photographs of actresses"),("fashion","Fashion plates"),("study","Educational posters"),("gaming","Arcade games"),("sports","Sports posters"),("music","Concert posters"),("space","Photographs of the Moon"),("cinema","Film posters"),("street","Film noir posters")]
BLOCK=re.compile(r"\b(nude|nudity|naked|porn\w*|erotic\w*|sexual\w*|explicit|fetish|genital\w*|breast\w*|lingerie|bikini|gore|execution)\b",re.I)
def clean(x,n=230):
    return " ".join(html.unescape(re.sub(r"<[^>]+>"," ",str(x or ""))).split())[:n]
def safe(u,hosts):
    try:
        p=urllib.parse.urlsplit(u)
        return p.scheme=="https" and p.hostname in hosts and not p.username and not p.password
    except (TypeError,ValueError):return False
def fetch(url,limit=32_000_000):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    with urllib.request.urlopen(req,timeout=22) as r:
        data=r.read(limit+1)
    if len(data)>limit:raise ValueError("response exceeds size limit")
    return data
def get_json(url):return json.loads(fetch(url))
def year(date):
    # Only a single explicit four-digit year or ISO date, not a range, decade or filename.
    m=re.fullmatch(r"\s*(?:c\.?\s*|circa\s+)?(1[0-9]{3}|20[0-2][0-9])(?:-\d{2}(?:-\d{2})?)?\s*",date,re.I)
    return int(m[1]) if m else None
def classify(text,fallback="vintage"):
    for key,rx in RULES:
        if re.search(rx,text,re.I):return key
    return fallback
def loc():
    url="https://data.labs.loc.gov/free-to-use/metadata.csv"
    data=fetch(url).decode("utf-8-sig")
    result=[]
    for raw in csv.DictReader(io.StringIO(data)):
        r={k.lower():v or "" for k,v in raw.items() if k and isinstance(v,str)}
        title=clean(r.get("title")); record=r.get("url","").strip().replace("http://","https://",1)
        image=next((x.strip().replace("http://","https://",1) for x in r.get("preview_url","").split("|") if safe(x.strip().replace("http://","https://",1),{"tile.loc.gov","www.loc.gov","loc.gov","cdn.loc.gov"})),"")
        if not title or not image or not safe(record,{"www.loc.gov","loc.gov","lccn.loc.gov"}) or BLOCK.search(title+" "+r.get("subjects","")):continue
        date=clean(r.get("date_text") or r.get("date"),100)
        group=classify(" ".join(r.get(k,"") for k in ("set","subjects","title","genre")))
        result.append({"id":"loc-"+hashlib.sha256(record.encode()).hexdigest()[:24],"title":title,"artist":clean(r.get("creators_names") or r.get("contributors_names") or "Library of Congress"),"date":date,"year":year(clean(r.get("date"),100)),"category":group,"source":"Library of Congress","rights":"Free to Use and Reuse selection; check item rights","license":"https://www.loc.gov/free-to-use/","preview":image,"image":"","record":record,"added":"","width":0,"height":0})
    return result
def commons(job):
    group,cat=job
    params={"action":"query","generator":"categorymembers","gcmtitle":"Category:"+cat,"gcmtype":"file","gcmlimit":"30","prop":"imageinfo","iiprop":"url|size|mime|timestamp|extmetadata","iiurlwidth":"500","iiextmetadatafilter":"Artist|Credit|LicenseShortName|LicenseUrl|DateTimeOriginal|ImageDescription|Restrictions","format":"json","formatversion":"2","maxlag":"5"}
    endpoint="https://commons.wikimedia.org/w/api.php?"
    d=get_json(endpoint+urllib.parse.urlencode(params))
    pages=d.get("query",{}).get("pages",[])
    # Categories often contain subcategories, not image files. Use a bounded file search as fallback.
    if not pages:
        for k in ("gcmtitle","gcmtype","gcmlimit"):params.pop(k,None)
        params.update({"generator":"search","gsrnamespace":"6","gsrlimit":"24","gsrsearch":cat+" filetype:bitmap"})
        d=get_json(endpoint+urllib.parse.urlencode(params))
        pages=d.get("query",{}).get("pages",[])
    result=[];rejected=Counter()
    for p in pages:
        i=(p.get("imageinfo") or [{}])[0];m=i.get("extmetadata",{})
        val=lambda k:clean(m.get(k,{}).get("value",""),500)
        title=clean(p.get("title","").removeprefix("File:"))
        if BLOCK.search(title+" "+val("ImageDescription")) or val("Restrictions") not in ("","[]"):rejected["restricted"]+=1;continue
        rights=val("LicenseShortName");license=val("LicenseUrl");artist=val("Artist");credit=val("Credit")
        if not re.fullmatch(r"(Public domain|CC0(?: 1\.0)?|CC BY(?:-SA)? [1-4]\.[05])",rights,re.I):rejected["license"]+=1;continue
        if license.startswith("http://creativecommons.org/"):license=license.replace("http://","https://",1)
        if not safe(license,{"creativecommons.org","www.creativecommons.org"}) and rights.lower()!="public domain":rejected["license_url"]+=1;continue
        if rights.lower()!="public domain" and not artist:rejected["creator"]+=1;continue
        if not license:license="https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia"
        image=i.get("url","");preview=i.get("thumburl","");record=i.get("descriptionurl","")
        if i.get("mime") not in ("image/jpeg","image/png","image/webp") or not safe(image,{"upload.wikimedia.org"}) or not safe(preview,{"upload.wikimedia.org","thumb.wikimedia.org"}) or not safe(record,{"commons.wikimedia.org"}) or min(i.get("width",0),i.get("height",0))<600:rejected["image"]+=1;continue
        date=val("DateTimeOriginal")
        result.append({"id":"commons-"+str(p["pageid"]),"title":title,"artist":artist or "Creator not recorded","credit":credit,"date":date,"year":year(date),"category":group,"source":"Wikimedia Commons","rights":rights,"license":license,"preview":preview,"image":image,"record":record,"added":i.get("timestamp",""),"width":i["width"],"height":i["height"]})
    print("Commons category:",cat,"candidates",len(pages),"eligible",len(result),"rejected",dict(rejected))
    return result
def met():
    result=[]
    for category,q in [("japanese","Japanese woodblock print"),("nature","botanical print"),("fashion","fashion plate")]:
        try:
            u="https://collectionapi.metmuseum.org/public/collection/v1.1/search?"+urllib.parse.urlencode({"q":q,"hasImages":"true","limit":8,"offset":0})
            ids=get_json(u).get("objectIDs") or []
            for oid in ids[:4]:
                if not isinstance(oid,int):continue
                a=get_json("https://collectionapi.metmuseum.org/public/collection/v1/objects/"+str(oid))
                if a.get("isPublicDomain") is not True:continue
                full=a.get("primaryImage","");preview=a.get("primaryImageSmall") or full;record=a.get("objectURL","")
                if not safe(full,{"images.metmuseum.org"}) or not safe(preview,{"images.metmuseum.org"}) or not safe(record,{"www.metmuseum.org"}):continue
                d=clean(a.get("objectDate"))
                result.append({"id":"met-"+str(oid),"title":clean(a.get("title")),"artist":clean(a.get("artistDisplayName") or "Artist not recorded"),"date":d,"year":year(d),"category":category,"source":"The Metropolitan Museum of Art","rights":"Open access / CC0","license":"https://www.metmuseum.org/hubs/open-access","preview":preview,"image":full,"record":record,"added":"","width":0,"height":0})
        except Exception as ex:print("Met theme unavailable:",q,str(ex)[:100])
    return result
def aic():
    result=[]
    for category,q in [("vintage","poster"),("landscape","landscape")]:
        try:
            u="https://api.artic.edu/api/v1/artworks/search?"+urllib.parse.urlencode({"q":q,"query[term][is_public_domain]":"true","fields":"id,title,artist_title,date_display,image_id,is_public_domain","limit":20})
            for a in get_json(u).get("data",[]):
                if a.get("is_public_domain") is not True or not re.fullmatch(r"[0-9a-f-]+",a.get("image_id") or ""):continue
                base="https://www.artic.edu/iiif/2/"+a["image_id"]
                d=clean(a.get("date_display"))
                result.append({"id":"aic-"+str(a["id"]),"title":clean(a.get("title")),"artist":clean(a.get("artist_title") or "Artist not recorded"),"date":d,"year":year(d),"category":category,"source":"Art Institute of Chicago","rights":"Public domain","license":"https://www.artic.edu/open-access/open-access-images","preview":base+"/full/400,/0/default.jpg","image":base+"/full/1686,/0/default.jpg","record":"https://www.artic.edu/artworks/"+str(a["id"]),"added":"","width":0,"height":0})
        except Exception as ex:print("AIC theme unavailable:",q,str(ex)[:100])
    return result
CACHE=ROOT/".poster-source-cache"
def cached(name,fn,*args):
    p=CACHE/(name+".json")
    current=attempt(fn,*args)
    if current:
        CACHE.mkdir(exist_ok=True);p.write_text(json.dumps(current,ensure_ascii=False))
        return current
    print("No eligible fresh records:",name)
    if p.exists():
        print("Using last successful snapshot:",name)
        return json.loads(p.read_text())
    return []
def attempt(fn,*args):
    try:return fn(*args)
    except Exception as e:print("Optional provider unavailable:",fn.__name__,str(e)[:180]);return []
def e(v):return html.escape(str(v),quote=True)
def card(a):
    img=a.get("local_preview") or a["preview"]; date=a.get("date") or "Date not documented"
    image=f'<a href="{e(a["image"])}" target="_blank" rel="noopener noreferrer">Available full/high-res image</a>' if a.get("image") else ""
    return f'<article class="dc-card" data-id="{e(a["id"])}"><a class="dc-image" href="{e(a["record"])}" target="_blank" rel="noopener noreferrer"><img src="{e(img)}" alt="{e(a["title"])}" loading="lazy" decoding="async"></a><div class="dc-info"><h2><a href="../art/{e(a["id"])}.html">{e(a["title"])}</a></h2><p>{e(a["artist"])} · {e(date)}</p><p>{e(a["source"])} · {e(a["rights"])}</p><p>{e(a.get("credit",""))}</p><div class="dc-links"><a href="{e(a["record"])}" target="_blank" rel="noopener noreferrer">Source</a>{image}<a href="{e(a["license"])}" target="_blank" rel="noopener noreferrer">Rights</a></div></div></article>'
def page(items, title, desc, name, categories, years, count, filt="", yr=""):
    opts="".join(f'<option value="{e(k)}"{" selected" if k==filt else ""}>{e(LABELS[k])} ({v:,})</option>' for k,v in sorted(categories.items()) if k in LABELS)
    yopts="".join(f'<option value="{y}"{" selected" if str(y)==str(yr) else ""}>{y} ({v:,})</option>' for y,v in sorted(years.items(),reverse=True))
    nav="".join(f'<a href="theme-{k}.html">{e(LABELS[k])}</a>' for k in LABELS if categories[k])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | PrintBuddy</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}discover/{name}"><link rel="stylesheet" href="../assets/css/discover.css"></head><body><header><a href="../index.html">Print$Buddy</a><nav><a href="../wall-of-buddy.html">Wall of Buddy</a><a href="../games.html">Games</a></nav></header><main><section class="dc-hero"><p>GLOBAL POSTER DISCOVERY</p><h1>{e(title)}</h1><p>{e(desc)} Browse actual source dates, not invented release years. Dates may refer to artwork or photo creation, not the subject's model or film release.</p><div class="dc-nav">{nav}<a href="../special/anime.html">Anime world</a><a href="../special/index.html">Campus &amp; study typography</a><a href="../special/romance.html">Romantic special edition</a><a href="../catalog/study/index.html">Motivational originals</a><a href="years.html">Year archive</a></div><details><summary>Trusted external collections</summary><p><a href="https://www.loc.gov/free-to-use/cars/" target="_blank" rel="noopener noreferrer">Historic cars</a> · <a href="https://commons.wikimedia.org/wiki/Category:Formula_One_cars" target="_blank" rel="noopener noreferrer">Formula One</a> · <a href="https://commons.wikimedia.org/wiki/Category:Portrait_photographs_of_actresses" target="_blank" rel="noopener noreferrer">Actress photography</a> · <a href="https://www.loc.gov/free-to-use/motion-picture-theaters/" target="_blank" rel="noopener noreferrer">Cinema posters</a> · <a href="https://www.loc.gov/free-to-use/poster-parade/" target="_blank" rel="noopener noreferrer">Vintage poster archive</a> · <a href="https://displate.com/browse-brands" target="_blank" rel="noopener noreferrer">Licensed anime, gaming and cinema</a> · <a href="https://www.si.edu/openaccess" target="_blank" rel="noopener noreferrer">Smithsonian Open Access</a> · <a href="https://displate.com/artist/maximumdesign/cars" target="_blank" rel="noopener noreferrer">Modern car poster collection</a> · <a href="https://displate.com/licensed/peaky-blinders" target="_blank" rel="noopener noreferrer">Peaky Blinders official collection</a> · <a href="https://www.loc.gov/free-to-use/wpa-posters/" target="_blank" rel="noopener noreferrer">Vintage educational posters</a></p></details></section><div class="dc-controls"><label>Search<input id="dc-query" type="search" maxlength="120" placeholder="Cars, artist, title, 1965…"></label><label>Theme<select id="dc-theme"><option value="">All collections</option>{opts}</select></label><label>Year<select id="dc-year"><option value="">Any documented year</option>{yopts}</select></label><label>Source<select id="dc-source"><option value="">All sources</option><option>National Gallery of Art</option><option>Library of Congress</option><option>Wikimedia Commons</option><option>The Metropolitan Museum of Art</option><option>Art Institute of Chicago</option><option>Displate</option></select></label><button id="dc-search">Search</button><button id="dc-reset">Reset</button></div><section class="dc-rotate"><div id="dc-showcase" hidden></div><button id="dc-spin" aria-pressed="false">Start 1-second showcase</button><p>Optional rotating preview; pause anytime. No automatic full-grid reloads.</p></section><p id="dc-status" role="status">{count:,} indexed records · first {len(items)} displayed</p><div class="dc-grid" id="dc-grid">{"".join(map(card,items))}</div><nav class="dc-pages"><button id="dc-prev" disabled>Previous</button><span id="dc-page">Page 1</span><button id="dc-next">Next 20</button></nav></main><footer>PrintBuddy · Former student-run startup at MNIT Jaipur · Permanently closed. Source-specific rights apply. Mature cinema and fashion references are non-explicit. External availability varies.</footer><script src="../js/discover.js" defer></script></body></html>'''
def main():
    OUT.mkdir(exist_ok=True)
    old=json.loads((ROOT/"poster-library/index.json").read_text())
    for a in old:
        a["year"]=year(a.get("date",""));a["category"]=classify(a["title"],a["category"])
    with ThreadPoolExecutor(max_workers=3) as pool:
        future=pool.submit(cached,"loc",loc)
        met_future=pool.submit(cached,"met",met)
        aic_future=pool.submit(cached,"aic",aic)
        commons_data=list(pool.map(lambda x:cached("commons-"+hashlib.sha256(x[1].encode()).hexdigest()[:16],commons,x),COMMONS))
        loc_data=future.result();met_data=met_future.result();aic_data=aic_future.result()
    # Preserve only actual image-backed licensed retailer references already present on the site.
    from html.parser import HTMLParser
    class Anime(HTMLParser):
        def __init__(self):super().__init__();self.items=[];self.current=None
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=="article" and "data-anime-series" in a:self.current=a
            elif self.current is not None and tag=="a" and "anime-art" in a.get("class",""):self.current["record"]=a.get("href","")
            elif self.current is not None and tag=="img":self.current["preview"]=a.get("src","");self.current["alt"]=a.get("alt","")
        def handle_endtag(self,tag):
            if tag=="article" and self.current is not None:self.items.append(self.current);self.current=None
    parser=Anime();parser.feed((ROOT/"wall-of-buddy.html").read_text())
    anime=[]
    for a in parser.items:
        if not safe(a.get("preview"),{"cdn.displate.com"}) or not safe(a.get("record"),{"displate.com"}):continue
        anime.append({"id":"anime-"+a["record"].rsplit("/",1)[-1],"title":clean(a.get("alt")),"artist":a["data-anime-series"],"date":"","year":None,"category":"anime","source":"Displate","rights":"Retailer reference only; no printable download","license":"https://displate.com/browse-brands","preview":a["preview"],"image":"","record":a["record"],"added":"","width":0,"height":0})
    retail=[
      ("6798660","Discipline Motivation","Football Player Retro","270x380/2023-08-11/677a729131dfb6664c97c4e4ad7fcd42_777bf8dc30780aff07ba566aab5bef73.jpg"),
      ("5776643","Motivation vs Discipline","albran karan","270x380/2022-09-04/0fb9d531736da492025beace7e0d0948_0b4816392e47207980e8b115ea6e1db3.jpg")]
    motivation=[{"id":"retail-"+i,"title":t,"artist":a,"date":"","year":None,"category":"motivation","source":"Displate","rights":"Retailer reference only; no printable download","license":"https://displate.com/browse-brands","preview":"https://cdn.displate.com/artwork/"+img,"image":"","record":"https://displate.com/displate/"+i,"added":"","width":270,"height":380} for i,t,a,img in retail]
    combined=motivation+anime+[x for group in commons_data for x in group]+loc_data+met_data+aic_data+old
    seen=set();ids=set();items=[]
    for a in combined:
        if a["id"] in ids or a["preview"] in seen or not a.get("title") or BLOCK.search(a["title"]):continue
        ids.add(a["id"]);seen.add(a["preview"]);items.append(a)
    # New source sections precede the prior NGA snapshot; within each source keep known upload times newest first.
    priority={"Displate":0,"Wikimedia Commons":1,"Library of Congress":2,"The Metropolitan Museum of Art":3,"Art Institute of Chicago":4,"National Gallery of Art":5}
    items.sort(key=lambda a:a.get("added",""),reverse=True)
    items.sort(key=lambda a:priority.get(a["source"],9))
    counts=Counter(a["category"] for a in items);years=Counter(a["year"] for a in items if a.get("year"));sources=Counter(a["source"] for a in items)
    # Local first-view thumbnails only for permitted, public collection assets; no retailer copying.
    thumbdir=OUT/"thumbs";thumbdir.mkdir(exist_ok=True)
    def thumbnail(a):
        if a["source"] not in ("National Gallery of Art","The Metropolitan Museum of Art","Art Institute of Chicago"):return
        try:
            with Image.open(io.BytesIO(fetch(a["preview"],2_000_000))) as im:
                im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((400,400))
                filename=a["id"]+".webp";im.save(thumbdir/filename,"WEBP",quality=76);a["local_preview"]="thumbs/"+filename
        except Exception as ex:print("Thumbnail optional:",a["id"],str(ex)[:90])
    # Choose diverse initial view, rather than 20 sequential photos of the same kind.
    groups=defaultdict(list)
    for a in items:groups[a["category"]].append(a)
    first=[];used=set()
    for key in ("cars","anime","actresses","cinema","study","motivation","gaming","sports","music","street","fashion","space","travel","nature","landscape","japanese","abstract","photo","myth","classic"):
        if groups[key]:first.append(groups[key][0]);used.add(groups[key][0]["id"])
    first=(first+[a for a in items if a["id"] not in used])[:20]
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(thumbnail,first))
    items=first+[a for a in items if a["id"] not in {x["id"] for x in first}]
    n=len(items);assert n>=10000
    paths=[]
    def write(name, subset, title, desc, filt="",yr=""):
        (OUT/name).write_text(page(subset[:20],title,desc,name,counts,years,n,filt,yr),encoding="utf-8");paths.append(name)
    write("index.html",first,"Explore wall posters by theme & year",f"{n:,} real image-backed references across {len(counts)} themes and {len(sources)} sources; 20 initial cards.")
    for key,group in groups.items():
        if key in LABELS and group:write("theme-"+key+".html",group,LABELS[key]+" wall art",f"{len(group):,} source-backed artwork references in this collection.",key)
    for y,count in years.items():
        if count>=5:write(f"year-{y}.html",[a for a in items if a.get("year")==y],f"Artwork dated {y}",f"{count:,} artwork records with a source-documented year of {y}.",yr=y)
    links="".join(f'<li><a href="year-{y}.html">{y} ({v})</a></li>' for y,v in sorted(years.items(),reverse=True) if v>=5)
    (OUT/"years.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Wall art by documented year | PrintBuddy</title><meta name="description" content="Explore historical artwork by source-documented creation or photography year."><link rel="stylesheet" href="../assets/css/discover.css"></head><body><main><h1>Artwork year archive</h1><p>Only documented dates; dates of release are not inferred. Years with at least five records have their own page.</p><a href="index.html">All collections</a><ul>{links}</ul></main></body></html>',encoding="utf-8");paths.append("years.html")
    (OUT/"index.json").write_text(json.dumps(items,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps({"count":n,"sources":sources,"categories":counts,"years":years,"initial":len(first),"pages":len(paths),"local_thumbnails":len(list(thumbdir.glob("*.webp"))),"source_checks":"metadata eligibility; external image availability not exhaustive"},indent=2),encoding="utf-8")
    ns="http://www.sitemaps.org/schemas/sitemap/0.9";ET.register_namespace("",ns);tree=ET.parse(ROOT/"sitemap.xml");root=tree.getroot()
    for name in paths:
        u=ET.SubElement(root,f"{{{ns}}}url");ET.SubElement(u,f"{{{ns}}}loc").text=BASE+"discover/"+name
    tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
    print("DISCOVER:",json.dumps({"count":n,"sources":sources,"categories":counts,"years":len(years),"pages":len(paths),"initial":len(first)}))
if __name__=="__main__":main()
