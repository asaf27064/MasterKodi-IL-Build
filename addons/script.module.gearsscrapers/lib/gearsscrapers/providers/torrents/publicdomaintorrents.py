# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

import hashlib
import html as _html
import re
from gearsscrapers.modules import client
from gearsscrapers.modules import sfport
from gearsscrapers.modules import workers

# publicdomaintorrents.info -- about a thousand public domain films (old classics). No search: the list of all titles is read and matched by
# the exact title. Only .torrent files are offered, so the infohash is worked out from the file.

BASE = 'https://www.publicdomaintorrents.info'
RE_ITEM = re.compile(r'href=nshowmovie\.html\?movieid=(\d+)>([^<]+)</a>')
RE_FILE = re.compile(r'href=\s*(http://www\.publicdomaintorrents\.com/bt/btdownload\.php\?type=torrent&file=[^>]+\.torrent)>([^<]+)</a>', re.I)
RE_MB = re.compile(r'([\d.]+)\s*MB', re.I)
_titles = []


def _end(data, i):
	"""The position after the bencoded value that starts at i."""
	c = data[i:i + 1]
	if c == b'i': return data.index(b'e', i) + 1
	if c in (b'l', b'd'):
		i += 1
		while data[i:i + 1] != b'e': i = _end(data, i)
		return i + 1
	colon = data.index(b':', i)
	return colon + 1 + int(data[i:colon])


def _infohash(data):
	if data[:1] != b'd': return None
	i = 1
	while data[i:i + 1] != b'e':
		k = _end(data, i)
		v = _end(data, k)
		if data[i:k] == b'4:info': return hashlib.sha1(data[k:v]).hexdigest()
		i = v
	return None


class source(sfport.Provider):
	name = 'publicdomaintorrents'
	log = 'PUBLICDOMAINTORRENTS'
	priority = 6
	pack_capable = False
	hasEpisodes = False

	def _find(self, data, queries):
		if 'tvshowtitle' in data or int(data.get('year') or 0) > 1985: return []
		if not _titles:
			_titles.extend(RE_ITEM.findall(client.request(BASE + '/nshowcat.html?category=ALL', timeout=12) or ''))
		squash = lambda s: re.sub(r'[^a-z0-9]+', ' ', _html.unescape(s).lower().replace("'", '')).strip()
		want, rows = squash(data['title']), []
		def work(mid, title):
			files = RE_FILE.findall(client.request('%s/nshowmovie.html?movieid=%s' % (BASE, mid), timeout=10) or '')
			if not files: return
			mb = lambda f: float((RE_MB.search(f[1]) or [0, 0])[1])
			best = max(files, key=mb)
			import requests
			r = requests.get(best[0], timeout=12, headers={'User-Agent': 'Mozilla/5.0'})
			hash = _infohash(r.content) if r.ok else None
			if hash: rows.append({'name': '%s %s DVDRip' % (_html.unescape(title).strip(), data['year']), 'hash': hash, 'seeders': 0, 'size': '%.0f MB' % mb(best)})
		threads = [workers.Thread(work, mid, title) for mid, title in _titles if squash(title) == want][:3]
		[i.start() for i in threads]
		[i.join() for i in threads]
		return rows
