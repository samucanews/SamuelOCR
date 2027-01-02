"""TA-019. Documentos sintéticos, sem consultas a cadastros."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import contatos
import cpfcheck
import inteligente
import review


class Contacts(unittest.TestCase):
    def test_variants(self):
        for phone in ['(31)90000-0001','31 90000-0001','31 9 0000-0001','31 9 0000 0001','+55 31900000001',
                      'WhatsApp: 31900000001','+55 31 90000-0001','Celular\n31900000001']:
            with self.subTest(phone=phone):
                raw=phone+'\nChave Pix: 31900000001'
                with patch.object(cpfcheck,'valid',side_effect=AssertionError):
                    result=cpfcheck.report(raw)
                self.assertIn('DDD 31 — Minas Gerais',result)
                self.assertIn('Tipo provável — Celular',result)
                self.assertNotIn('Conferência de CPF',result)
                self.assertFalse(inteligente.evidence(raw,'')[0])

    def test_international_key(self):
        raw='(31) 90000-0001\nChave Pix: +55 31900000001'
        self.assertFalse(cpfcheck.scan(raw))
        self.assertIn('Tipo provável — Celular',cpfcheck.report(raw))
        self.assertNotIn('Tipo provável',cpfcheck.report(raw.replace('Chave','## Página 2\nChave')))

    def test_ddd(self):
        self.assertEqual(len(contatos.UF),67)
        self.assertIn('Distrito Federal / Goiás',cpfcheck.report('Tel. (61) 3000-0001'))
        self.assertIn('Telefone fixo',cpfcheck.report('Fone: 1130000001'))
        self.assertNotIn('Celular',cpfcheck.report('Telefone: 00900000001'))
        self.assertNotIn('Celular',cpfcheck.report('Contato: 31800000001'))
        self.assertIn('Rio Grande do Sul',cpfcheck.report('Cel: +55 (55) 90000-0001'))

    def test_accidental_match(self):
        number=next('319000000'+f'{d:02}' for d in range(100) if cpfcheck.valid('319000000'+f'{d:02}'))
        self.assertEqual(cpfcheck.scan(number),{number:False})
        contact='Telefone: '+number+'\nChave Pix: '+number
        self.assertFalse(cpfcheck.scan(contact))
        conflict=contact+'\nCPF: '+number
        self.assertEqual(cpfcheck.scan(conflict),{number:True})
        self.assertIn('conflitantes',cpfcheck.report(conflict))
        self.assertIn('Conferência de CPF',cpfcheck.report(conflict))

    def test_pix_only(self):
        for key in ['31900000001','52998224725','529.982.247-25','+5531900000001']:
            result=cpfcheck.report('Chave Pix:\n'+key)
            self.assertIn('Tipo indeterminado',result)
            self.assertNotIn('Conferência de CPF',result)
        self.assertNotIn('Chave Pix —',cpfcheck.report('Pix: 31900000001@example.org'))

    def test_explicit_cpf(self):
        raw='CPF: 529.982.247-25\nPix: 52998224725'
        self.assertIn('Tipo provável — CPF',cpfcheck.report(raw))
        self.assertIn('Conferência de CPF',cpfcheck.report(raw))
        self.assertIn('Conferência de CPF',cpfcheck.report('CPF: 31900000001'))

    def test_disagreement(self):
        raw='Celular: 31900000001\nPix: 31900000001'
        result=cpfcheck.report(raw+'\n<details>Pix: 31900000002</details>')
        self.assertIn('[CONFERIR]',result)
        self.assertNotIn('Tipo provável',result)
        self.assertNotIn('Tipo provável',cpfcheck.report('Telefone: 31900000001\nPix: 31900000002'))

    def test_two_sources(self):
        with tempfile.TemporaryDirectory() as t:
            paths=[Path(t)/f'{i}.txt' for i in (1,2)]
            for path,raw in zip(paths,['(31) 90000-0001','Chave Pix: 31900000001']):
                path.write_text(raw,encoding='utf8')
            def convert(p):
                return review.render(p,'## Página 1\n'+p.read_text(encoding='utf8'),[])
            report,fail=inteligente.run(paths,converter=convert)
            self.assertFalse(fail)
            text=report.read_text(encoding='utf8')
            self.assertIn('Tipo indeterminado',text)
            self.assertIn('Dados de contato',text)
            self.assertNotIn('Tipo provável',text)
