"""Original typography, curated romantic art, and record-specific discovery pages."""
import json, re, html, hashlib, textwrap, os
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from build_discover import cached, get_json, safe, clean, year
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"special"
BASE=os.environ.get("PRINTBUDDY_BASE_URL","https://print-buddy.github.io/PrintsBuddy/").rstrip("/")+"/"
E=lambda x:html.escape(str(x),quote=True)
QUOTES={
"Study":[
("Read it. Recall it. Explain it.","Close the notes and test what you remember."),
("Solve before you scroll.","Give the difficult problem your first ten minutes."),
("A question today beats a doubt tomorrow.","Ask early. Understand deeply."),
("Make the blank page useful.","Start with one definition, one example, one diagram."),
("Study the error, not the mark.","Write down what went wrong and try again."),
("One chapter. One clear goal.","Finish a small task before choosing the next."),
("Revision is a conversation with your past self.","Return to the ideas you once struggled with."),
("Practice makes the unfamiliar familiar.","Repeat the method, then change the problem."),
("Your notes are tools, not trophies.","Use them to solve something new."),
("The answer is not the end.","Check the assumptions and units."),
("Learn the why behind the formula.","Meaning makes equations memorable."),
("Protect your study hour.","Turn off distractions and keep a realistic target.")],
"Discipline":[
("Show up before you feel ready.","Start small; let action build momentum."),
("Consistency needs a calendar, not a mood.","Schedule the next step."),
("Keep promises to your future self.","Choose a routine you can actually repeat."),
("Progress is measured in attempts.","Learn from each one."),
("Make tomorrow easier tonight.","Prepare your desk and your first task."),
("Focus on the work within reach.","A small completed action is useful."),
("Rest is part of the plan.","Recovery supports steady learning."),
("Build a habit that survives a bad day.","Make its minimum version simple."),
("Choose direction over distraction.","Put attention where it matters."),
("Start again with a better method.","A setback is useful information."),
("Less noise. More purpose.","Leave room for meaningful work."),
("Your pace can change. Your purpose can stay.","Keep moving in a sustainable way.")],
"Campus":[
("Jaipur nights. Engineering dreams.","A room-wall reminder for campus life."),
("From hostel desk to graduation day.","Every ordinary evening belongs to the journey."),
("Late labs, early lectures, lifelong memories.","A tribute to student life."),
("The room was small. The plans were enormous.","Hostel walls hold big ambitions."),
("Make your desk a launchpad.","Ideas begin where you sit."),
("Friends make a campus feel like home.","Remember the people, not just the deadlines."),
("One more problem before the chai break.","A little engineering-room humor."),
("Build things that outlast the semester.","Turn learning into useful projects."),
("Campus ends. Curiosity continues.","Carry the habit of learning beyond the gate."),
("A degree is a milestone, not a finish line.","There is more to discover."),
("Pink City, bright possibilities.","Jaipur-inspired room typography."),
("The best souvenir is what you learned.","A tribute to the MNIT Jaipur years.")],
"Engineering":[
("Measure twice. Model once. Verify always.","Engineering is a practice of checking."),
("Write the test before trusting the result.","Let evidence guide the next iteration."),
("A good design earns its simplicity.","Remove what does not help."),
("Debug the assumption first.","The error may be in your model."),
("Units matter. Details matter.","Precision starts with the basics."),
("Sketch. Prototype. Improve.","Useful ideas grow through iteration."),
("Understand the system, then optimize it.","Find the real bottleneck."),
("Never confuse a demo with proof.","Test under realistic conditions."),
("The best solution fits the constraints.","Design for the people who use it."),
("Make failure informative.","Record what happened and change one thing."),
("Good code is readable tomorrow.","Leave the next developer a clear path."),
("Curiosity is the first engineering tool.","Ask what could work better.")],
"Romantic quotes":[
("Make room for tenderness.","A quiet reminder for a shared space."),
("Love grows in ordinary moments.","Notice the small kindnesses."),
("Stay curious about each other.","A relationship is a living conversation."),
("A little warmth changes a room.","Soft words, gentle light, shared time."),
("Choose care, again and again.","Love is made visible in actions."),
("Together is a place we build.","A romantic typography print.")]}
PALETTES=[("#14283a","#f6e8ce","#e6a34e"),("#f5eedf","#1f2f38","#a03f39"),("#152a27","#f5f0d7","#81c6ac"),("#2a1829","#f8e8ef","#dc91a8"),("#17233a","#eaf3ff","#71b9ed"),("#342a1e","#fff1cd","#d6a64a")]
def svg(title,subtitle,group,i):
    bg,ink,accent=PALETTES[i%len(PALETTES)]
    lines=textwrap.wrap(title,width=19,break_long_words=False)
    font=min(100, int(880/(max(map(len,lines))*.78)))
    y=700-(len(lines)-1)*font*.58
    style=i%3
    main=[]
    for j,line in enumerate(lines):
        x=600 if style!=1 else 130
        main.append(f'<text x="{x}" y="{y+j*font*1.17:.1f}" text-anchor="{"start" if style==1 else "middle"}" font-family="Georgia,serif" font-size="{font}" font-weight="bold" fill="{ink}">{E(line)}</text>')
    sub="".join(f'<text x="600" y="{1150+j*53}" text-anchor="middle" font-family="sans-serif" font-size="39" fill="{ink}">{E(t)}</text>' for j,t in enumerate(textwrap.wrap(subtitle,45)))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1800" viewBox="0 0 1200 1800"><title>{E(title)}</title><rect width="1200" height="1800" fill="{bg}"/><rect x="63" y="63" width="1074" height="1674" rx="8" fill="none" stroke="{accent}" stroke-width="3"/><text x="600" y="175" text-anchor="middle" fill="{accent}" font-family="sans-serif" font-size="37" letter-spacing="5">{E(group.upper())}</text><path d="M 150 230 H 1050 M 150 1450 H 1050" stroke="{accent}" stroke-width="5"/><circle cx="600" cy="1555" r="23" fill="{accent}"/>{"".join(main)}{sub}<text x="600" y="1655" text-anchor="middle" font-family="sans-serif" font-size="26" letter-spacing="4" fill="{accent}">PRINTBUDDY / ORIGINALS / 2026</text></svg>'
