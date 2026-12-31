"""Casos fictícios de colunas adjacentes e números com mais de uma função."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import cpfcheck
import forms
import inteligente
import rede
import review
import veiculos

TITLE = 'CERTIFICADO DE REGISTRO E LICENCIAMENTO DE VEÍCULO - ELETRÔNICO'
FIELDS = '\nCÓDIGO RENAVAM\n01234567897\nPLACA EXERCÍCIO\nMARCA / MODELO\nCHASSI'
CODE = '00123456789'
SHORT = 'Cód. Seg.CRLVe:'+CODE
LONG = 'CÓDIGO DE SEGURANÇA DO CLA CAT LOCAL DATA\n'+CODE+' *** CIDADE'
ALT = forms.fold('01234567897','Leitura alternativa (Tesseract)')


class VehicleContext(unittest.TestCase):
    def test_columns(self):
        for tail in (' CATEGORIA',' | POTÊNCIA/CILINDRADA PESO BRUTO TOTAL',' CAPACIDADE',
                     '\nPLACA\nEXERCÍCIO'):
            self.assertEqual(veiculos.classify(TITLE+tail+FIELDS)[0],veiculos.DIGITAL)
        for raw in (TITLE+' CATEGORIA',TITLE+' ANEXO DO CONTRATO'+FIELDS,
                    TITLE+' CATEGORIA\nCRV'+FIELDS):
            self.assertIsNone(veiculos.classify(raw))

    def test_ocr_repetition(self):
        self.assertFalse(cpfcheck.scan(FIELDS+ALT))
        self.assertFalse(cpfcheck.scan(ALT+'\n'+FIELDS))
        self.assertIn('01234567898',cpfcheck.scan(FIELDS+ALT.replace('897','898')))
        self.assertIn('01234567897',cpfcheck.scan(FIELDS+'\n## Página 2\n'+ALT))
        self.assertIn(ALT.strip(),review.render('teste',TITLE+FIELDS+ALT,[]))

    def test_explicit_cpf(self):
        for label in ('CPF: ','CPF / CNPJ\n','CPF nº '):
            self.assertTrue(cpfcheck.scan(FIELDS+'\n'+label+'01234567897')['01234567897'])
            self.assertTrue(cpfcheck.scan(SHORT+'\n'+label+CODE)[CODE])

    def test_security_fields(self):
        for text in (SHORT,LONG,'Código de segurança do CRV: '+CODE,'COD SEG CRLV-E\n'+CODE):
            self.assertFalse(cpfcheck.scan(text+'\nOutra coluna '+CODE))
            self.assertFalse(rede.lines(text))
            row=veiculos.row(TITLE+FIELDS+'\n'+text,'Página 1')
            self.assertIn('código de segurança',row)
            self.assertNotIn(CODE,row)
        self.assertIn(CODE,cpfcheck.scan('Código de segurança\n'+CODE))
        self.assertIn(CODE,cpfcheck.scan('Código de segurança do CLA\nCPF: '+CODE))

    def test_preserve_network(self):
        tokens=list(rede.extract(SHORT+' servidor.exemplo:443 192.0.2.1:8080'))
        self.assertEqual(tokens,[('Domínio','servidor.exemplo'),('Porta','443'),
                                 ('IPv4','192.0.2.1'),('Porta','8080')])
        self.assertIn(('Porta [CONFERIR]',CODE),list(rede.extract('servidor.exemplo:'+CODE)))
        self.assertIn(('Porta','443'),list(rede.extract('Seg.CRLVe:443')))

    def test_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw=TITLE+' CATEGORIA'+FIELDS+'\n'+SHORT+'\nCPF: 123.456.789-09'+ALT
            md=review.render('teste.pdf',raw,[])
            self.assertIn(raw,md)
            self.assertNotIn('sem identificação segura',md)
            path=Path(tmp)/'teste.md'
            path.write_text(md,encoding='utf8')
            report,failed=inteligente.run([path])
            self.assertFalse(failed)
            text=report.read_text(encoding='utf8').split('## Fontes e auditoria')[0]
            self.assertIn('Modelo provável — CRLV-e',text)
            self.assertIn('123.456.789-09',text)
            self.assertNotIn('Domínio',text)
            self.assertNotIn('Porta [CONFERIR]',text)
