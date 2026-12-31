"""Campos sintéticos. Nenhuma amostra de cliente integra os testes."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import campos_veiculares as cv
import inteligente
import ocr_reading
import review
import veiculos

TITLE='CERTIFICADO DE REGISTRO DE VEÍCULO'
EMPTY=TITLE+'\nVIA CÓD. RENAVAM\nilegível\nCPF/CNPJ\n???\nPLACA\nCHASSI'
BAD=EMPTY.replace('???','123.456.789-08')
GOOD=EMPTY.replace('???','123.456.789-09').replace('ilegível','01234567897')


def layout():
    return ocr_reading.from_regions('Teste',[
        dict(text=text,x=x,y=y,h=.04) for text,x,y in [
            ('CÓD. RENAVAM',.32,.10),('???',.28,.17),
            ('CPF/CNPJ',.38,.45),('123.456.789-08',.15,.52)]],(1200,1000))


class FieldTests(unittest.TestCase):
    def test_agency(self):
        for agency in ('DETRAN-MG','DETRAN / RJ','DENATRAN','SENATRAN'):
            self.assertEqual(veiculos.classify(agency+' '+EMPTY)[0],veiculos.CRV)
        for text in ('Apresentar ao DETRAN '+EMPTY,'DENATRAN '+TITLE,'CPF: 123.456.789-08'):
            self.assertIsNone(veiculos.classify(text))
            self.assertFalse(cv.targets(text))

    def test_missing(self):
        self.assertEqual(cv.targets(EMPTY),{'CPF','RENAVAM'})
        self.assertEqual(cv.targets(GOOD),set())
        self.assertEqual(cv.targets(GOOD.replace('123.456.789-09','11.222.333/0001-81')),set())
        md=review.render('doc','## Página 4\n'+EMPTY,[])
        self.assertIn('Página 4 · RENAVAM identificado sem leitura',md)
        self.assertIn('Página 4 · CPF sem número completo',md)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'doc.md'
            p.write_text(md,encoding='utf8')
            warnings=inteligente.analyze([(3,p)])[3]
            self.assertEqual(len(warnings),3)
            self.assertEqual(sum('Chassi sem leitura' in w for w in warnings),1)
            self.assertTrue(all('Arquivo 03, página 4' in w for w in warnings))

    def test_regions(self):
        reading=layout()
        for field,x,y in [('RENAVAM',340,170),('CPF',183,520)]:
            a,b,c,d=cv.region(reading,field)
            self.assertTrue(0<=a<x<c<=1200 and 0<=b<y<d<=1000)
        blank=ocr_reading.from_regions('Teste',[],(1200,1000))
        self.assertIsNone(cv.region(blank,'CPF'))
        two=ocr_reading.from_regions('Teste',[dict(text='CPF',x=.5,y=y,h=.03)
                                              for y in (.1,.6)],(1200,1000))
        self.assertIsNone(cv.region(two,'CPF'))

    def test_only_when_needed(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(cv,'read_crop') as reader:
            samples=[(layout(),Image.new('L',(1200,1000),255))]
            self.assertEqual(cv.recover(GOOD,samples,tmp,None),'')
            reader.assert_not_called()
            reader.return_value=[]
            self.assertEqual(cv.recover(BAD,samples,tmp,None),'')
            self.assertEqual(reader.call_count,4)
            self.assertTrue(list(cv.missing(BAD,'Página 1')))

    def test_preserve_main(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(cv,'read_crop') as reader:
            samples=[(layout(),Image.new('L',(1200,1000),255))]
            reader.side_effect=[[('Tesseract',value)] for value in (
                '12345678909','12345678909','01234567897','01234567897')]
            raw=BAD+cv.recover(BAD,samples,tmp,None)
            md=review.render('teste',raw,[])
            self.assertIn(BAD,md)
            self.assertIn('Diferença no 11º',md)
            self.assertIn('RENAVAM somente em leitura alternativa',md)
            self.assertIn('Dígitos verificadores inválidos',md)
            p=Path(tmp)/'teste.md'
            p.write_text(md,encoding='utf8')
            result=inteligente.analyze([(1,p)])
            self.assertEqual(len(result[3]),3)
            self.assertEqual(sum('Chassi sem leitura' in w for w in result[3]),1)
            self.assertNotIn('123.456.789-09',str(result[0]))
            self.assertIn('CPF no recorte',str(result[5]))
