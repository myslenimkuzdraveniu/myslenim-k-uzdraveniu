"""Build the isolated GitHub Pages preview from the production HTML."""
import argparse
import re
from pathlib import Path
from shutil import copytree
from urllib.parse import urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("pages_url")
parser.add_argument("output", type=Path)
args = parser.parse_args()
url = urlsplit(args.pages_url)
if url.scheme != "https" or not (url.hostname or "").endswith(".github.io"):
    parser.error("The preview requires a github.io Pages URL.")
if not re.fullmatch(r"/[A-Za-z0-9._-]+/?|/?", url.path):
    parser.error("Unexpected Pages project path.")
prefix = url.path.rstrip("/")
source = Path(__file__).resolve().parents[1] / "site"
output = args.output
copytree(source, output)
for page in output.rglob("index.html"):
    markup = page.read_text(encoding="utf-8")
    markup = markup.replace('content="index, follow, max-image-preview:large"', 'content="noindex, nofollow"')
    if page.parent == output:
        # Keep the original form layout in the preview without accepting personal data.
        markup = markup.replace('action="https://formspree.io/f/VAS-KOD"', 'inert')
        markup = markup.replace('<button class="btn" type="submit"', '<button disabled class="btn" type="button"')
        markup = markup.replace('>Odoslať</button>', '>Odoslať (ukážka)</button>')
    page.write_text(markup, encoding="utf-8")
error_page = output / "404.html"
error_page.write_text(re.sub(r'(href|src)="/', rf'\1="{prefix}/', error_page.read_text(encoding="utf-8")), encoding="utf-8")
(output / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
(output / "sitemap.xml").unlink()
