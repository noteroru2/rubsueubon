"""Check the pinned SEO source and optionally one built HTML page, offline.

Run from the repository root with Python 3.10+. No project code is executed.
Re-review the baseline if any pinned source changes. This is not a deploy gate.
"""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

# Original SEO baseline. RC44 updates the reviewed seller guide and template pins.
BASE = 'b851bb02f2dcfe08ce848d72055532cc22bf0067'
PAGE = 'https://รับซื้ออุบล.com/บริการ/รับซื้อ-เครื่องเกม-อุบล/'
SEO = 'src/components/SEO.astro'
BLOBS = {'src/layouts/ServiceLayout.astro': 'feda850430632bc9f0960671a15aa34d0e4de207',
 'src/pages/ซ่อม/[slug].astro': 'da65df023a9965443ec5955e80ab891f5fa7a9bf',
 'src/components/IntakeTip.astro': '21d319285deab2e2d0e128c60689cdfa41d40632',
 'src/components/SellerGuide.astro': 'e29cc49c873bff1558f775aabbefca0d692b7615',
 'package.json': '85efd1bd2ef1059b46eb9a9e380d4518fab72821',
 'src/components/SEO.astro': 'a3c88c4cf785e001c81e8f6d4b6bbcd2828218a9',
 'src/config/u1-seo-overrides.ts': '791696615a756608d6638bb06acc49d134ce43c2',
 'src/config/urls.ts': '3aa5b634a4db1b2bae29c92cdd9afc6f68432da9',
 'src/pages/บริการ/[slug].astro': 'f98b215c131cbb2ca766e627544860eec191a8fd'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical_key(url):
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname and
            parts.username is None and parts.port is None and
            "?" not in url and "#" not in url, "invalid canonical")
    path = parts.path or "/"
    require(not re.search(r"%(?![\da-f]{2})|%2f|%5c", path, re.I), "encoded separator or malformed URL")
    return parts.hostname.encode("idna").decode(), unquote(path, errors="strict")


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.titles = []
        self.in_title = False
        self.in_head = False
        self.hidden = 0
        self.svg = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("template", "noscript"):
            self.hidden += 1
        if self.hidden:
            return
        if tag == "svg":
            self.svg += 1
        if tag == "head":
            self.in_head = True
        if tag == "body":
            self.in_head = False
        if tag == "title" and self.in_head and not self.svg:
            self.titles.append("")
            self.in_title = True
        self.tags.append((tag, dict(attrs), self.in_head))

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data

    def handle_endtag(self, tag):
        if tag in ("template", "noscript") and self.hidden:
            self.hidden -= 1
            return
        if self.hidden:
            return
        if tag == "svg" and self.svg:
            self.svg -= 1
        if tag == "title":
            self.in_title = False
        if tag == "head":
            self.in_head = False


def check_html(html):
    doc = Document()
    doc.feed(html)
    doc.close()
    refs = [(a.get("href") or "", head) for tag, a, head in doc.tags
            if tag == "link" and "canonical" in (a.get("rel") or "").lower().split()]
    target = canonical_key(PAGE)
    require(len(refs) == 1 and refs[0][1] and canonical_key(refs[0][0]) == target, "canonical mismatch")
    require(len(doc.titles) == 1 and doc.titles[0].strip(), "missing or duplicate page title")
    require(sum(tag == "h1" for tag, _, _ in doc.tags) == 1, "expected one H1")
    require(not any(t == "base" for t, _, _ in doc.tags), "base URL needs manual review")
    ids = [a["id"] for _, a, _ in doc.tags if a.get("id")]
    paths = set()
    anchors = 0
    for tag, a, _ in doc.tags:
        if tag == "meta" and (a.get("name") or "").strip().lower() in ("robots", "googlebot"):
            require(not re.search(r"\b(noindex|none)\b", a.get("content") or "", re.I), "robots excludes page")
        if tag == "a" and a.get("href"):
            u = urlsplit(urljoin(PAGE, a["href"]))
            if u.hostname and u.hostname.encode("idna").decode() == target[0]:
                path = unquote(u.path or "/")
                if path != target[1]:
                    paths.add(path)
                elif u.fragment:
                    require(ids.count(unquote(u.fragment)) == 1, "missing or duplicate anchor")
                    anchors += 1
    return {"internal_paths": len(paths), "anchors": anchors}


def check_source(root):
    sources = {}
    for name, expected in BLOBS.items():
        path = (root / name).resolve()
        require(path.is_relative_to(root.resolve()), "source outside repository")
        raw = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        require(blob == expected, "review changed source: " + name)
        sources[name] = raw.decode()
    require(re.search(r'<link\s+rel="canonical"', sources[SEO]), "canonical template")
    host, path = canonical_key(PAGE)
    require(path.rstrip("/").split("/")[-1] in sources["src/config/urls.ts"], "service slug")
    require("servicePath(entry.data.slug)" in sources["src/pages/บริการ/[slug].astro"], "service canonical")
    return {"source_blobs": len(sources), "base": BASE}


def self_test():
    link = f'<link rel="canonical" href="{PAGE}">'
    valid = f'<head>{link}<title>Page</title></head><body><h1 id="top">Page</h1><a href="#top">Top</a></body>'
    require(check_html(valid)["anchors"] == 1, "anchor count")
    check_html(valid + "<svg><title>Icon</title></svg>")
    check_html(valid + "<template><h1>Hidden</h1></template>")
    invalid = [
        valid + link, valid.replace(link, ""), valid.replace(PAGE, "https://example.invalid/"),
        valid.replace(PAGE, PAGE + "?utm_source=x"), valid.replace(link, "") + link,
        valid + '<meta name="Googlebot" content="NOINDEX,follow">',
        valid.replace("#top", "#missing"), valid + '<p id="top"></p>',
        valid.replace("<title>Page", "<title> "), valid + "<h1>Extra</h1>",
        valid + '<base href="/">', valid.replace("<title>Page</title>", "<svg><title>Icon</title></svg>"),
    ]
    for index, sample in enumerate(invalid):
        try:
            check_html(sample)
        except ValueError:
            continue
        raise AssertionError(f"invalid fixture accepted: {index}")
    return len(invalid) + 3


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, help="built HTML for " + PAGE)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = check_source(Path.cwd())
    result["html"] = check_html(args.html.read_text(encoding="utf-8")) if args.html else "UNVERIFIED"
    if args.self_test:
        result["synthetic_checks"] = self_test()
    print(json.dumps(result))
