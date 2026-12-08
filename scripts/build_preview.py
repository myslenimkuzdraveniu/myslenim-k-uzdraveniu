"""Build the site for the configured GitHub Pages hostname."""
import argparse
import hashlib
import re
from pathlib import Path
from shutil import copytree
from urllib.parse import urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("pages_url")
parser.add_argument("output", type=Path)
args = parser.parse_args()
url = urlsplit(args.pages_url)
production = url.hostname == "myslenimkuzdraveniu.sk"
preview = url.hostname == "myslenimkuzdraveniu.github.io"
if url.scheme not in {"https", "http"} or not (production or preview):
    parser.error("Unexpected Pages hostname.")
prefix = url.path.rstrip("/")
if (production and prefix) or (preview and prefix not in {"", "/myslenim-k-uzdraveniu"}):
    parser.error("Unexpected Pages path.")
source = Path(__file__).resolve().parents[1] / "site"
output = args.output
copytree(source, output)
# Version the shared stylesheet so browsers never keep an outdated copy.
style_version = hashlib.sha256((output / "assets/site.css").read_bytes()).hexdigest()[:10]
for page in output.rglob("*.html"):
    markup = page.read_text(encoding="utf-8")
    page.write_text(markup.replace('assets/site.css"', f'assets/site.css?v={style_version}"'), encoding="utf-8")
for page in output.rglob("index.html"):
    markup = page.read_text(encoding="utf-8")
    if preview:
        markup = markup.replace('content="index, follow, max-image-preview:large"', 'content="noindex, nofollow"')
    if preview and page.parent == output:
        # The preview host must never deliver real messages: keep its forms inactive.
        markup = markup.replace('action="https://api.web3forms.com/submit"', 'inert')
        markup = markup.replace('<button class="btn" type="submit"', '<button disabled class="btn" type="button"')
        markup = markup.replace('>Odoslať</button>', '>Odoslať (ukážka)</button>')
    page.write_text(markup, encoding="utf-8")
if preview:
    error_page = output / "404.html"
    markup = re.sub(r'(href|src)="/', rf'\1="{prefix}/', error_page.read_text(encoding="utf-8"))
    error_page.write_text(markup, encoding="utf-8")
    (output / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (output / "sitemap.xml").unlink()
    (output / "sitemap-obrazky.xml").unlink()
