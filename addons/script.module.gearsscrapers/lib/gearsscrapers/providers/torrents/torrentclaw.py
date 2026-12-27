# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

from gearsscrapers.modules import sfport
from gearsscrapers.modules import source_utils

# torrentclaw.com -- about 15 releases a title by IMDb id. The release name is in behaviorHints; entries without an infoHash are notices of
# the site itself and are left out.


class source(sfport.ImdbProvider):
	name = 'torrentclaw'
	log = 'TORRENTCLAW'
	priority = 2
	base_link = 'https://torrentclaw.com/api/stremio'

	def row(self, stream):
		hints = stream.get('behaviorHints') or {}
		text = stream.get('title') or stream.get('description') or ''
		name = source_utils.clean_name((hints.get('folderName') or hints.get('filename') or '').strip())
		if not name: return None
		name = source_utils.tag_foreign(name, (stream.get('infoHash') or '').lower(), text.split('\n'))
		seeds, size = sfport.RE_SEEDS.search(text), sfport.RE_SIZE.search(text)
		return {'name': name, 'seeders': int(seeds.group(1)) if seeds else 0, 'size': size.group(1) if size else 0}
