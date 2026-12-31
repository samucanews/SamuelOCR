import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'core'))
import build
import inteligente
import review
import versao


class VersionTests(unittest.TestCase):
    def test_delivery_order(self):
        versions = ['4.1.0-alpha.3', '4.1.0-alpha.9999', '4.1.0-beta.1',
                    '4.1.0-rc.1', '4.1.0', '4.1.1-alpha.1']
        self.assertEqual(versao.labels(versions[0]), ('4.1.0 Alpha 3', '4.1.0.38'))
        previous = (4, 1, 0, 37)
        for version in versions:
            current = tuple(map(int, versao.labels(version)[1].split('.')))
            self.assertGreater(current, previous)
            previous = current

    def test_invalid_versions(self):
        for version in ('4.1-alpha.2.6.30', '4.1.0-alpha.03', '4.1.0-rc.0', '4.1.0-beta.10000'):
            with self.assertRaises(ValueError):
                versao.labels(version)

    def test_manifest(self):
        identity = ElementTree.fromstring(build.manifest()).find('{*}Identity')
        self.assertEqual(identity.get('Version'), versao.MSIX_VERSION)
        self.assertEqual(versao.TAG, 'v'+versao.VERSION)

    def test_markdown_compatibility(self):
        text = review.render('teste', 'Exemplo fictício', [])
        self.assertIn('Gerado pelo '+versao.APP_TITLE, text)
        old = text.replace(review.FOOTER, '*Gerado pelo SamuelOCR · versão 4.1-alpha.2.6.30*')
        for source in (text, old):
            compact = inteligente.compact_source(source)
            self.assertIn('Exemplo fictício', compact)
            self.assertNotIn('Gerado pelo', compact)
