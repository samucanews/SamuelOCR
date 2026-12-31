"""Formulários sintéticos e recortes simulados."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import cnpjcheck
import cpfcheck
import forms
import identificadores_veiculares as aux
import inteligente
import ocr_reading
import review

DOC = 'CRLV-e\nCÓDIGO RENAVAM\nPLACA EXERCÍCIO\n'
PAPER = 'CRV\nRENAVAM\nPLACA\nCHASSI\n'
CODE = '00123456789'
SERIAL = '009876543210'


class Identifiers(unittest.TestCase):
    def test_columns(self):
        text = DOC+'PLACA EXERCÍCIO MOTOR CMT EIXOS\nABC1234 2026 XXA*0123456* 1.3 2\nNÚMERO DO CRV NOME\n*** EXEMPLO'
        report = aux.report(text)
        self.assertIn('mascarado',report)
        self.assertIn('`XXA*0123456*`',report)
        self.assertNotIn('ABC1234',report)
        self.assertIn(SERIAL,aux.report(DOC+'Nº DO CRV: '+SERIAL))

    def test_scope(self):
        self.assertFalse(aux.report('Motor: XYZ123456\nNúmero do CRV '+SERIAL))
        self.assertFalse(aux.report('DETRAN - SP Nº '+SERIAL+'\n'+DOC))
        self.assertIn(SERIAL,aux.report('DETRAN - RJ Nº '+SERIAL+'\n'+PAPER))
        for field in ('CPF','RENAVAM','CHASSI','PLACA'):
            self.assertNotIn(SERIAL,aux.report(DOC+'MOTOR\n'+field+' '+SERIAL))
        self.assertNotIn(SERIAL,aux.report(DOC+'Número do CRV\n## Página 2\n'+SERIAL))

    def test_security(self):
        for kind in ('CLA','CRV','CRLV-e'):
            text = DOC+'CÓDIGO DE SEGURANÇA DO '+kind+' CAT LOCAL DATA\n'+CODE
            md = review.render('teste',text,[])
            self.assertNotIn(CODE,md.split('## Transcrição bruta')[0])
            self.assertIn(text,md)
            self.assertIn('Código de segurança do '+kind,md)
            self.assertNotIn(CODE,cpfcheck.scan(text))
        self.assertIn('sem leitura segura',aux.report(DOC+'Cod. Seg.CRLVe:???'))

    def test_motors(self):
        for value,checker,label in ((CODE,cpfcheck,'CPF'),('00123456789012',cnpjcheck,'CNPJ')):
            raw = DOC+'MOTOR CMT\n'+value+' 1.7'
            self.assertIn(value,aux.report(raw))
            self.assertNotIn(value,checker.scan(raw))
            self.assertIn(value,checker.scan(raw+'\n'+label+': '+value))
        self.assertIn('parcial',aux.report(PAPER+'Motor: AB1234'))
        self.assertIn('divergentes',aux.report(PAPER+'Motor: ABC012345'+forms.fold('Motor: ABC012346','Outra')))

    def test_overlapping_header(self):
        size=(1000,1200)
        reading=ocr_reading.from_regions('Teste',[
            dict(text='Nºo1234567890',x=.57,y=.15,h=.04),
            dict(text='123456',x=.65,y=.156,h=.02)],size)
        samples=[(reading,Image.new('L',size,255))]
        with tempfile.TemporaryDirectory() as tmp,patch('campos_veiculares.read_crop') as reader:
            reader.side_effect=[[('Teste',n)] for n in (SERIAL,SERIAL,CODE,'00123456788',CODE,CODE)]
            self.assertFalse(aux.recover(DOC,samples,tmp,None))
            extra=aux.recover(PAPER,samples,tmp,None)
            self.assertIn(SERIAL,extra)
            self.assertIn(CODE,extra)
            md=review.render('teste','## Página 3\n'+PAPER+extra,[])
            p=Path(tmp)/'doc.md'
            p.write_text(md,encoding='utf8')
            result=inteligente.analyze([(4,p)])
            self.assertIn('Arquivo 04, página 3 · Número do CRV',str(result[5]))
            self.assertNotIn(CODE,str(result[5]))
            self.assertIn('Código de segurança do CRV — leituras divergentes',str(result[3]))
