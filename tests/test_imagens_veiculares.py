"""Casos sintéticos de fotografias parciais e releituras veiculares."""
import sys
import unittest
from pathlib import Path
from PIL import Image,ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import evidencia_veicular as ev
import forms
import identificadores_veiculares as aux
import placas
import quality
import review
import veiculos

FRAGMENT = 'PLACA\nXYZ0123\nPLACA ANT/UF CHASSI\n0AB12345ZMA000123\nANO FAB. ANO MOD.\n2020 2021'
DOC = 'CRV\nRENAVAM\n'+FRAGMENT


class DifficultImages(unittest.TestCase):
    def test_partial(self):
        page = review.render('teste','## Página 3\n'+FRAGMENT,[])
        self.assertIn(veiculos.PARTIAL,page)
        self.assertIn('Rótulos ausentes — RENAVAM',page)
        self.assertNotIn('Modelo provável',page)
        self.assertIn('Página 3 · Placa atual `XYZ-0123`',page)
        self.assertIn('ano-modelo 2021 compatível',page)
        self.assertNotIn('Número do CRV',page)

    def test_no_inference(self):
        for raw in ('PLACA XYZ0123','MULTA\n'+FRAGMENT,'Contrato de compra\n'+FRAGMENT,
                    'CHASSI\n'+forms.fold(FRAGMENT,'Outra'),
                    'PLACA\nXYZ0123\nCHASSI\nRENAVAM'):
            self.assertIsNone(veiculos.classify(raw))
        separate = '## Página 1\nPLACA XYZ0123\n## Página 2\nCHASSI\nANO FAB.'
        self.assertFalse(veiculos.report(separate))

    def test_votes(self):
        evidence = ev.Evidence()
        evidence.add('a','Apple Vision 6% / Apple Vision 6%')
        self.assertEqual(evidence.choose(['a']),(None,''))
        evidence.add('a','Apple Vision 8% / Apple Vision tinta')
        evidence.add('b','Tesseract cinza / Apple Vision cinza')
        self.assertEqual(evidence.choose(['a','b'])[0],'b')
        evidence.add('c','RapidOCR contraste / Tesseract contraste')
        self.assertIsNone(evidence.choose(['a','b','c'])[0])
        evidence.add('d','imagem fraca · Apple Vision cinza / Tesseract cinza')
        self.assertIsNone(evidence.choose(['d'])[0])

    def test_stamp_and_overlap(self):
        pic = Image.new('RGB',(320,65),'white')
        self.assertIn('fraca',ev.quality(pic))
        draw = ImageDraw.Draw(pic)
        for x in range(10,310,16):
            draw.rectangle((x,15,x+5,48),fill='black')
        draw.line((0,6,319,57),fill='blue',width=5)
        before = pic.tobytes()
        self.assertFalse(ev.quality(pic))
        variants = dict(aux.treatments(aux.MOTOR,pic,36,True))
        self.assertIn('faixa central',variants)
        self.assertGreater(variants['tinta'].getpixel((2,6)),200)
        self.assertEqual(pic.tobytes(),before)
        parts = dict(aux.treatments(aux.SEC+'CRV',pic,36,'sobreposto'))
        self.assertLess(parts['linha inferior cinza'].height,parts['cinza'].height)

    def test_short_summary_full_audit(self):
        raw = DOC+'\nMotor: XXX123456'
        raw += forms.fold('Motor: YYY123456',aux._CROP+'Motor · Apple Vision 6% / Apple Vision 8%')
        raw += forms.fold('Motor: ZZZ123456',aux._CROP+'Motor · Tesseract 8%')
        md = review.render('teste',raw,[])
        head,body = md.split('## Transcrição bruta')
        self.assertIn('YYY123456',head)
        self.assertIn('XXX123456',head)
        self.assertNotIn('ZZZ123456',head)
        self.assertIn('ZZZ123456',body)
        self.assertIn('mesmo OCR',head)
        self.assertIn('leituras divergentes',head)

    def test_dpvat(self):
        raw = DOC+'\nSEGURO DPVAT\nPLACA\nXYZ-0123\nCAP/POT/CIL\n05L/120CV/1600'
        raw += forms.fold('05L/170CV/1600','Outra')
        self.assertIn('120 CV na leitura principal e 170 CV',aux.report(raw))
        self.assertEqual(placas.report(raw).count('Placa atual'),1)

    def test_perspective(self):
        pic = Image.new('RGB',(800,600),'white')
        tilted = [[(.1,.07),(.92,.1),(.89,.95),(.05,.85)]]
        self.assertNotEqual(quality.rectify(pic,tilted).size,pic.size)
        self.assertIs(quality.rectify(pic,[]),pic)
