"""Fotos fictícias. Conferir a atribuição e a preservação dos trechos."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import forms
import inteligente
import ocr_reading
import quality
import regioes_ocr as regions
import review


def box(text, x, y, w=.20, h=.03):
    return dict(text=text, x=x, y=y, w=w, h=h, confidence=.8)


def read(rows):
    return ocr_reading.from_regions('RapidOCR', rows, (1000, 800))


def protocol(x, number, time, amount):
    return [box('Protocolo de depósito', x, .1, .33),
            box('CTR '+number, x, .2), box(time, x+.22, .2, .1),
            box('R$ '+amount, x, .3), box('Texto comum', x, .4)]


class Regions(unittest.TestCase):
    def setUp(self):
        self.left = protocol(.07, '000081', '15:40:02', '321,10')
        self.right = protocol(.55, '000082', '15.41.03', '201,08')

    def test_protocols(self):
        rows = self.left + self.right + [box('Borda', .42, .6)]
        blocks, cut = regions.separate(read(rows))
        self.assertTrue(.40 < cut < .55)
        self.assertEqual(blocks[regions.UNKNOWN], 'Borda')
        for key, side in ((regions.LEFT, self.left), (regions.RIGHT, self.right)):
            self.assertEqual(blocks[key].split(), read(side).text.split())
        self.assertEqual(regions.render(blocks).count('Texto comum'), 2)

    def test_incomplete_or_stacked(self):
        for rows in (self.left, self.left+self.right[:-2], self.left+self.left,
                     self.left+[dict(r, y=r['y']+.3) for r in self.right],
                     [dict(r, w=None) for r in self.left+self.right]):
            self.assertIsNone(regions.separate(read(rows)))

    def test_dates_and_deadlines(self):
        a = '02/04/2021 30 dias'
        b = '2/4/2021 35 dias'
        alerts = quality.differences(regions.comparison_text(a), regions.comparison_text(b))
        self.assertTrue(any('Prazo divergente' in line for line in alerts))
        self.assertFalse(any('Data divergente' in line for line in alerts))
        self.assertEqual(regions.comparison_text('31/2/2021'), '31/2/2021')
        self.assertTrue(quality.differences(a, regions.comparison_text('3/4/2021 30 dias')))

    def test_vision_and_consolidation(self):
        rows = self.left + self.right
        for r in rows:
            r['span'] = r.pop('w')
        original = read(rows)
        blocks, _ = regions.separate(original, rows)
        body = regions.render(blocks) + forms.fold(original.text, 'Leitura alternativa (original de Vision)')
        md = review.render(Path('teste.png'), '## Página 1\n\n'+body, [])
        compact = inteligente.compact_source(md)
        self.assertIn(original.text, md)
        self.assertIn(regions.render(blocks), compact)
        self.assertNotIn('<details>', compact)
        self.assertEqual(compact.count('000081'), 1)

    def test_list_with_printed_background(self):
        lines = [box('Item '+str(4100+i), .1, .1*i) for i in range(1, 6)]
        background = [box(s, .8, .2*i, .02, .13)
                      for i,s in enumerate(('Página', 'Assinatura', 'Log'), 1)]
        self.assertIsNone(regions.separate(read(lines)))
        self.assertIsNone(regions.separate(read(lines[:2]+background)))
        blocks, _ = regions.separate(read(lines+background+[box('Risco', .5, .7)]))
        self.assertEqual(blocks[regions.MAIN], read(lines).text)
        self.assertEqual(blocks[regions.SIDE], read(background).text)
        self.assertEqual(blocks[regions.UNKNOWN], 'Risco')

    def test_receipt_with_margins(self):
        receipt = [box('Emolumentos', .45, .2), box('Subtotal', .4, .3),
                   box('Total de emolumentos', .35, .4, .35),
                   box('Obs.', .30, .5), box('Pedir recibo', .25, .6)]
        margin = [box('Fundo '+str(i), .01, .1*i, .12) for i in range(1, 5)]
        self.assertIsNone(regions.separate(read(receipt)))
        blocks, _ = regions.separate(read(receipt+margin))
        self.assertEqual(blocks[regions.MAIN], read(receipt).text)
        self.assertEqual(regions.render(blocks).count('Fundo'), 4)
