"""TA-006 — gabaritos fictícios de recortes e margens."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import campos_veiculares
import forms
import inteligente
import ocr_reading
import placas
import review
import veiculos
import vinculos_veiculares as links

DOC = 'CRV\nCÓDIGO RENAVAM\nCHASSI\nPLACA\nABC-0012'
TITLE = 'AUTORIZAÇÃO PARA TRANSFERÊNCIA DE PROPRIEDADE DE VEÍCULO ATPV'
BODY = '\nVALOR R$\nCOMPRADOR\nVENDEDOR'
SALE = TITLE + '\nAUTORIZO O DEPARTAMENTO ESTADUAL DE TRÂNSITO' + BODY
SHORT = SALE[10:].replace('AUTORIZO O ', 'O ')


def field(confidence, extra=()):
    im = Image.new('RGB', (1200, 800), 'white')
    rows = [dict(text='PLACA', x=.5, y=.30, h=.04),
            dict(text='ABC-0012', x=.44, y=.37, h=.06, confidence=confidence), *extra]
    return ocr_reading.from_regions('Teste', rows, im.size), im


class PlateRecovery(unittest.TestCase):
    def recover(self, raw, images, results, helper=None):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                campos_veiculares, 'read_crop', side_effect=results) as reader:
            extra = placas.recover(raw, images, tmp, helper)
            self.assertTrue(all(call.kwargs['single'] for call in reader.call_args_list))
            return extra, reader.call_count

    def test_skip_controls(self):
        for raw, confidence in ((DOC,.97), (SALE,.2), ('Oficina\nPLACA ABC0012',.2),
                                (DOC+forms.fold('PLACA ABC0012','Outra'),.93)):
            self.assertEqual(self.recover(raw,[field(confidence)],[]), ('',0))

    def test_stop_after_confirmation(self):
        extra, calls = self.recover(DOC, [field(.42)], [[('Tesseract','ABC0012')]])
        self.assertEqual(calls, 1)
        self.assertIn('Tesseract original', extra)
        self.assertFalse(placas.check(DOC+extra,'p')[1])

    def test_valid_format_wrong_character(self):
        extra, calls = self.recover(DOC, [field(.5),field(.4)],
            [[('Apple Vision','ABF-0012')],[('Apple Vision','ABF-0012')]], 'vision')
        self.assertEqual(calls, 2)
        self.assertNotIn('Placa', links.vehicle(DOC+extra)[0])
        md = review.render('teste', '## Página 1\n'+DOC+extra, [])
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'teste.md'
            p.write_text(md)
            batch = str(inteligente.analyze([(1,p)]))
        for text in (md,batch):
            self.assertIn('ABC-0012',text)
            self.assertIn('ABF-0012',text)
            self.assertIn('posições 3',text)

    def test_failed_crop(self):
        extra, calls = self.recover(DOC, [field(.4)], [[],[('Tesseract','???')]])
        self.assertEqual(calls, 2)
        self.assertIn('releitura inconclusiva', placas.report(DOC+extra))
        self.assertNotIn('Placa', links.vehicle(DOC+extra)[0])

    def test_ambiguous_position(self):
        images = [field(.3, [dict(text='ABD-0012',x=.55,y=.37,h=.06)])]
        extra,calls = self.recover(DOC+forms.fold('PLACA ABD0012','Outra'),images,[])
        self.assertEqual(calls,0)
        self.assertIn('inconclusivo',extra)

    def test_one_process_per_attempt(self):
        for helper, result in ((None,'ABC0012'), ('vision',b'[{"text":"ABC-0012"}]')):
            with patch.object(campos_veiculares.subprocess,'check_output',return_value=result) as run:
                self.assertEqual(len(list(campos_veiculares.read_crop('foto',helper,vin=True,single=True))),1)
                run.assert_called_once()


class Margins(unittest.TestCase):
    def test_recover_only_printed_lines(self):
        alt = SALE.replace('COMPRADOR', 'COMPRADOR ANA EXEMPLO')
        result, engine = veiculos.recover_margin(SHORT,[('Teste',alt)])
        self.assertEqual(engine,'Teste')
        self.assertEqual(result,SALE)
        self.assertEqual(veiculos.classify(result)[0],veiculos.RECEIPT)
        self.assertFalse(links.vehicle(result)[0])

    def test_reject_incomplete_or_conflicting(self):
        for main, others in ((SALE,[SALE]),(SHORT,[TITLE]),(SHORT,[SALE,DOC]),
                             (SHORT.replace('VENDEDOR',''),[SALE]),
                             ('Contrato de transferência'+BODY,[SALE])):
            self.assertIsNone(veiculos.recover_margin(main,[('Teste',v) for v in others]))
