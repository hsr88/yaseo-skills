"""Extract a page record from local HTML snapshots. No requests or script execution."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from core import check, url


class Snapshot(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.head=self.body=self.in_title=False
        self.skip=0
        self.base=None
        self.lang=None
        self.links=[]
        self.canon=[]
        self.alternates=[]
        self.robots=[]
        self.titles=[]
        self.chars=0

    def handle_starttag(self, name, attrs):
        a=dict(attrs)
        if name in ("script","style","template","noscript"):
            self.skip+=1
        if self.skip:
            return
        if name=="html":
            self.lang=a.get("lang")
        if name=="head":
            self.head=True
        if name=="body":
            self.body=True
            self.head=False
        if name=="a" and a.get("href"):
            self.links.append(a["href"])
        if not self.head:
            return
        if name=="title":
            self.in_title=True
        if name=="base" and a.get("href") and self.base is None:
            self.base=a["href"]
        if name=="link" and a.get("href"):
            rel=(a.get("rel") or "").lower().split()
            if "canonical" in rel:
                self.canon.append(a["href"])
            if "alternate" in rel and a.get("hreflang"):
                self.alternates.append({"lang":a["hreflang"],"href":a["href"]})
        if name=="meta" and (a.get("name") or "").lower() in ("robots","googlebot"):
            self.robots.append(a.get("content") or "")

    def handle_endtag(self,name):
        if name in ("script","style","template","noscript"):
            self.skip=max(0,self.skip-1)
        if self.skip:
            return
        if name=="head":
            self.head=False
        if name=="title":
            self.in_title=False
        if name=="body":
            self.body=False

    def handle_data(self,data):
        if not self.skip:
            if self.in_title:
                self.titles.append(data)
            elif self.body:
                self.chars+=len(data.strip())


def extract(page, markup):
    page=url(page)
    parser=Snapshot()
    parser.feed(markup)
    parser.close()
    base=urljoin(page,parser.base or "")
    def resolve(values):
        found=set()
        for v in values:
            target=urljoin(base,v)
            if urlsplit(target).scheme in ("http","https"):
                found.add(url(target))
        return sorted(found)
    return dict(url=page,title=" ".join("".join(parser.titles).split()),html_lang=parser.lang,
                robots=", ".join(parser.robots),links=resolve(parser.links),canonical=resolve(parser.canon),
                alternates=parser.alternates,text_chars=parser.chars)


def read(page,path):
    check(path.stat().st_size<=16*1024*1024,"HTML file exceeds 16 MiB.")
    return extract(page,path.read_text(encoding="utf-8-sig"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--url",required=True)
    cli.add_argument("--html",required=True,type=Path)
    cli.add_argument("--rendered",type=Path)
    cli.add_argument("--out",required=True,type=Path)
    args=cli.parse_args()
    try:
        entry=read(args.url,args.html)
        if args.rendered:
            entry["rendered"]=read(args.url,args.rendered)
        with args.out.open("x",encoding="utf-8") as file:
            json.dump(entry,file,indent=2,ensure_ascii=False)
    except (ValueError,OSError) as exc:
        cli.error("Verify the URL, remove private parameters, use UTF-8 files and a new output path.")
