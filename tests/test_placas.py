"""Formulários e placas fictícios, sem arquivos de clientes."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import forms
import inteligente
import ocr_reading
import placas
import review

DOC = 'CRLV-e\nCÓDIGO RENAVAM\nEXERCÍCIO 2025\n'


class Plates(unittest.TestCase):
    def test_formats(self):
        for value in ('abc-0012','ABC0012','ABC 0012'):
            self.assertIn('Placa atual `ABC-0012` · antiga',placas.report(DOC+'PLACA '+value))
        self.assertIn('`XYZ0I09` · Mercosul',placas.report(DOC+'PLACA EXERCÍCIO\nXYZ0I09 2025'))

    def test_previous(self):
        for value in ('ABC0012/MG','ABC-0012 MG','ABC0012MG'):
            rows,alerts = placas.check('PLACA XYZ0I09\nPLACA ANT/UF CHASSI\n'+value,'p')
            self.assertIn('Placa anterior `ABC-0012` · antiga · UF MG',rows[1])
            self.assertNotIn('UF',rows[0])
            self.assertFalse(alerts)
        self.assertIn('UF ZZ',str(placas.check('PLACA ANTERIOR ABC0012/ZZ','p')[1]))

    def test_no_guess(self):
        self.assertFalse(placas.report('Oficina\nPLACA ABC1234'))
        self.assertFalse(placas.report(DOC+'PLACA ANTERIOR / UF CHASSI\n*******/** 0AB12345ZMA000123\nMOTOR ABC1234'))
        for code in ('AB01234','ABC1D0O','ABC-I234'):
            rows,alerts = placas.check('PLACA '+code,'p')
            self.assertFalse(rows)
            self.assertIn('fora do padrão',str(alerts))

    def test_conflicting_readings(self):
        raw = 'PLACA ABC1234\nPLACA ABC1Z34\nPLACA ANTERIOR ABC1234/RJ'
        rows,alerts = placas.check(raw,'p')
        self.assertIn('COINCIDENTE',rows[0])
        self.assertIn('posições 5',alerts[0])
        self.assertEqual(len(alerts),1)
        rows,alerts = placas.check('PLACA ABC1234\nPLACA AB01234','p')
        self.assertEqual(len(rows),1)
        self.assertTrue(alerts)

    def test_corroboration(self):
        raw = DOC+'PLACA ABC1234\nPLACA AB01234'+forms.fold('PLACA ABC-1234','Outra')
        with patch.object(placas,'crops') as crops:
            self.assertFalse(placas.recover(raw,[(None,None)],'.',None))
            crops.assert_not_called()
        self.assertIn('fora do padrão',placas.report(raw))
        self.assertIn('sem leitura confiável',placas.report(DOC+'PLACA\n???'))

    def test_previous_crop(self):
        raw = DOC+'PLACA ABC-0012\nPLACA ANT/UF ABC0112SP'
        raw += forms.fold('PLACA ANTERIOR: ABC0012/SP','Recorte veicular · placa anterior')
        raw += forms.fold('PLACA ANTERIOR: ABD0012/XX','Recorte veicular · placa anterior')
        rows,alerts = placas.check(raw,'p')
        self.assertIn('COINCIDENTE',rows[0])
        self.assertNotIn('ABD',str(rows))
        self.assertIn('Placa anterior',alerts[0])
        self.assertIn('UF SP',str(rows))

    def test_crop_and_reports(self):
        size = (1200,800)
        reading = ocr_reading.from_regions('Teste',[
            dict(text='PLACA',x=.5,y=.30,h=.04),
            dict(text='ABC-0012',x=.44,y=.37,h=.06)],size)
        images = [(reading,Image.new('L',size,255))]
        raw = DOC+'PLACA\nABC-0012'
        with tempfile.TemporaryDirectory() as tmp,patch.object(placas.campos_veiculares,'read_crop') as read:
            self.assertFalse(placas.recover(raw,images,tmp,None))
            read.assert_not_called()
            read.return_value = [('Teste','ABD-0012')]
            raw += forms.fold('PLACA ABE0012','Outra leitura')
            extra = placas.recover(raw,images,tmp,None)
            self.assertEqual(extra.count('ABD-0012'),1)
            md = review.render('teste','## Página 3\n'+raw+extra,[])
            self.assertIn(raw,md)
            self.assertIn('Página 3 · Placa atual `ABD-0012` · antiga · recorte',md)
            p = Path(tmp)/'doc.md'
            p.write_text(md,encoding='utf8')
            result = inteligente.analyze([(5,p)])
            self.assertIn('Arquivo 05, página 3 · Placa atual',str(result[5]))
            self.assertIn('posições 3',str(result[3]))
