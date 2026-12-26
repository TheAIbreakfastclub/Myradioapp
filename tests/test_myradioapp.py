"""Tests de Myradioapp dans un vrai navigateur, sans réseau : annuaire et son sont simulés.

    python tests/test_myradioapp.py

APP_CHROME : chemin d'un Chrome déjà installé (facultatif).
"""
import io
import json
import math
import os
import re
import struct
import wave
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / 'index.html').as_uri()
CORS = {'Access-Control-Allow-Origin': '*'}
COUNTS = {'FR': 19, 'GB': 17, 'US': 12, 'AU': 15, 'CA': 9}


def tone():
    """Une minute de son, pour simuler un flux."""
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setparams((1, 2, 8000, 0, 'NONE', ''))
        w.writeframes(b''.join(struct.pack('<h', int(3000 * math.sin(i / 3))) for i in range(480000)))
    return out.getvalue()


WAV = tone()
DIRECTORY = ['Radio Nova', 'Radio Nova Bruxelles', '<img src=x onerror=alert(1)>', 'Un nom de radio vraiment très long pour un téléphone']


SHOWS = ['La Science', 'Une chronique', '<b>Piège</b>']


def chart(count=3):
    return {'feed': {'entry': [
        {'id': {'attributes': {'im:id': str(i)}}, 'im:name': {'label': n}, 'im:artist': {'label': 'Studio'}, 'im:image': [],
         'summary': {'label': 'Résumé'}, 'category': {'attributes': {'im:id': '1533', 'label': 'Sciences'}},
         'link': {'attributes': {'href': 'https://podcasts.apple.com/x'}}} for i, n in enumerate(SHOWS[:count])]}}


def apple(url):
    """Réponses simulées d'Apple Podcasts."""
    if '/rss/toppodcasts/' in url:
        return chart()
    if '/lookup' in url:
        return {'results': [{'kind': 'podcast'}] + [
            {'trackId': i, 'trackName': f'Épisode {i}', 'episodeUrl': f'http://son.test/ep{i}.wav', 'episodeContentType': 'audio',
             'releaseDate': f'2026-12-0{i}T06:00:00Z', 'trackTimeMillis': 60000} for i in (1, 2)]}
    return {'results': [
        {'collectionId': 7, 'collectionName': 'Climat', 'artistName': 'Studio', 'genreIds': ['1537', '26'], 'collectionViewUrl': 'https://podcasts.apple.com/y'},
        {'collectionId': 8, 'collectionName': 'Climat au bureau', 'artistName': 'Studio', 'genreIds': ['1321', '26'], 'collectionViewUrl': 'https://podcasts.apple.com/z'}]}


class Net:
    """Remplace Internet. `down` : morceaux d'adresses en panne."""

    def __init__(self):
        self.down, self.seen, self.cors = set(), [], True

    def __call__(self, route):
        url = route.request.url
        if url.startswith(('file:', 'data:', 'blob:')):
            return route.continue_()
        self.seen.append(url)
        if any(part in url for part in self.down):
            return route.abort()
        if 'itunes.apple.com' in url:
            data = json.dumps(apple(url))
            call = parse_qs(urlparse(url).query).get('callback')
            if call:
                return route.fulfill(body=f'{call[0]}({data});', content_type='text/javascript')
            if not self.cors:                   # lecture directe refusée par le navigateur
                return route.abort()
            return route.fulfill(body=data, content_type='application/json', headers=CORS)
        if 'radio-browser.info' in url:
            query = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
            rows = []
            if '/stations/search' in url:
                rows = [
                    {'stationuuid': f'u{i}', 'name': n, 'url': '', 'url_resolved': f'https://flux.test/{i}', 'favicon': '',
                     'tags': 'pop', 'country': 'Belgium', 'countrycode': 'BE', 'bitrate': 128, 'hls': 0}
                    for i, n in enumerate(DIRECTORY) if query.get('name', '').lower() in n.lower()]
            return route.fulfill(json=rows, headers=CORS)
        return route.fulfill(body=WAV, content_type='audio/wav')


