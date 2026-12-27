#!/usr/bin/env python3
"""Regenerate channel RSS and OPML files from settings.json (Python 3, no dependencies)."""
from pathlib import Path
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
from urllib.parse import quote
import json
import re
import uuid
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SITE = 'https://alihart-writes.github.io/archive-relay/'
ATOM = 'http://www.w3.org/2005/Atom'
MEDIA = 'http://search.yahoo.com/mrss/'
ET.register_namespace('atom', ATOM)
ET.register_namespace('media', MEDIA)

def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def sub(parent, tag, value=None, **attrs):
    element = ET.SubElement(parent, tag, attrs)
    if value is not None:
        element.text = str(value)
    return element

def save(tree, path):
    ET.indent(tree, space='  ')
    ET.ElementTree(tree).write(path, encoding='utf-8', xml_declaration=True)

def generate():
    config = json.loads((ROOT / 'settings.json').read_text())
    opml = ET.Element('opml', version='2.0')
    head = sub(opml, 'head')
    sub(head, 'title', 'Archive Relay — Channel subscriptions')
    body = sub(opml, 'body')
    group = sub(body, 'outline', text='Archive Relay', title='Archive Relay')
    count = 0
    date = config.get('catalogUpdated')
    build = format_datetime(datetime.fromisoformat(date).replace(tzinfo=timezone.utc), usegmt=True) if date else None
    for c in config['channels']:
        name = c['name']
        display = c.get('displayName', name)
        label = (c['channelNumber']+' - '+display) if c.get('channelNumber') else display
        key = c.get('channelSlug') or slug(name)
        if c.get('feedUrl') and c.get('arenaSlug'):
            sub(group, 'outline', text=label, title='Archive Relay — '+label, type='rss', xmlUrl=c['feedUrl'], htmlUrl=SITE+'?channel='+quote(key))
            print(f'{name}: external RSS source; total unverified')
            continue
        filename = f'rss-{key}.xml'
        page = SITE + '?channel=' + quote(key)
        feed = ET.Element('rss', version='2.0')
        channel = sub(feed, 'channel')
        sub(channel, 'title', f'Archive Relay — {label}')
        sub(channel, 'link', page)
        sub(channel, 'description', f'Archival moving images in the {display} channel. Archive-listed MP4 records and publisher playback links; file availability and rights may vary.')
        sub(channel, 'language', 'en')
        if build:
            sub(channel, 'lastBuildDate', build)
        sub(channel, '{'+ATOM+'}link', href=SITE+filename, rel='self', type='application/rss+xml')
        featured = [p for p in c.get('featured', []) if p.get('linkStatus') in ('Archive-listed MP4','Official playback only')]
        # Reverse catalog insertion order so newly appended entries appear first, without inventing dates.
        for p in reversed(featured):
            title = p['title']
            year = p.get('year')
            source = p['sourceUrl']
            status = p['linkStatus']
            direct = p.get('mediaUrl') if status == 'Archive-listed MP4' else None
            item = sub(channel, 'item')
            sub(item, 'title', f'{title} ({year})' if year else title)
            sub(item, 'link', source)
            stable_key = p.get('entryId') or p['identifier']
            sub(item, 'guid', 'urn:uuid:'+str(uuid.uuid5(uuid.NAMESPACE_URL, SITE+'catalog/'+stable_key)), isPermaLink='false')
            sub(item, 'category', name)
            parts = [f'<p>{escape(status)} · {escape(p.get("publisher") or p.get("provider") or "Source publisher")}</p>']
            if direct:
                parts.append(f'<p><a href="{escape(direct, quote=True)}">Open MP4 file</a></p>')
                sub(item, '{'+MEDIA+'}content', url=direct, type='video/mp4', medium='video')
            else:
                parts.append(f'<p><a href="{escape(source, quote=True)}">Watch at the original publisher</a></p>')
            parts.append(f'<p><a href="{escape(source, quote=True)}">Original source record</a></p>')
            if p.get('rightsNote'):
                parts.append(f'<p>{escape(p["rightsNote"])}</p>')
            sub(item, 'description', ''.join(parts))
        save(feed, ROOT/filename)
        sub(group, 'outline', text=label, title='Archive Relay — '+label, type='rss', xmlUrl=SITE+filename, htmlUrl=page)
        print(f'{filename}: {len(featured)} entries')
        count += len(featured)
    save(opml, ROOT/'archive-relay-feeds.opml')
    print(f'{len(config["channels"])} feeds, {count} channel entries')

if __name__ == '__main__':
    generate()
