# Dodaj zdjęcia do wpisu: python3 tools/add_photos.py "<fragment nazwy>" zdj1.jpg zdj2.jpg ...
# Zmniejsza do 1200 px (JPEG), zapisuje w src/place_img/ i dopisuje do pola "img" w src/raw.json.
import sys, os, json, re
from PIL import Image, ImageOps
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
name, files = sys.argv[1], sys.argv[2:]
raw = json.load(open(os.path.join(root, "raw.json")))
hits = [p for p in raw if name.lower() in p["n"].lower() and p["k"] not in ("fest", "nye")]
assert len(hits) == 1, f"znaleziono {len(hits)} wpisów: {[p['n'] for p in hits]}"
p = hits[0]
import unicodedata; slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", p["n"].lower().replace("ł", "l")).encode("ascii", "ignore").decode()).strip("-")[:40]
os.makedirs(os.path.join(root, "place_img"), exist_ok=True)
p.setdefault("img", [])
for f in files:
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB"); im.thumbnail((1200, 1200))
    out = f"{slug}-{len(p['img'])+1}.jpg"
    im.save(os.path.join(root, "place_img", out), "JPEG", quality=82, optimize=True)
    p["img"].append(out); print("dodano", out)
json.dump(raw, open(os.path.join(root, "raw.json"), "w"), ensure_ascii=False, indent=1)
