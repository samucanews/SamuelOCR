"""Gabaritos fictícios de listas de uma única região de foto."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import inteligente
import review
import somatorios as sums


class Totals(unittest.TestCase):
    def test_exact_decimal(self):
        table = sums.render('Lia : 1.010,10\nJosé 0,20\nTotal geral 1.010,30')
        self.assertIn('Soma compatível — 2 parcelas somam 1.010,30.', table)
        self.assertIn('| 2 | José | 0,20 |', table)
        self.assertNotIn('R$', table)

    def test_same_amount_and_name_twice(self):
        table = sums.render('Luiza 0030\nLuiza 0030\nLeo 10\n70')
        self.assertEqual(table.count('| Luiza | 0030 |'), 2)
        self.assertIn('3 parcelas somam 70', table)
        self.assertIn('Possível total sem rótulo', table)

    def test_amount_first(self):
        table = sums.render('2,30 Ana\n4,20 João\nSoma 8,00')
        self.assertIn('Soma divergente', table)
        self.assertIn('6,50', table)
        self.assertIn('8,00', table)

    def test_uncertain_label(self):
        table = sums.render('Nina 100\nLia 200\n125  300\nBia 400\n1.000')
        self.assertIn('identificação incerta | 300', table)
        self.assertIn('4 parcelas somam 1.000', table)
        self.assertNotIn('125', table)

    def test_no_guess(self):
        for text in ('Ana 10\nJoão ???\nIvo 3\nTotal 13',
                     'Ana 10\n4 João\nIvo 3\nTotal 17',
                     'Ana 10\nIvo 3\nTotal 13\nTotal 13',
                     'Ana 10\nLia 12\nIvo 3\n26',
                     'Ana 10\nLia 12\nIvo 3\nBia 2',
                     '2.200-\n1.2000 Ana\n1.000 João\n3.000 Bia\n5,200.',
                     'Ana 10\nRui 3\nTotal ilegível'):
            with self.subTest(case=text):
                table = sums.render(text)
                self.assertIn('Soma inconclusiva', table)
                self.assertNotIn('parcelas somam', table)

    def test_non_lists(self):
        for text in ('', '01/03/2022 Ana\n01/03/2022 Bia\n01/03/2022 Ivo',
                     '3.050\n4.000\n7.050', 'Carro 2018\nAno 2020\nCidade',
                     'CPF 00011122233\nAna 10\nBia 20\nTotal 30',
                     'R$ 90,00\nR$ 100,00\nTotal 190,00'):
            self.assertEqual(sums.render(text), '')

    def test_damaged_first_entry(self):
        text = 'Ana [rasurado]\nBia 12\nLeo 8\nTotal 20'
        self.assertIn('Soma inconclusiva', sums.render(text))

    def test_no_link_across_pages(self):
        blocks = ['Ana 10\nBia 20\nLia 30\nCaio 40', 'Ivo 20\nLina 30\nTotal 150']
        body = '\n'.join(f'## Página {i}\n{b}' for i,b in enumerate(blocks,1))
        summary = '\n'.join(f'### Página {i}\n{sums.render(b)}' for i,b in enumerate(blocks,1))
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)/'duas.md'
            p.write_text(review.render(p, body, [], summary))
            report, failed = inteligente.run([p])
            text = report.read_text()
            self.assertFalse(failed)
            self.assertIn('página 1 · Soma inconclusiva',text)
            self.assertIn('página 2 · Soma divergente',text)
            self.assertNotIn('Soma compatível',text)

    def test_preserve_numbers(self):
        for token in ('1,300', '1.2233', '2.00', '-50', '1.2.3', '1,2', '4O'):
            self.assertIsNone(sums.units(token))
        self.assertEqual(sums.units('000,01'), 1)

    def test_consolidated(self):
        with tempfile.TemporaryDirectory() as root:
            paths = []
            for i, block in enumerate(('Ana 5\nLia 4\nTotal 9', 'Ivo 5\nRui 5\nTotal 9')):
                p = Path(root)/f'lista{i}.md'
                md = review.render(p,'## Página 1\n\n'+block,[],
                                   '### Página 1\n\n'+sums.render(block))
                self.assertIn(block, md)
                p.write_text(md)
                paths.append(p)
            report, failed = inteligente.run(paths)
            self.assertFalse(failed)
            text = report.read_text()
            self.assertIn('Arquivo 01, página 1 · Soma compatível', text)
            self.assertIn('Arquivo 02, página 1 · Soma divergente', text)
            self.assertIn('Outras pendências — 1', text)
            self.assertIn('| 1 | Ivo | 5 |', text)
            self.assertNotIn('4 parcelas', text)
