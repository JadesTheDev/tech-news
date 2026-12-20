"""Collect public RSS/Atom headlines. Never scrape paywalled articles."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request
import feedparser

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/data/news.json"
SOURCES = [["Ars Technica","Technology","https://feeds.arstechnica.com/arstechnica/index"],["MIT Technology Review","Science","https://www.technologyreview.com/feed/"],["IEEE Spectrum","Hardware","https://spectrum.ieee.org/customfeeds/feed/all-topics/rss"],["The Verge","Technology","https://www.theverge.com/rss/index.xml"],["OpenAI","AI","https://openai.com/news/rss.xml"],["Google DeepMind","AI","https://deepmind.google/blog/rss.xml"],["Hugging Face","AI","https://huggingface.co/blog/feed.xml"],["NVIDIA","Hardware","https://blogs.nvidia.com/feed/"]]
UTC = dt.timezone.utc

def canonical(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return ""
    query = urllib.parse.urlencode([(k,v) for k,v in urllib.parse.parse_qsl(p.query) if not k.lower().startswith("utm_") and k not in ("fbclid","gclid")])
    return urllib.parse.urlunsplit((p.scheme,p.netloc,p.path,query,""))

def category(title, default):
    t = title.lower()
    for cat, pattern in [
        ("Security", r"\b(cybersecurity|ransomware|malware|vulnerability|zero.day|data breach)\b"),
        ("Sustainability", r"\b(climate|renewable|solar|wind power|carbon|emissions|energy efficiency|water consumption|clean energy|data center cooling)\b"),
        ("AI", r"\b(ai|artificial intelligence|llm|machine learning|chatgpt)\b"),
        ("Software", r"\b(python|kotlin|javascript|database|sql|developer|programming|open.source|software)\b")]:
        if re.search(pattern,t):
            return cat
    return default

def collect(source):
    name, default, url = source
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"PersonalTechNews/1.0 RSS reader"})
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read(5_000_001)
        if len(raw)>5_000_000:
            raise ValueError("feed exceeds size limit")
        feed = feedparser.parse(raw)
        if not feed.entries:
            raise ValueError("no entries in feed")
        rows=[]
        for e in feed.entries[:60]:
            link=canonical(e.get("link",""))
            title=" ".join(str(e.get("title","")).split())
            if not link or not title:
                continue
            stamp=e.get("published_parsed") or e.get("updated_parsed")
            published=dt.datetime(*stamp[:6],tzinfo=UTC).isoformat() if stamp else None
            rows.append(dict(id=hashlib.sha256(link.encode()).hexdigest()[:24],title=title,url=link,source=name,category=category(title,default),published=published))
        if not rows:
            raise ValueError("no usable headlines")
        return rows,dict(name=name,status="OK",count=len(rows))
    except Exception as exc:
        print(name, type(exc).__name__, str(exc))
        return [],dict(name=name,status="Unavailable; previous headlines retained")

def main():
    previous=json.loads(OUT.read_text()) if OUT.exists() else {}
    rows={a["id"]:a for a in previous.get("articles",[])}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(collect,SOURCES))
    health=[]
    for items,status in results:
        health.append(status)
        for item in items:
            rows[item["id"]]=item
    ordered=sorted(rows.values(),key=lambda a:a.get("published") or "",reverse=True)
    seen=set()
    unique=[]
    for item in ordered:
        key=re.sub(r"\W+"," ",item["title"].casefold()).strip()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    updated=dt.datetime.now(UTC).isoformat() if any(items for items,_ in results) else previous.get("updated_at")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(dict(updated_at=updated,sources=health,articles=unique[:600]),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if not any(items for items,_ in results):
        print("All feeds unavailable; retained previous data.")

if __name__=="__main__":
    main()