def romance():
    result=[]
    for oid in [436905,438127,436616,336175,452751,455033,436675]:
        try:
            a=get_json("https://collectionapi.metmuseum.org/public/collection/v1/objects/"+str(oid))
            full=a.get("primaryImage","");preview=a.get("primaryImageSmall") or full;record=a.get("objectURL","")
            if a.get("isPublicDomain") is not True or not safe(full,{"images.metmuseum.org"}) or not safe(preview,{"images.metmuseum.org"}) or not safe(record,{"www.metmuseum.org"}):continue
            date=clean(a.get("objectDate"))
            result.append({"id":"met-"+str(oid),"title":clean(a.get("title")),"artist":clean(a.get("artistDisplayName") or "Artist not recorded"),"date":date,"year":year(date),"category":"romance","source":"The Metropolitan Museum of Art","rights":"Open access / CC0","license":"https://www.metmuseum.org/hubs/open-access","preview":preview,"image":full,"record":record})
        except Exception as ex:print("Romantic record unavailable",oid,str(ex)[:100])
    return result
def head(title,desc,canonical,image=None):
    social=f'<meta property="og:image" content="{E(image)}"><meta name="twitter:card" content="summary_large_image">' if image else ""
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | PrintBuddy</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{E(canonical)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">{social}<link rel="stylesheet" href="../assets/css/discover.css"><link rel="stylesheet" href="../assets/css/special.css"></head>'
def shell(title,desc,canonical,body,image=None):
    return head(title,desc,canonical,image)+f'<body><header><a href="../index.html">Print$Buddy</a><nav><a href="../wall-of-buddy.html">Wall of Buddy</a><a href="../discover/index.html">All art</a><a href="../special/index.html">Special editions</a></nav></header><main>{body}</main><footer>PrintBuddy · Former student-run startup at MNIT Jaipur · Permanently closed. Independent archive, not an official institute publication.</footer></body></html>'
def detail(a):
    id=a["id"];title=a["title"];desc=f'{title} — {a.get("artist") or "Creator not recorded"}. {a.get("source")}. {a.get("date") or "Date not documented"}. {a.get("rights","Source rights apply")}.'
    p=a["preview"];original=a.get("image");source=a["record"];canon=BASE+"art/"+id+".html"
    p_abs=p if p.startswith("https://") else BASE+p.removeprefix("../")
    info={"@context":"https://schema.org","@type":"ImageObject","name":title,"description":desc,"contentUrl":p_abs,"url":canon,"creditText":a.get("artist",""),"acquireLicensePage":(BASE+(a.get("license") or source).removeprefix("../") if (a.get("license") or source).startswith("../") else a.get("license") or source)}
    if a.get("year"):info["temporalCoverage"]=str(a["year"])
    if original and a.get("source")=="PrintBuddy Originals":info["contentUrl"]=BASE+original.removeprefix("../")
    # Do not assert ownership, release dates, or geographic provenance not recorded by the provider.
    structured=json.dumps(info,ensure_ascii=False).replace("<","\\u003c")
    links=f'<a href="{E(source)}">Original source / artwork record</a>'
    if original:links+=f' <a href="{E(original)}" {"download" if a.get("source")=="PrintBuddy Originals" else ""}>{"Download printable SVG" if a.get("source")=="PrintBuddy Originals" else "Available image"}</a>'
    if a.get("license"):links+=f' <a href="{E(a["license"])}">Usage rights</a>'
    body=f'<article class="detail"><div class="detail-image"><img src="{E(p)}" alt="{E(title)}" decoding="async"></div><div><p class="pl-kicker">{E(a.get("category","art"))} / {E(a.get("source",""))}</p><h1>{E(title)}</h1><p>{E(desc)}</p><dl><dt>Creator</dt><dd>{E(a.get("artist") or "Not recorded")}</dd><dt>Documented artwork date</dt><dd>{E(a.get("date") or "Not documented")}</dd><dt>Rights</dt><dd>{E(a.get("rights","Source rights apply"))}</dd></dl><div class="dc-links">{links}</div><p>{E(a.get("description","Browse related themes or the original source for the full artwork history. Image availability and reproduction conditions are determined by the source."))}</p><p><a href="../discover/index.html">Explore related wall art</a> · <a href="../special/index.html">Campus posters</a></p></div></article><script type="application/ld+json">{structured}</script>'
    return shell(title+" — "+str(a.get("artist",""))+" | "+id,desc[:250],canon,body,p_abs)
def grid(items):
    return '<div class="dc-grid">'+''.join(f'<article class="dc-card"><a class="dc-image" href="../art/{E(a["id"])}.html"><img src="{E(a["preview"])}" alt="{E(a["title"])}" loading="lazy" decoding="async"></a><div class="dc-info"><h2><a href="../art/{E(a["id"])}.html">{E(a["title"])}</a></h2><p>{E(a.get("artist",""))} · {E(a.get("date") or "Date not documented")}</p><div class="dc-links"><a href="../art/{E(a["id"])}.html">Poster details</a><a href="{E(a["record"])}">Source</a></div></div></article>' for a in items)+'</div>'
def main():
    OUT.mkdir(exist_ok=True);(OUT/"prints").mkdir(exist_ok=True)
    art=ROOT/"art";art.mkdir(exist_ok=True)
    records=json.loads((ROOT/"discover/index.json").read_text())
    originals=[]
    for group,quotes in QUOTES.items():
        for title,subtitle in quotes:
            i=len(originals);id="pb-"+hashlib.sha256(title.encode()).hexdigest()[:16];path="special/prints/"+id+".svg"
            (ROOT/path).write_text(svg(title,subtitle,group,i))
            originals.append({"id":id,"title":title,"artist":"PrintBuddy Originals","date":"2026","year":2026,"category":group.lower().replace(" ","-"),"source":"PrintBuddy Originals","rights":"Free personal print use","license":"../special/rights.html","preview":"../"+path,"image":"../"+path,"record":"../special/index.html","description":subtitle+" Original typography for study desks, hostel rooms and campus memories. Not an official MNIT product."})
    romantic=cached("romantic-curated-v8",romance)
    all_items={a["id"]:a for a in records}
    for a in romantic+originals:all_items.setdefault(a["id"],a)
    paths=[]
    for id,a in all_items.items():
        if not re.fullmatch(r"[a-z0-9-]+",id):raise ValueError("Invalid artwork ID")
        (art/(id+".html")).write_text(detail(a),encoding="utf-8");paths.append("art/"+id+".html")
    def save(name,title,desc,body):
        (OUT/name).write_text(shell(title,desc,BASE+"special/"+name,body),encoding="utf-8");paths.append("special/"+name)
    nav='<div class="dc-nav"><a href="index.html">Campus &amp; study</a><a href="anime.html">Anime world</a><a href="romance.html">Romantic edition · 18+</a><a href="rights.html">Print rights</a></div>'
    groups="".join(f'<section><h2>{E(g)}</h2>{grid([a for a in originals if a["category"]==g.lower().replace(" ","-")])}</section>' for g in QUOTES if g!="Romantic quotes")
    save("index.html","Campus & study typography posters","Original motivational, study, engineering and Jaipur hostel-room printable designs.",'<h1>Campus &amp; study wall posters</h1><p>Original words for study rooms, engineering desks and hostel walls. Made for students and campus memories, including MNIT Jaipur. Not an official campus publication.</p>'+nav+groups)
    anime=[a for a in records if a["category"]=="anime"]
    brands=[("One Piece","one-piece"),("Naruto","naruto"),("Jujutsu Kaisen","jujutsu-kaisen"),("Demon Slayer","demon-slayer"),("Dragon Ball","dragon-ball"),("Chainsaw Man","chainsaw-man"),("Hunter x Hunter","hunter-x-hunter"),("Solo Leveling","solo-leveling"),("My Hero Academia","my-hero-academia"),("Spy x Family","spy-x-family"),("Haikyu!!","haikyu"),("Tokyo Ghoul","tokyo-ghoul"),("Tokyo Revengers","tokyo-revengers")]
    directory=''.join(f'<a href="https://displate.com/licensed/{slug}" rel="noopener noreferrer">{E(name)}</a>' for name,slug in brands)
    save("anime.html","Anime world wall poster references","Image-backed anime poster references and official series collection directory.",'<h1>Anime world</h1><p>Actual retailer preview art, not free printable files. Browse individual records or more officially licensed series. This is not a complete anime database.</p>'+nav+grid(anime)+'<h2>Official series collections</h2><div class="dc-nav">'+directory+'<a href="https://www.abystyle.com/en/338-attack-on-titan">Attack on Titan</a><a href="https://displate.com/browse-brands">All official brand shops</a></div>')
    save("romance.html","Romantic wall art — 18+ special edition","A separate, non-explicit romantic art and typography collection.",'<h1>Romantic art — special edition</h1><p>Non-explicit art for adult rooms: affection, couples and romantic words. No explicit imagery.</p>'+nav+grid([a for a in originals if a["category"]=="romantic-quotes"])+grid(romantic))
    save("rights.html","Original typography print rights","Free personal-use print rights for original PrintBuddy typography.",'<h1>Print rights</h1><p>Original PrintBuddy typography SVGs may be downloaded, resized and printed for personal, non-commercial room decoration. Third-party art follows the original provider’s rights. No permission is granted to reproduce retailer posters.</p>'+nav)
    ns="http://www.sitemaps.org/schemas/sitemap/0.9";ET.register_namespace("",ns);tree=ET.parse(ROOT/"sitemap.xml");root=tree.getroot()
    existing={u.text for u in root.findall(f".//{{{ns}}}loc")}
    for p in paths:
        if BASE+p not in existing:ET.SubElement(ET.SubElement(root,f"{{{ns}}}url"),f"{{{ns}}}loc").text=BASE+p
    assert len(root)<50000
    tree.write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
    (OUT/"manifest.json").write_text(json.dumps({"originals":len(originals),"anime":len(anime),"romantic_museum":len(romantic),"art_pages":len(all_items),"total_special_pages":len(paths)},indent=2))
    print("SPECIAL:",len(originals),"original texts;",len(anime),"anime references;",len(romantic),"curated romantic records;",len(all_items),"individual artwork pages")
if __name__=="__main__":main()
