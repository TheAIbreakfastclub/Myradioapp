"""Tests d'Ondes dans un vrai navigateur, sans réseau : annuaire et son sont simulés.

    python tests/test_ondes.py

ONDES_CHROME : chemin d'un Chrome déjà installé (facultatif).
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


class Net:
    """Remplace Internet. `down` : morceaux d'adresses en panne."""

    def __init__(self):
        self.down, self.seen = set(), []

    def __call__(self, route):
        url = route.request.url
        if url.startswith(('file:', 'data:', 'blob:')):
            return route.continue_()
        self.seen.append(url)
        if any(part in url for part in self.down):
            return route.abort()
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
    expect(page.locator('#sleepBtn')).to_have_text('Arrêt dans 15 min')
    page.clock.fast_forward('15:10')
    expect(page.locator('#pState')).to_have_text('À l’arrêt')


def main():
    check_files()
    print('ok  fichiers')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('ONDES_CHROME'), args=['--no-sandbox'])
        for check in (check_lists, check_search, check_player, check_backup, check_failure, check_favourites, check_timer):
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
