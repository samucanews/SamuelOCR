"""Formulários fictícios. Os identificadores são apenas texto de teste."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import forms
import inteligente
import review
import veiculos as v
from versao import APP_TITLE

FIELDS = '\nCÓDIGO RENAVAM 00123456789\nPLACA XYZ1234\nCHASSI\nMARCA/MODELO'
TITLE = 'CERTIFICADO DE REGISTRO E LICENCIAMENTO DE VEÍCULO'
TRANSFER = 'AUTORIZAÇÃO PARA TRANSFERÊNCIA DE PROPRIEDADE DE VEÍCULO'
PARTIES = '\nNOME DO COMPRADOR\nASSINATURA DO VENDEDOR\nVALOR DA VENDA'
SAMPLES = {
    v.CRV: 'CERTIFICADO DE REGISTRO\nDE VEICUL0'+FIELDS,
    v.CRLV: TITLE+'\nEXERCÍCIO 2017'+FIELDS,
    v.DIGITAL: TITLE+'\nDIGITAL\nEXERCÍCIO 2025'+FIELDS,
    v.ATPV: TRANSFER+' - DIGITAL'+FIELDS+PARTIES,
    v.RECEIPT: 'Recibo de transferência de veículo'+PARTIES,
}


class Vehicles(unittest.TestCase):
    def test_individual(self):
        for kind,raw in SAMPLES.items():
            with self.subTest(kind=kind):
                md = review.render('foto.png',raw,[])
                self.assertIn('Página 1 · Modelo provável — '+kind+'.',md)
                self.assertIn(raw,md)
                self.assertIn(APP_TITLE,md)
                self.assertNotIn('Conferência de CPF',md)

    def test_mixed_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i,raw in enumerate([*SAMPLES.values(),'Nota de oficina'+FIELDS]):
                path = Path(tmp)/f'{i}.md'
                path.write_text(review.render('teste','## Página 7\n'+raw,[]),encoding='utf8')
                paths.append(path)
            result,failed = inteligente.run(paths)
            self.assertFalse(failed)
            text = result.read_text(encoding='utf8').split('## Fontes e auditoria')[0]
            self.assertEqual(text.count('Modelo provável'),5)
            for i,kind in enumerate(SAMPLES,1):
                self.assertIn(f'Arquivo {i:02d}, página 7 · Modelo provável — {kind}.',text)

    def test_short_titles(self):
        for title,kind in [('CRV',v.CRV),('CRLV-e',v.DIGITAL),('ATPV-e',v.ATPV),('DUT',v.RECEIPT)]:
            self.assertEqual(v.classify(title+FIELDS+(PARTIES if kind in (v.ATPV,v.RECEIPT) else ''))[0],kind)
        self.assertEqual(v.classify(TRANSFER+PARTIES)[0],v.RECEIPT)

    def test_wrapped_acronyms(self):
        self.assertEqual(v.classify(TITLE+'\nCRLV-e'+FIELDS)[0],v.DIGITAL)
        self.assertEqual(v.classify(TRANSFER+'\nATPV-e'+FIELDS+PARTIES)[0],v.ATPV)

    def test_uncertain(self):
        for raw in ('Multa de trânsito. Placa ABC1234','Apresentar CRLV-e'+FIELDS,
                    TITLE+FIELDS,'CRV\nPlaca ABC1234', 'CRLV-e\nConstam placa, chassi e RENAVAM',
                    'Recibo de compra e venda'+PARTIES,'ATPV-e'+FIELDS,
                    'CRV\nCRLV-e'+FIELDS,'CRLV\nCRLV-e'+FIELDS, 'CRV\n'+'texto\n'*50+FIELDS,
                    SAMPLES[v.CRLV]+'\nASSINADO DIGITALMENTE'):
            self.assertIsNone(v.classify(raw),raw)
            self.assertNotIn(v.SECTION,review.render('CRLV-e.pdf',raw,[]))

    def test_pages(self):
        raw = '## Página 2\nCRV\n## Página 5\n'+FIELDS
        self.assertFalse(v.report(raw))
        raw = '## Página 3\n'+SAMPLES[v.CRV]+'\n## Página 6\n'+SAMPLES[v.RECEIPT]
        self.assertIn('Página 3 · Modelo provável — CRV',v.report(raw))
        self.assertIn('Página 6 · Modelo provável — Recibo',v.report(raw))

    def test_no_blending(self):
        alternative = forms.fold(SAMPLES[v.DIGITAL],'Leitura alternativa (Tesseract)')
        self.assertIsNone(v.classify('CRV'+alternative))
        self.assertIsNone(v.classify(SAMPLES[v.CRV]+alternative))
        self.assertEqual(v.classify(SAMPLES[v.DIGITAL]+alternative)[0],v.DIGITAL)
