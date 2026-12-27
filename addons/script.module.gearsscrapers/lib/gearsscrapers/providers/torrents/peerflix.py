# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project
"""

from gearsscrapers.modules import sfport
from gearsscrapers.modules import source_utils

# addon.peerflix.mov (peerflix.mov until 2026-12). Spanish first, with English and dual audio releases. A stream's "title" is the release
# name, the file name, a line of language flags, then seeds, size and the tracker it came from; its "name" is the quality.


class source(sfport.ImdbProvider):
	name = 'peerflix'
	log = 'PEERFLIX'
	priority = 1
	base_link = 'https://addon.peerflix.mov'

	def row(self, stream):
		lines = (stream.get('title') or stream.get('description') or '').split('\n')
		name = source_utils.clean_name(lines[0].strip())
		if not name: return None
		label = (stream.get('name') or '').replace('Peerflix', '').strip()
		if label and source_utils.get_release_quality('.%s.' % name.lower(), '')[0] == 'SD' and label.lower() not in name.lower():
			name = '%s.%s' % (name, label.replace(' ', '.'))          # the release name leaves the quality out, Peerflix's own label has it
		name = source_utils.tag_foreign(name, (stream.get('infoHash') or '').lower(), lines)
		text = '\n'.join(lines)
		seeds, size = sfport.RE_SEEDS.search(text), sfport.RE_SIZE.search(text)
		return {'name': name, 'seeders': int(seeds.group(1)) if seeds else 0, 'size': size.group(1) if size else 0}