def check_files():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    block = html[html.index('const MAIN = {'):html.index('const isHls')]
    urls = re.findall(r"'(https?://[^']+)'", block)
    assert all(u.startswith('https://') for u in urls), 'flux non sécurisé'
    assert len(urls) == len(set(urls)), 'adresse en double'
    manifest = json.loads((ROOT / 'manifest.webmanifest').read_text(encoding='utf-8'))
    for icon in manifest['icons']:
        assert (ROOT / icon['src']).is_file(), icon['src']
    files = re.search(r'FILES = \[(.*?)\]', (ROOT / 'sw.js').read_text(encoding='utf-8')).group(1)
    for name in re.findall(r"'([^']+)'", files):
        assert (ROOT / name).exists(), name
    for doc in [*ROOT.glob('*.md'), *(ROOT / 'docs').glob('*.md')]:
        text = doc.read_text(encoding='utf-8')
        for link in re.findall(r'\]\(([^)#]+)\)|src="([^"]+)"', text):
            target = link[0] or link[1]
            if not target.startswith('http'):
                assert (doc.parent / target).exists(), f'{doc.name} : lien cassé {target}'


def check_lists(page, net):
    total = 0
    names = {'FR': 'France', 'GB': 'Royaume-Uni', 'US': 'États-Unis', 'AU': 'Australie', 'CA': 'Canada'}
    for code, count in COUNTS.items():
        page.locator('#countries button', has_text=names[code]).click()
        expect(page.locator('.row')).to_have_count(count)
        total += count
    page.locator('#countries button', has_text='Monde').click()
    expect(page.locator('.row')).to_have_count(total)
    assert page.evaluate('document.documentElement.scrollWidth') <= 360, 'débordement horizontal'


def check_search(page, net):
    page.click('#findBtn')
    expect(page.locator('#q')).to_be_focused()
    for text, expected in {'bbc 4': 'BBC Radio 4', 'cherie': 'Chérie FM', 'nova bruxelles': 'Radio Nova Bruxelles'}.items():
        page.fill('#q', text)
        expect(page.locator('.row b')).to_have_text([expected])
    expect(page.locator('.row small')).to_contain_text('Belgique')
    page.fill('#q', 'img src')     # un nom piégé reste du texte
    expect(page.locator('.row b')).to_have_text(['<img src=x onerror=alert(1)>'])
    page.fill('#q', 'zzzz')
    expect(page.locator('#status')).to_contain_text('Aucune station')
    page.click('#clear')
    expect(page.locator('#title')).to_have_text('Principales radios')
    expect(page.locator('.row')).to_have_count(COUNTS['FR'])


def check_player(page, net):
    state = page.locator('#pState')
    page.locator('.row', has_text='Europe 1').click()
    expect(state).to_have_text('En direct')
    page.click('#play')
    expect(state).to_have_text('À l’arrêt')
    assert page.evaluate("document.getElementById('audio').getAttribute('src')") is None, 'flux non coupé'
    page.click('#next')
    expect(page.locator('#pName')).to_have_text('France Inter')
    expect(state).to_have_text('En direct')
    page.evaluate("document.getElementById('audio').pause()")   # appel téléphonique
    expect(state).to_have_text('À l’arrêt')


def check_backup(page, net):
    net.down.add('fip-midfi')
    net.seen.clear()
    page.locator('.stop', has_text='FIP').click()
    page.wait_for_timeout(3000)
    used = [u for u in net.seen if 'fip.m3u8' in u or 'hls.min.js' in u]
    assert used, "l'adresse de secours n'est pas utilisée"


def check_failure(page, net):
    net.down.add('europe1')
    page.locator('.row', has_text='Europe 1').click()
    expect(page.locator('#pState')).to_have_text('Flux indisponible', timeout=20000)
    net.down.clear()
    page.click('#play')
    expect(page.locator('#pState')).to_have_text('En direct')


def check_favourites(page, net):
    expect(page.locator('.stop')).to_have_count(7)
    page.locator('li', has_text='Europe 1').locator('.fav').click()
    page.click('#addBtn')
    page.fill('#addName', 'Ma radio')
    page.fill('#addUrl', 'https://flux.test/perso')
    page.click('#addForm .main')
    expect(page.locator('#pState')).to_have_text('En direct')
    page.reload()
    expect(page.locator('.stop')).to_have_count(9)
    expect(page.locator('#pName')).to_have_text('Ma radio')


def check_timer(page, net):
    page.clock.install()
    page.reload()
    page.locator('.row', has_text='Europe 1').click()
    expect(page.locator('#pState')).to_have_text('En direct')
    page.click('#sleepBtn')
    page.locator('#sleepOpts button', has_text='15 min').click()
    expect(page.locator('#sleepBtn')).to_have_text('Arrêt 15 min')
    page.clock.fast_forward('15:10')
    expect(page.locator('#pState')).to_have_text('À l’arrêt')


