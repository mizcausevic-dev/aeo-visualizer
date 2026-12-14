"""Construct a static release outside the checkout. Never copy the repository root."""
from pathlib import Path
import shutil
import sys

import re

from promote import ALLOWED

source = Path("dist").resolve()
dest = Path(sys.argv[1]).resolve()
required = {"index.html", "llms.txt", "robots.txt", "sitemap.xml"}
files = set()
if any(dest.iterdir()):
    sys.exit("Output directory must be empty")
for path in source.rglob("*"):
    relative = path.relative_to(source).as_posix()
    if not re.fullmatch(ALLOWED, relative):
        continue
    if path.resolve() != path or not path.is_file() or not path.stat().st_size:
        sys.exit("Unexpected file type or empty file: " + relative)
    target = dest / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    files.add(relative)
if required - files:
    sys.exit("Missing required files: " + str(sorted(required - files)))
html = (dest / "index.html").read_text(encoding="utf-8")
if "AEO Visualizer" not in html:
    sys.exit("Unexpected HTML entry point")
for url in re.findall(r'(?:src|href)="(?:/|\./)?((?:assets|fonts)/[^"?#]+)', html):
    if url not in files:
        sys.exit("Missing entry-point asset: " + url)
if not any(f.startswith("assets/index-") and f.endswith(".js") for f in files):
    sys.exit("Missing application bundle")
bundle = "\n".join((dest / f).read_text(encoding="utf-8") for f in files if f.endswith(".js"))
if not all(marker in bundle for marker in ("citation-ready proof", "Answer-engine operating layer")):
    sys.exit("AEO application markers missing")
print("Packaged", len(files), "public files")
