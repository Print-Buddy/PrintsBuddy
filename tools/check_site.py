"""Dependency-free static-site checks; run from the repository root."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
errors = []
warnings = []
required = ("index.html", "wall-of-buddy.html", "games.html", "2048.html",
            "snake.html", "tic-tac-toe.html", "custom-poster.html", "catalog/index.html", "admin/index.html",
            "admin/dashboard.html", "robots.txt", "sitemap.xml", "ads.txt")
for name in required:
    if not (ROOT / name).is_file():
        errors.append(f"Missing required file: {name}")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.scripts = []
        self.in_script = False
        self.script_type = None
        self.has_title = False
        self.description = False
        self.viewport = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.has_title = True
        if tag == "meta":
            name = (attrs.get("name") or "").lower()
            if name == "description":
                self.description = bool((attrs.get("content") or "").strip())
            if name == "viewport":
                self.viewport = True
        for key in ("href", "src", "poster"):
            if attrs.get(key):
                self.links.append(attrs[key])
        if tag == "script":
            self.in_script = True
            typ = (attrs.get("type") or "").lower()
            self.script_type = None if attrs.get("src") else (
                typ if typ in ("", "module", "text/javascript", "application/javascript") else None
            )

    def handle_data(self, data):
        if self.in_script and self.script_type is not None and data.strip():
            self.scripts.append((self.script_type, data))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
            self.script_type = None


def check_js(source, label, module=False):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / ("script.mjs" if module else "script.js")
        path.write_text(source, encoding="utf-8")
        result = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        if result.returncode:
            errors.append(f"JavaScript syntax: {label}: {result.stderr.strip()}")


pages = sorted(ROOT.glob("*.html")) + sorted((ROOT / "admin").rglob("*.html")) + sorted((ROOT / "catalog").rglob("*.html")) + sorted((ROOT / "poster-library").rglob("*.html")) + sorted((ROOT / "discover").rglob("*.html")) + sorted((ROOT / "art").rglob("*.html")) + sorted((ROOT / "special").rglob("*.html"))
for path in pages:
    name = path.relative_to(ROOT).as_posix()
    try:
        parser = Page()
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    except (UnicodeError, ValueError) as exc:
        errors.append(f"Cannot parse {name}: {exc}")
        continue
    if name.startswith("google") and len(path.read_bytes()) < 200:
        continue
    if not parser.has_title:
        errors.append(f"Missing title: {name}")
    if not parser.description and not name.startswith("admin/"):
        warnings.append(f"Missing SEO description: {name}")
    if not parser.viewport:
        warnings.append(f"Missing responsive viewport: {name}")
    for link in parser.links:
        try:
            url = urlsplit(link)
        except ValueError:
            errors.append(f"Invalid URL: {name}: {link}")
            continue
        if url.scheme or url.netloc or not url.path or "$" + "{" in link:
            continue
        decoded = unquote(url.path)
        if decoded.startswith("/"):
            # Root-relative links depend on the Pages/custom-domain base.
            warnings.append(f"Check root-relative link: {name}: {link}")
            continue
        target = (path.parent / decoded).resolve()
        if not target.is_relative_to(ROOT) or not target.exists():
            errors.append(f"Broken local link: {name}: {link}")
        elif target.is_dir() and not (target / "index.html").is_file():
            errors.append(f"Missing directory index: {name}: {link}")
    for number, (typ, source) in enumerate(parser.scripts, 1):
        check_js(source, f"{name} inline script {number}", typ == "module")

for path in sorted((ROOT / "js").rglob("*.js")):
    if path.stat().st_size <= 1:
        warnings.append(f"Empty JavaScript placeholder: {path.relative_to(ROOT)}")
    check_js(path.read_text(encoding="utf-8"), str(path.relative_to(ROOT)), path.name in ("playlab.js", "playlab-games.js"))

try:
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(ROOT / "sitemap.xml")
    urls = [node.text or "" for node in tree.findall(".//s:loc", ns)]
    if not urls:
        errors.append("Sitemap contains no URLs")
    for url in urls:
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.netloc:
            errors.append(f"Invalid sitemap URL: {url}")
        if parts.netloc.lower() == "print-buddy.github.io" and not parts.path.startswith("/PrintsBuddy/"):
            warnings.append(f"Check legacy sitemap path against current Pages URL: {url}")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if not re.search(r"(?im)^Sitemap:\s*https://\S+", robots):
        errors.append("robots.txt lacks HTTPS sitemap declaration")
except (OSError, ET.ParseError, ValueError) as exc:
    errors.append(f"SEO validation: {exc}")

# Prevent accidental publication of common secret files; not a full secret scanner.
for path in [*ROOT.iterdir(), *(ROOT / "admin").rglob("*"),
             *(ROOT / "assets").rglob("*"), *(ROOT / "js").rglob("*")]:
    if path.is_file():
        if path.name in (".env", "id_rsa", "id_ed25519") or (
            path.name.startswith(".env.") and not path.name.endswith(".example")
        ) or path.suffix.lower() in (".pem", ".p12", ".pfx", ".key"):
            errors.append(f"Potential secret file: {path.relative_to(ROOT)}")
        if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and path.stat().st_size > 2 * 1024 * 1024:
            warnings.append(f"Large image: {path.relative_to(ROOT)} ({path.stat().st_size / 1048576:.1f} MiB)")

for warning in warnings:
    print(f"WARNING: {warning}")
for error in errors:
    print(f"ERROR: {error}")
print(f"Checked {len(pages)} HTML files; {len(errors)} errors; {len(warnings)} warnings")
raise SystemExit(bool(errors))
