# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

import re
import time
from urllib.parse import unquote_plus
from gearsscrapers.modules import client
from gearsscrapers.modules import sfport
from gearsscrapers.modules import workers

# developify.ca -- lists of the most seeded and the newest movies and shows, no search: the lists are read (kept for 30 minutes) and the
# title is looked up in them. Good for what is popular or new.

RE_ROW = re.compile(
	r'title="magnet:\?xt=urn:btih:([A-Fa-f0-9]{40})&amp;dn=([^&"]{3,400})[^"]{0,2000}"(.{0,4000}?)class="seeders"[^>]{0,80}>.{0,300}?(\d+)\s*</span>', re.S)
RE_SIZE = re.compile(r'class="size-cell"[^>]{0,80}>\s*([\d.,]+\s*[KMGT]B)', re.I)
_lists = {}


def _list(page):
	kept = _lists.get(page)
	if kept and time.time() - kept[0] < 1800: return kept[1]
	rows = []
	for hash, name, mid, seeds in RE_ROW.findall(client.request('https://developify.ca/%s' % page, timeout=9) or ''):
		size = RE_SIZE.search(mid)
		rows.append((hash.lower(), unquote_plus(name.replace('&amp;', '&')).strip(), size.group(1) if size else 0, int(seeds)))
	if rows: _lists[page] = (time.time(), rows)
	return rows


class source(sfport.Provider):
	name = 'developify'
	log = 'DEVELOPIFY'
	priority = 4

	def _find(self, data, queries):
		kind = 'tv' if 'tvshowtitle' in data else 'movies'
		pages = ['top_seeded_%s' % kind] + ['top_seeded_%s?page=%d' % (kind, n) for n in (2, 3, 4)] + ['newest_%s' % kind, 'newest_%s?page=2' % kind]
		found = {}
		def work(page): found[page] = _list(page)
		threads = [workers.Thread(work, p) for p in pages]
		[i.start() for i in threads]
		[i.join() for i in threads]
		squash = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower().replace("'", '')).strip()
		want, rows, seen = squash(data['tvshowtitle'] if kind == 'tv' else data['title']), [], set()
		for page in pages:
			for hash, name, size, seeds in found.get(page) or []:
				if hash in seen or not (squash(name) + ' ').startswith(want + ' '): continue
				seen.add(hash)
				rows.append({'name': name, 'hash': hash, 'seeders': seeds, 'size': size})
		return rows
