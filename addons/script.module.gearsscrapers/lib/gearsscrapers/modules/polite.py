# ported from Starfleet's torrent_sources.py for gearsscrapers
"""
	gearsscrapers Project

	Requests to the public servers people host for everybody (Meteor, MediaFusion, Zilean, Bitmagnet, Comet, AIOStreams, Peerflix...). A server
	that refuses us is left alone for 6 hours, one that is busy or does not answer for 10 minutes: asking again at every search only makes a
	refusal last longer and holds the search up.
"""

import time
import requests
import xbmcgui
from gearsscrapers.modules import log_utils

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}


def _key(url):
	return 'gearsscrapers_rest_' + url.split('://', 1)[-1].split('/', 1)[0].lower()


def resting(url):
	try: return float(xbmcgui.Window(10000).getProperty(_key(url)) or 0) > time.time()
	except: return False


def request(url, headers=None, timeout=10):
	"""The text of the answer, or None when the server refuses, fails or is being left alone."""
	if resting(url): return None
	rest, why = 0, ''
	try:
		r = requests.get(url, headers=dict(HEADERS, **(headers or {})), timeout=timeout)
		if r.ok:
			r.encoding = 'utf-8'
			return r.text
		why = 'HTTP %s' % r.status_code
		rest = 6 * 3600 if r.status_code in (401, 403, 451) else 600 if r.status_code == 429 or r.status_code >= 500 else 0
	except requests.exceptions.Timeout:
		rest, why = 600, 'no answer in time'
	except Exception as e:          # the device itself may be offline: nothing is held against the server
		why = type(e).__name__
	if rest: xbmcgui.Window(10000).setProperty(_key(url), '%d' % (time.time() + rest))
	log_utils.log('%s: %s%s' % (url.split('://', 1)[-1].split('/', 1)[0], why, ', left alone for %d minutes' % (rest // 60) if rest else ''), level=log_utils.LOGWARNING)
	return None


def first(bases, path, headers=None, timeout=10):
	"""The first answer with something in it from several servers that run the same service."""
	for base in bases:
		answer = request(base + path, headers, timeout)
		if answer and answer.strip() not in ('[]', '{}', 'null', '{"streams":[]}', '{"streams": []}'): return answer
	return None
