"""Dados sintéticos, sem consultas a cadastros."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import cpfcheck
import forms
import inteligente
import renavam as r
import review

A = '01234567897'
B = '01234567891'
OLD = '123456789'
PAYMENT = '80000000001 0 01234567890 2\n3456 7890123 7 65432109876 5'


class Renavam(unittest.TestCase):
    def test_remainders(self):
        for base,digit in [('1234567890','0'),('1234567896','0'),('1234567895','1'),
                           ('12345678','9'),('0123456789','7'),('1000000000','8')]:
            self.assertEqual(r.dv(base),digit)
        self.assertTrue(r.valid(A))
        self.assertFalse(r.valid(B))

    def test_incomplete(self):
        for n in ['','12345678','1234567890','00000000000','0123456789X','000000000000']:
            self.assertFalse(r.valid(n))
        with self.assertRaises(ValueError):
            r.dv('123456789')
        self.assertIn('sem cálculo',r.report('RENAVAM 1234567890'))
        self.assertNotIn('DV compatível',r.report('RENAVAM 00000000000'))

    def test_old(self):
        rows,diff,note,values=r.check('RENAVAM 12.345.678-9\nRENAVAM 00'+OLD,'Página 1')
        self.assertEqual(values,{'00'+OLD})
        self.assertEqual(len(rows),1)
        self.assertIn('12.345.678-9',rows[0])
        self.assertFalse(diff or note)

    def test_columns(self):
        raw = ('CRLV\nVIA CÓD RENAVAM EXERCÍCIO  '+PAYMENT.replace('\n','\n01  '+B+'  2020  ')+
               '\nDPVAT\nRENAVAM  MARCA/MODELO\n2020  '+A+'  EXEMPLO\nCPF: 123.456.789-09')
        md = review.render('teste','## Página 3\n'+raw,[])
        self.assertIn(raw,md)
        self.assertIn('Página 3 · RENAVAM',md)
        self.assertIn('DV incompatível (lido 1, calculado 7)',md)
        self.assertIn('DV compatível (7)',md)
        self.assertIn('na posição 11',md)
        self.assertEqual(cpfcheck.scan(raw),{'12345678909':True})

    def test_alternative(self):
        alt = forms.fold('CÓDIGO RENAVAM\n'+A,'Leitura alternativa (Tesseract)')
        rows,diff,note,values=r.check('RENAVAM '+B+alt,'Página 5')
        self.assertEqual(values,{A})
        self.assertIn('Tesseract',str(rows))
        self.assertTrue(diff)
        self.assertFalse(note)
        self.assertIn('somente em leitura alternativa',r.report(alt))
        self.assertFalse(r.check('RENAVAM '+A+alt,'p')[1])

    def test_ambiguous_columns(self):
        for raw in ['CPF RENAVAM\n'+A+' '+B,'RENAVAM\n'+A+' '+B,'RENAVAM\nCelular '+A]:
            self.assertFalse(r.report(raw))
        self.assertIn('DV compatível',r.report('Renavam 012.345.678.9-7'))

    def test_other_fields(self):
        for raw in ['CPF: '+A,'PLACA\n'+A,'DPVAT\n'+PAYMENT,'RENAVAM\nCPF: '+A,
                    'RENAVAM\nPROTOCOLO '+A,'RENAVAM 123456789012','RENAVAM\n## Página 2\n'+A]:
            self.assertFalse(r.report(raw),raw)
        self.assertEqual(cpfcheck.scan('RENAVAM '+A+'\nCPF: '+A),{A:True})

    def test_no_link_by_similarity(self):
        with tempfile.TemporaryDirectory() as tmp:
            files=[]
            for i,number in enumerate([A,B,'00'+OLD,OLD],1):
                p=Path(tmp)/f'{i}.md'
                p.write_text('## Página 2\nRENAVAM '+number,encoding='utf8')
                files.append((i,p))
            for batch in (files,files[::-1]):
                result=inteligente.analyze(batch)
                self.assertFalse(result[2])
                self.assertEqual(len(result[3]),1)
                rows=result[5][r.SECTION]
                matches=[l for l in rows if '[COINCIDENTE]' in l]
                self.assertEqual(len(matches),1)
                self.assertIn('Arquivo 03, página 2, Arquivo 04, página 2',matches[0])
