import json, unittest
from pathlib import Path
from html.parser import HTMLParser


class PageMarkup(HTMLParser):
    """Inspección de etiquetas reales, no coincidencias en comentarios o scripts."""

    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.scripts = []
        self._script = None
        self._noscript = 0
        self.feed(Path(path).read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == 'noscript':
            self._noscript += 1
        self.elements.append((tag, dict(attrs), self._noscript > 0))
        if tag == 'script':
            self._script = []

    def handle_endtag(self, tag):
        if tag == 'script' and self._script is not None:
            self.scripts.append(''.join(self._script).strip())
            self._script = None
        if tag == 'noscript':
            self._noscript -= 1

    def handle_data(self, data):
        if self._script is not None:
            self._script.append(data)


class MonitorARTests(unittest.TestCase):
    def test_isasi_august_and_derived_series(self):
        d=json.loads(Path('data/indicadores.json').read_text(encoding='utf-8'))
        i=d['MG'].index('Ago-26'); j=d['CROSS_MES'].index('Ago-26')
        self.assertEqual(d['GESTION']['Isasi']['aprob'][i],42)
        self.assertEqual(d['GESTION']['Isasi']['desaprob'][i],48)
        self.assertEqual(d['GESTION']['Isasi']['ns'][i],10)
        self.assertEqual(d['CROSS']['gestAprob']['data'][j],42)
        self.assertEqual(d['CROSS']['gestDesaprob']['data'][j],48)
        self.assertEqual(sum(d['GESTION']['Isasi'][k][i] for k in ('aprob','desaprob','ns')),100)

    def test_no_inverted_isasi_narrative(self):
        for path in ('index.html',):
            text=Path(path).read_text(encoding='utf-8')
            self.assertNotIn('(45→48)',text)
            self.assertNotIn('sentidos opuestos</strong> dentro de la misma consultora',text)
            self.assertIn('42% aprueba, 48% desaprueba y 10% no sabe',text)

    def test_old_page_redirects_to_index(self):
        page = PageMarkup('monitor_ar.html')
        self.assertEqual(page.scripts, ["location.replace('./'+location.search+location.hash);"])
        self.assertEqual([a for tag, a, _ in page.elements if tag == 'script'], [{}])

    def test_old_page_noscript_fallback(self):
        page = PageMarkup('monitor_ar.html')
        refreshes = [(a.get('content'), inside) for tag, a, inside in page.elements
                     if tag == 'meta' and (a.get('http-equiv') or '').lower() == 'refresh']
        self.assertEqual(refreshes, [('0; url=./', True)])
        self.assertEqual([a.get('href') for tag, a, _ in page.elements if tag == 'a'], ['./'])

    def test_old_page_is_only_a_redirect(self):
        text = Path('monitor_ar.html').read_text(encoding='utf-8')
        page = PageMarkup('monitor_ar.html')
        allowed = {'html', 'head', 'meta', 'title', 'link', 'script', 'noscript', 'body', 'p', 'a'}
        self.assertFalse(set(tag for tag, _, _ in page.elements) - allowed)
        self.assertFalse(any(key.startswith('on') or key in {'id', 'class', 'data-tab', 'style'}
                             for _, attrs, _ in page.elements for key in attrs))
        self.assertEqual([a for tag, a, _ in page.elements if tag == 'link'],
                         [{'rel': 'canonical', 'href': './'}])
        self.assertNotIn('OCT 2026', text)

    def test_legacy_tabs_exist_in_index(self):
        page = PageMarkup('index.html')
        for tab in ('indicadores', 'imagen', 'sl', 'agenda', 'semaforo', 'gap', 'voto'):
            with self.subTest(tab=tab):
                buttons = [a for tag, a, _ in page.elements
                           if tag == 'button' and a.get('data-tab') == tab
                           and 'tab-btn' in a.get('class', '').split()]
                panels = [(tag, a) for tag, a, _ in page.elements if a.get('id') == 'tab-' + tab]
                self.assertEqual(len(buttons), 1)
                self.assertEqual(len(panels), 1)
                tag, attrs = panels[0]
                self.assertEqual(tag, 'section')
                self.assertIn('panel', attrs.get('class', '').split())

if __name__ == '__main__':unittest.main()

