"""Build small archive reference previews; never copy original image files."""
import json
from pathlib import Path
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/"assets/gallery-data.json").read_text())
out=ROOT/"assets/gallery-previews"
out.mkdir(exist_ok=True)
for item in data:
    if item["kind"]!="legacy" or not item["available"]:
        continue
    for n,source in enumerate([item["source"]]+item.get("pieces",[])):
        p=ROOT/source
        assert p.is_file(), source
        with Image.open(p) as image:
            image=ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((420,560),Image.Resampling.LANCZOS)
            image.save(out/f'{item["id"]}-{n}.webp',"WEBP",quality=76)
print(f"Created {len(list(out.glob('*.webp')))} archive reference thumbnails.")
