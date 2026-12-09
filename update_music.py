from vk import get_vk_music
from covers import get_cover_url
from card import generate_svg
from readme import update_readme
from cache import get_last_track, save_last_track

if __name__ == '__main__':
    artist, title = get_vk_music()
    is_now_playing = bool(artist and title)
    
    if is_now_playing:
        cover_url = get_cover_url(artist, title)
        prev_artist, prev_title, prev_cover = get_last_track()
        if not cover_url and (prev_artist, prev_title) == (artist, title):
            cover_url = prev_cover
        save_last_track(artist, title, cover_url)
    else:
        artist, title, cover_url = get_last_track()

    print(f'Трек: {artist} - {title}, обложка: {cover_url}')

    svg = generate_svg(artist, title, cover_url, is_now_playing=is_now_playing)

    with open('music-card.svg', 'w', encoding='utf-8') as f:
        f.write(svg)
    print('SVG сохранён')

    update_readme('./music-card.svg')
