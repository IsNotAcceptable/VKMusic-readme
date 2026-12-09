import requests

ITUNES = 'https://itunes.apple.com/search'
DEEZER = 'https://api.deezer.com/search'


def _itunes(artist, title):
    r = requests.get(ITUNES, params={
        'term': f'{artist} {title}',
        'entity': 'song',
        'limit': 1,
    }, timeout=10).json()

    results = r.get('results', [])
    if results:
        return results[0]['artworkUrl100'].replace('100x100bb', '600x600bb')
    return None


def _deezer(artist, title):
    r = requests.get(DEEZER, params={
        'q': f'artist:"{artist}" track:"{title}"',
    }, timeout=10).json()

    data = r.get('data', [])
    if data:
        return data[0]['album']['cover_xl']
    return None


def get_cover_url(artist, title):
    for source in (_itunes, _deezer):
        try:
            url = source(artist, title)
            if url:
                return url
        except Exception as e:
            print(f'{source.__name__} exception: {e}')
    return None
