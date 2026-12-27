#!/usr/bin/env python3
"""Optional manual snapshot from the exact public Are.na RSS feed, or a locally saved RSS XML file.
Stores only listing metadata and links; never retrieves media files.
"""
import argparse
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

FEED = "https://www.are.na/autonomousarchive-ytveqyyhfmm/bisan-ouda-wizard_bisan1-archive-press/feed/rss"
TARGET = Path(__file__).resolve().parent / "bisan-ouda-snapshot.json"

def url(value):
    if not value:
        return ""
    try:
        p = urlsplit(value.strip())
        return value.strip() if p.scheme == "https" and p.netloc and not p.username and not p.password else ""
    except ValueError:
        return ""

def classify(value, video=False):
    if not url(value):
        return None
    p = urlsplit(value)
    if re.search(r"\.(mp4|webm|mov|m4v|ogv)$", p.path, re.I) or video:
        return {"kind":"file","url":value}
    if p.hostname in ("youtube.com","www.youtube.com","m.youtube.com","youtu.be","www.youtube-nocookie.com"):
        ident= p.path.strip("/") if p.hostname == "youtu.be" else (parse_qs(p.query).get("v",[""])[0] or (p.path.split("/")[-1] if p.path.startswith(("/shorts/","/embed/","/live/")) else ""))
        if re.fullmatch(r"[A-Za-z0-9_-]{11}",ident):
            return {"kind":"youtube","url":"https://www.youtube-nocookie.com/embed/"+ident+"?playsinline=1"}
    if p.hostname in ("vimeo.com","www.vimeo.com","player.vimeo.com"):
        ident=p.path.strip("/").split("/")[-1]
        if ident.isdigit():
            return {"kind":"vimeo","url":"https://player.vimeo.com/video/"+ident}
    if p.hostname=="archive.org":
        match=re.match(r"^/(details|embed)/([A-Za-z0-9_.-]+)(?:/|$)",p.path)
        if match:
            return {"kind":"archive","url":"https://archive.org/embed/"+match[2]}
    return None

def parse(raw):
    root=ET.fromstring(raw)
    if root.tag!="rss" or root.find("channel") is None:
        raise ValueError("Not an RSS 2.0 feed")
    results={}
    for item in root.findall("./channel/item"):
        source=url(item.findtext("link"))
        if not source:
            continue
        playable=None
        for el in item.iter():
            if el.tag.split("}")[-1] not in ("enclosure","content"):
                continue
            candidate=url(el.attrib.get("url"))
            isvideo=el.attrib.get("type","").startswith("video/") or el.attrib.get("medium")=="video"
            if candidate and (isvideo or re.search(r"\.(mp4|webm|mov|m4v|ogv)$",urlsplit(candidate).path,re.I)):
                playable=classify(candidate,isvideo);break
        playable=playable or classify(source)
        m=re.search(r"/block/(\d+)",source)
        ident=m[1] if m else source
        row={"provider":"arena","publisher":"Are.na","identifier":ident,"entryId":"arena:"+ident,"title":(item.findtext("title") or "Untitled source").strip(),"sourceUrl":source,"originalUrl":source,"playable":playable,"linkStatus":"Are.na media" if playable else "Are.na source link","arenaKind":"RSS item","rightsNote":"Original source access and reuse rights may vary."}
        if playable and playable["kind"]=="file":
            row["mediaUrl"]=playable["url"]
        results[row["entryId"]]=row
    return list(results.values())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rss-file",type=Path,help="Use an RSS XML file already saved from the supplied Are.na feed")
    args=parser.parse_args()
    if args.rss_file:
        raw=args.rss_file.read_bytes()
    else:
        with urllib.request.urlopen(FEED,timeout=30) as response:
            raw=response.read(20_000_001)
    if len(raw)>20_000_000:
        raise ValueError("RSS exceeds 20 MB")
    items=parse(raw)
    if not items:
        raise ValueError("No usable source entries returned; existing snapshot left untouched")
    data={"source":FEED,"snapshotDate":datetime.now(timezone.utc).isoformat(),"coverage":"RSS entries only; full Are.na collection total unverified","items":items}
    tmp=TARGET.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
    tmp.replace(TARGET)
    print(f"Saved {len(items)} RSS entries to {TARGET.name}; these are not a full collection count.")
if __name__=="__main__":
    main()
