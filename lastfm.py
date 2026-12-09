import os
import requests

# tmp placeholder
tmp_pl = '2a96cbd8b46e442fc41c2b86b821562f'

def _lastfm(method, **params):
    return requests.get('https://ws.audioscrobbler.com/2.0/', params={
        'method': method,
        'api_key': os.environ['LASTFM_API_KEY'],
        'format': 'json',
        'autocorrect': 1,
        **params,
    }, timeout=10).json()

def _image(images):
    for img in reversed(images or []):
        url = img.get('#text', '')
        if url and tmp_pl not in url:
            return url
    return None

def get_cover_url(artist, title):
    try:
        album = _lastfm('track.getInfo', artist=artist, track=title).get('track', {}).get('album', {})
        url = _image(album.get('image'))
        if url:
            return url

        if album.get('title'):
            info = _lastfm('album.getInfo', artist=artist, album=album['title'])
            return _image(info.get('album', {}).get('image'))

    except Exception as e:
        print(f"Last.fm exception: {e}")

    return None
