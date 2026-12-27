# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

import json
import re
from gearsscrapers.modules import client
from gearsscrapers.modules import sfport

# rarbgdump.com -- a static archive of RARBG's own database (2.8M+ entries;
# RARBG itself has been dead since 2023). Confirmed live 2026-09-03 (ported
# from Starfleet's own investigation the same session, see
# resources/lib/torrent_sources.py's search_rarbgdump() docstring): real
# JSON API (POST /api/search {"query":...}), no Cloudflare interstitial
# actually in front of it despite the challenge-platform scripts the page
# itself loads. Every hit already carries a real 40-char btih hash plus its
# own seeders/leechers straight in the response -- no per-item resolve step
# needed. Since RARBG is dead, this is a frozen 2023 snapshot, not a live
# crawl -- seeder counts are whatever they were at RARBG's own last update,
# not current -- but the swarms themselves (DHT-level) can still be alive
# years later for anything popular enough. Each hit's own 'cat' field (e.g.
# "movies_x265_4k_hdr", "music_mp3", "games_pc_iso") is real per-source
# metadata, used here to drop non-video categories before they ever reach
# the title/quality filters below.

# The archive answers with a short list, so the year or the SxxExx is part of the query (sfport does that): the bare title of a show gave
# none of its episodes.

RARBGDUMP_API = 'https://rarbgdump.com/api/search'


class source(sfport.Provider):
	name = 'rarbgdump'
	log = 'RARBGDUMP'
	priority = 5

	def fetch(self, query):
		answer = client.request(RARBGDUMP_API, post=json.dumps({'query': query}), headers={'Content-Type': 'application/json'}, timeout=12)
		out = []
		for item in (json.loads(answer).get('results') or []) if answer else []:
			if not re.match(r'(movies|tv)', (item.get('cat') or '').lower()): continue
			out.append({'name': (item.get('title') or '').strip(), 'hash': item.get('hash') or '', 'seeders': int(item.get('seeders') or 0),
				'size': int(item.get('size') or 0)})
		return out
