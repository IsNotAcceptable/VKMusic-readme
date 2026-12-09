import base64
from io import BytesIO
from xml.sax.saxutils import escape

import requests
from colorthief import ColorThief
from PIL import Image


def _esc(text):
    return escape(text, {'"': '&quot;', "'": '&apos;'})

FALLBACK_COLORS = [(30, 10, 60), (60, 20, 100)]
WIDTH, HEIGHT = 480, 120
COVER_PX = 192  # обложка рисуется 96x96, 192 — запас под retina; JPEG получается ~5–10 КБ

STYLE = """
      @keyframes wm { 0% { transform: translateX(0) } 100% { transform: translateX(-50%) } }
      @keyframes wm2 { 0% { transform: translateX(0) } 100% { transform: translateX(50%) } }
      @keyframes pulse { 0%, 100% { opacity: 1 } 50% { opacity: 0.5 } }
      .wa { animation: wm 6s linear infinite; }
      .wb { animation: wm2 9s linear infinite; }
      .ring { animation: pulse 2s ease-in-out infinite; }
"""


def _hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(*rgb)


def _dark(rgb, factor):
    return tuple(int(c * factor) for c in rgb)


def _truncate(text, max_chars):
    return text if len(text) <= max_chars else text[:max_chars - 1] + '…'


def _load_cover(url):
    """Скачивает обложку один раз.
    Возвращает (палитра, data-URI уменьшенного JPEG) или (None, None)."""
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        img = Image.open(BytesIO(resp.content)).convert('RGB')
        img.thumbnail((COVER_PX, COVER_PX))

        buf = BytesIO()
        img.save(buf, format='JPEG', quality=85)
        jpeg = buf.getvalue()

        palette = ColorThief(BytesIO(jpeg)).get_palette(color_count=3, quality=1)
        return palette, 'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode('ascii')
    except Exception as e:
        print(f'Cover exception: {e}')
        return None, None


def generate_svg(artist, title, cover_url, is_now_playing=True):
    palette, cover_uri = _load_cover(cover_url) if cover_url else (None, None)
    palette = palette or FALLBACK_COLORS

    accent = _hex(palette[0])
    c1 = _hex(_dark(palette[0], 0.35))
    c2 = _hex(_dark(palette[1] if len(palette) > 1 else palette[0], 0.25))

    if cover_uri:
        cover = (f'<image href="{cover_uri}" x="12" y="12" width="96" height="96" '
                 'clip-path="url(#cover-clip)" preserveAspectRatio="xMidYMid slice"/>')
    else:
        cover = (f'<rect x="12" y="12" width="96" height="96" rx="8" fill="{accent}" opacity="0.5"/>'
                 '<text x="60" y="70" text-anchor="middle" font-size="36" fill="white">♫</text>')

    # Весь пользовательский текст экранируем: "&", "<" и т.п. ломают XML целиком
    label = 'СЕЙЧАС ИГРАЕТ' if is_now_playing else 'ПОСЛЕДНЯЯ ПРОСЛУШАННАЯ'
    title_line = _esc(_truncate(title, 28)) if title else 'Ничего не играет'
    artist_line = _esc(_truncate(artist, 32)) if artist else ''
    a11y = _esc(f'{artist} — {title}' if artist and title else 'Ничего не играет')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{a11y}">
  <title>{a11y}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
      <stop offset="60%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cover-clip"><rect x="12" y="12" width="96" height="96" rx="8"/></clipPath>
    <clipPath id="card-clip"><rect width="{WIDTH}" height="{HEIGHT}" rx="16"/></clipPath>
    <style>{STYLE}</style>
  </defs>

  <rect width="{WIDTH}" height="{HEIGHT}" rx="16" fill="url(#bg)"/>
  <rect width="{WIDTH}" height="{HEIGHT}" rx="16" fill="url(#fade)"/>

  <g clip-path="url(#card-clip)">
    <g class="wa"><path fill="rgba(255,255,255,0.06)" d="M0,95 C60,82 120,108 180,95 C240,82 300,108 360,95 C420,82 480,108 540,95 C600,82 660,108 720,95 L720,120 L0,120 Z"/></g>
    <g class="wb"><path fill="rgba(255,255,255,0.04)" d="M0,102 C80,90 160,114 240,102 C320,90 400,114 480,102 C560,90 640,114 720,102 L720,120 L0,120 Z"/></g>
  </g>

  {cover}
  <rect x="12" y="12" width="96" height="96" rx="8" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>

  <text x="124" y="36" font-family="Arial,sans-serif" font-size="10" fill="rgba(255,255,255,0.45)" font-weight="600" letter-spacing="1.5">{label}</text>
  <text x="124" y="60" font-family="Arial,sans-serif" font-size="17" fill="white" font-weight="700">{title_line}</text>
  <text x="124" y="80" font-family="Arial,sans-serif" font-size="13" fill="rgba(255,255,255,0.6)">{artist_line}</text>

  <rect x="124" y="96" width="220" height="3" rx="2" fill="rgba(255,255,255,0.1)"/>
  <rect x="124" y="96" width="90" height="3" rx="2" fill="{accent}" opacity="0.8"/>

  <circle class="ring" cx="415" cy="60" r="28" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.12)" stroke-width="1"/>
  <circle cx="415" cy="60" r="22" fill="rgba(255,255,255,0.12)"/>
  <polygon points="409,50 409,70 431,60" fill="white" opacity="0.9"/>
</svg>
'''
