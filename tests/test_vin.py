"""Casos de conferência de VIN com formulários fictícios."""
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
import review
import veiculos
import vin

TITLE = 'CERTIFICADO DE REGISTRO E LICENCIAMENTO DE VEÍCULO'
DOC = TITLE+' DETRAN - RJ\nEXERCÍCIO 2025\nRENAVAM\nPLACA\nANO FAB. ANO MOD.\n2020 2021\nCHASSI\n'
CODE = '0AB12345ZMA000123'


class VinTests(unittest.TestCase):
    def test_title(self):
        self.assertEqual(veiculos.classify(DOC)[0],veiculos.CRLV)
        for raw in (TITLE+' DETRAN - RJ','Anexar '+DOC,DOC.replace('DETRAN','OUTRO')):
            self.assertFalse(vin.report(raw+CODE))
            self.assertIsNone(veiculos.classify(raw))

    def test_year(self):
        self.assertEqual(vin.model_year(DOC),2021)
        self.assertEqual(vin.model_year('ANO MODELO ANO FABRICAÇÃO\n2021 2020'),2021)
        self.assertEqual(vin.model_year('ANO MODELO: 2018'),2018)
        for text in ('ANO FAB. 2020','EXERCÍCIO 2018',DOC+'ANO MODELO 2019','ANO FAB. ANO MOD.\n2022'):
            self.assertIsNone(vin.model_year(text))
        self.assertFalse(vin.assess(CODE,2020,False)[0])
        self.assertIn('não conferido',vin.assess(CODE,1991,False)[1])

    def test_digit(self):
        self.assertEqual(vin.us_digit('1M8GDM9AXKP042788'),'X')
        self.assertEqual(vin.us_digit('1HGCM82633A004352'),'3')
        self.assertTrue(vin.assess(CODE,2021,False)[0])
        self.assertIn('DV da posição 9 divergente',vin.report(DOC+CODE+'\n49 CFR Part 565'))

    def test_structure(self):
        self.assertEqual(list(vin.candidates('VIN '+CODE+'//1')), [CODE])
        self.assertEqual(list(vin.candidates('CHASS\nMOTOR '+CODE)),[])
        for bad in (CODE+'1',CODE[:-1],CODE[:-1]+'B',CODE.replace('M','0'),
                    *(CODE.replace('A',c) for c in 'IOQА')):
            self.assertFalse(vin.assess(bad,2021,False)[0],bad)

    def test_conflict(self):
        raw = DOC+CODE+forms.fold('VIN '+CODE[:-1]+'4','Leitura alternativa')
        rows,notice = vin.check(raw,'p')
        self.assertIn('distintas',notice)
        self.assertEqual(sum('estrutura compatível' in row for row in rows),2)

    def test_crop(self):
        size = (1000,800)
        reading = ocr_reading.from_regions('Teste',[
            dict(text='CHASSI',x=.45,y=.3,h=.04),
            dict(text='A'*17,x=.22,y=.37,h=.04)],size)
        samples = [(reading,Image.new('L',size,255))]
        with tempfile.TemporaryDirectory() as tmp,patch.object(vin.campos_veiculares,'read_crop') as read:
            self.assertFalse(vin.recover(DOC+CODE,samples,tmp,None))
            read.assert_not_called()
            read.return_value = [('Teste',CODE+'///')]
            raw = DOC+CODE.replace('M','0')
            extra = vin.recover(raw,samples,tmp,None)
            self.assertEqual(extra.count(CODE),1)
            self.assertEqual(read.call_count,3)
            md = review.render('teste','## Página 3\n'+raw+extra,[])
            self.assertIn(raw,md)
            self.assertIn('Página 3 · Chassi (recorte)',md)
            path = Path(tmp)/'doc.md'
            path.write_text(md,encoding='utf8')
            result = inteligente.analyze([(7,path)])
            self.assertIn('Arquivo 07, página 3 · Chassi (recorte)',str(result[5]))
            self.assertIn('Chassi somente em leitura alternativa',str(result[3]))
