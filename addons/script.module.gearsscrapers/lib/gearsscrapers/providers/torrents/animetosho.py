# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

import json
from urllib.parse import urlencode
from gearsscrapers.modules import client
from gearsscrapers.modules import sfport

# feed.animetosho.net/json (the .org address is gone) -- keyless JSON search for anime releases. Its magnet_uri has a base32 hash; the plain
# info_hash field next to it is used instead.


class source(sfport.Provider):
	name = 'animetosho'
	log = 'ANIMETOSHO'
	priority = 5
	anime = True

	def fetch(self, query):
		answer = client.request('https://feed.animetosho.net/json?%s' % urlencode({'q': query}), timeout=8)
		return [{'name': i.get('torrent_name') or i.get('title') or '', 'hash': i.get('info_hash') or '', 'seeders': i.get('seeders') or 0,
			'size': i.get('total_size') or 0} for i in (json.loads(answer) if answer else [])]