def check_podcasts(page, net):
    rows, title = page.locator('#list .row b'), page.locator('#title')
    page.click('#tabPods')
    expect(title).to_have_text('Top France')
    expect(rows).to_have_text(SHOWS)            # un nom piégé reste du texte
    expect(page.locator('.rank').first).to_have_text('1')
    expect(page.locator('#countries [data-v=""]')).to_be_hidden()
    page.locator('#cats button', has_text='Sciences').click()
    page.locator('#themes button', has_text='Chimie').click()
    expect(title).to_have_text('Top France · Chimie')
    page.locator('#countries button', has_text='Canada').click()
    expect(title).to_have_text('Top Canada · Chimie')
    assert '/ca/rss/toppodcasts/limit=100/genre=1539/json' in net.seen[-1], net.seen[-1]
    page.click('#themes [data-v="1537"]')          # Nature
    page.fill('#q', 'climat')                   # recherche filtrée par thème
    expect(rows).to_have_text(['Climat'])
    page.locator('#cats button', has_text='Top général').click()
    expect(rows).to_have_text(['Climat', 'Climat au bureau'])
    assert page.evaluate('document.documentElement.scrollWidth') <= 360, 'débordement horizontal'


def check_episodes(page, net):
    state = page.locator('#pState')
    page.click('#tabPods')
    page.locator('#list .row').first.click()
    expect(page.locator('#eps b')).to_have_text(['Épisode 2', 'Épisode 1'])   # le plus récent d'abord
    page.click('#follow')
    page.locator('#eps .row').first.click()
    expect(state).to_have_text('La Science')
    assert net.seen[-1].startswith('https://son.test/'), 'épisode non sécurisé'
    page.click('#next')
    page.wait_for_function("document.getElementById('audio').currentTime > 29")
    page.click('#play')
    expect(state).to_have_text('En pause')
    page.click('#speed')
    expect(page.locator('#speed')).to_have_text('1,25×')
    page.reload()                               # la position survit à la fermeture
    expect(page.locator('#tNow')).to_have_text(re.compile(r'0:(29|3\d)'))
    page.click('#play')
    page.wait_for_function("document.getElementById('audio').currentTime > 29")
    expect(state).to_have_text('La Science')
    page.locator('#cats button', has_text='Mes podcasts').click()
    expect(page.locator('#list .row b')).to_have_text(['La Science'])
    page.locator('#list .row').first.click()
    page.go_back()                              # bouton Retour du téléphone
    expect(page.locator('#browse')).to_be_visible()
    page.click('#tabRadios')
    page.locator('.row', has_text='Europe 1').click()
    expect(state).to_have_text('En direct')
    expect(page.locator('#seek')).to_be_hidden()


def check_apple_without_cors(page, net):
    net.cors = False
    page.click('#tabPods')
    expect(page.locator('#list .row')).to_have_count(3)
    assert 'callback=' in net.seen[-1]


def check_landing(page, net):
    page.goto((ROOT / 'accueil.html').as_uri())
    page.locator('#stage').scroll_into_view_if_needed()
    box = page.locator('#stage').bounding_box()
    for x, y, name in ((122, 168, 'Radio'), (288, 262, 'Podcasts')):
        page.mouse.move(box['x'] + box['width'] * x / 400, box['y'] + box['height'] * y / 400)
        expect(page.locator('#found a')).to_have_text(name)
    assert page.evaluate('document.documentElement.scrollWidth') <= 360, 'débordement horizontal'
    target = page.locator('#found a').get_attribute('href')
    assert target == './#podcasts'
    page.goto(PAGE + target[2:])                # l'appli s'ouvre dans la bonne rubrique
    expect(page.locator('#tabPods')).to_have_attribute('aria-pressed', 'true')


def main():
    check_files()
    print('ok  fichiers')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('APP_CHROME'), args=['--no-sandbox'])
        for check in (check_lists, check_search, check_player, check_backup, check_failure, check_favourites, check_timer,
                      check_podcasts, check_episodes, check_apple_without_cors, check_landing):
            context = browser.new_context(viewport={'width': 360, 'height': 740}, locale='fr-FR')
            net, errors = Net(), []
            context.route('**/*', net)
            page = context.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(PAGE)
            expect(page.locator('.row')).to_have_count(COUNTS['FR'])
            check(page, net)
            assert not errors, errors
            context.close()
            print('ok ', check.__name__[6:])
        browser.close()


if __name__ == '__main__':
    main()
