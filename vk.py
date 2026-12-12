import os
import re
import requests

SEPAR = re.compile(r'\s[---]\s|[--]')
PREF = re.compile(r'^\w(]+')

def parse_status(text):
    """'🎵 Artist — Title' -> ('Artist', 'Title'), иначе (None, None)"""
    text = PREFIX.sub('', text or '').strip()
    parts = SEPARATOR.split(text, maxsplit=1)
    if len(parts) == 2 and parts[0].strip() and parts[1].strip():
        return parts[0].strip(), parts[1].strip()
    return None, None

def get_vk_music():
    try:
        r = requests.get('https://api.vk.com/method/status.get', timeout=10, params={
            'access_token': os.environ['VK_TOKEN'],
            'v': '5.131'
        }).json()


    except Exception as e:
        print(f'VK exception: {e}')
        return None, None

    if 'error' in r:
        print(f"VK error: {r['error']}")
        return None, None

    text = r.get('response', {}).get('text', '')
    print(f'VK status: {text!r}')
    return parse_status(text)
