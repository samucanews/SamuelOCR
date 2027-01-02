"""Gabaritos fictícios para seleção de anotações numéricas em fotos."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import leitura


NOISE = ('za tu ri si e ak bu ro ix po xi me\n'
         'zaba ze u pi xa po ri fi vi ra zati\n'
         'ibis oxo ti te nu ve tito za se fa')
NOTE = '?\n3.420-\n920,00 Lia\n1.500 Rui\n1.000.\n1,2000'


def preferred(*items):
    return leitura.numeric_note(items, leitura.selection_scores(items))


class NumericNoteTests(unittest.TestCase):
    def test_selection_independent_of_order(self):
        noise, note = (NOISE, 40), (NOTE, 30)
        self.assertGreater(leitura.score(*noise), leitura.score(*note))
        self.assertEqual(preferred(noise, note), 1)
        self.assertEqual(preferred(note, ('', 0), noise), 0)
        self.assertEqual(preferred(noise, note, (NOTE + '\n12,50', 15)), 2)

    def test_single_or_empty(self):
        for text in (NOISE, NOTE, ''):
            self.assertIsNone(preferred((text, 20)))
            self.assertIsNone(preferred(('', 0), (text, 20)))

    def test_protect_readable_text(self):
        for text, confidence in ((NOISE, 50), ('Pagamento recebido conforme combinado', 21),
                                 (NOISE + ' 12345', 25), (NOISE + ' 12,00', 30)):
            with self.subTest(text=text):
                self.assertIsNone(preferred((text, confidence), (NOTE, 15)))

    def test_protect_other_formats(self):
        for extra in ('CPF', '10/02/2020', '08:20:32', 'exemplo.test'):
            with self.subTest(extra=extra):
                self.assertIsNone(preferred((NOISE, 23), (NOTE + '\n' + extra, 10)))

    def test_insufficient_structure(self):
        for text in ('12,00\n15,00\n18,00\n20,00', '12,00 Lia\n13,00 Rui\n14,00',
                     '12,00 Lia\n' * 5, NOTE + '\n?\n?\n?', '12,0000 Lia\n' + '1,00 Rui\n' * 4):
            with self.subTest(text=text):
                self.assertIsNone(preferred((NOISE, 30), (text, 20)))
