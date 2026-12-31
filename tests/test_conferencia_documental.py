"""Exemplos sintéticos para cruzamento e cabeçalhos."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import cpfcheck
import inteligente
import iptu_bh

A = 'Nome completo: Ana María Exemplo\nCPF: 123.456.789-09'
B = 'Ana Maria Exemplo, solteira, engenheira, CPF nº 123.457.789-09'
INDEX = '\nÍndice cadastral: 102007H002D075X'


def analyze(*pages):
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for i,page in enumerate(pages,1):
            path = Path(tmp)/f'{i}.md'
            path.write_text('## Página 2\n'+page,encoding='utf8')
            files.append((i,path))
        return inteligente.analyze(files)


class Persons(unittest.TestCase):
    def test_one_difference(self):
        for pair in ((A,B),(B,A)):
            result = analyze(*pair)
            rows = [r for r in result[2] if 'CPF ·' in r]
            self.assertEqual(len(rows),1)
            for item in ('6º','Arquivo 01, página 2','Arquivo 02, página 2',
                         'dígitos compatíveis','dígitos incompatíveis','homônimos'):
                self.assertIn(item,rows[0])
            self.assertNotIn('123.45',rows[0])
            self.assertNotIn(cpfcheck.CPF_WARNING,str(result[3]))

    def test_distinct_context(self):
        for field in ('Mãe','Filiação','Nascimento'):
            self.assertFalse(analyze(A+'\n'+field+': X',B+'\n'+field+': Y')[2])

    def test_weak_links(self):
        for other in (B.replace('Ana','Eva'), B.replace('457','477'),
                      B.replace('CPF nº',''), B.replace('123','***'),
                      B.replace('Ana','A na'), B.replace('solteira','representada por')):
            self.assertFalse(analyze(A,other)[2],other)
        self.assertFalse(analyze(A+'\n## Página 3\n'+B)[2])
        self.assertFalse(analyze(A,B,B.replace('457','458'))[2])

    def test_second_reading(self):
        split = B.replace('Ana','A na')
        def alt(value):
            return split+'\n<details><summary>Apple Vision</summary>\n'+value+'</details>'
        self.assertTrue(analyze(A,alt(B))[2])
        self.assertFalse(analyze(A,alt(B.replace('457','458')))[2])

    def test_other_warning_preserved(self):
        result = analyze(A,B+'\nCPF: 123.459.789-09')
        self.assertIn(cpfcheck.CPF_WARNING,str(result[3]))
        self.assertEqual(len(result[2]),1)


class Headers(unittest.TestCase):
    def test_split(self):
        for header in ('PREFEITURA - DRAM -\nBELO HORIZONTE\nRECEITA MUNICIPAL',
                       'Prefeitura Municipal de\nBelo Horizonte - MG',
                       'Prefeitura\nDAM\nBelo Horizonte\nIPTU'):
            self.assertEqual(iptu_bh.issuer(header),'Belo Horizonte')
            self.assertIn('Estrutura compatível com BH',iptu_bh.report(header+INDEX))
            self.assertIn('Município emissor — Belo Horizonte',str(analyze(header+INDEX)[5]))

    def test_other_city(self):
        header = 'Prefeitura de São João da Ponte\nIPTU\nContribuinte\nCEP 00000-000 Belo Horizonte'
        self.assertEqual(iptu_bh.issuer(header),'São João da Ponte')
        self.assertNotIn('Zona 102',iptu_bh.report(header+INDEX))

    def test_address_does_not_override_issuer(self):
        raw = 'Prefeitura de São Paulo\nIPTU\nContribuinte\nMunicípio: Belo Horizonte'
        self.assertNotIn('Zona 102',iptu_bh.report(raw+INDEX))
        self.assertIn('Confira o município indicado',iptu_bh.report(
            'Prefeitura de Belo Horizonte\nMunicípio do imóvel: Nova Lima'+INDEX))

    def test_partial(self):
        for raw in ('PREFEITURA\nCONTRIBUINTE\nBelo Horizonte','Prefeitura\nAna Exemplo\nRua Dois',
                    'Prefeitura Municipal de\nIPTU','Município de nascimento\nIPTU',
                    'Município do imóvel: Contagem','Prefeitura de Curitiba\nPrefeitura de Fortaleza',
                    'Prefeitura\n- DRAM -\nRua das Flores\nIPTU','IPTU\nCEP 00000-000 Belo Horizonte'):
            self.assertFalse(iptu_bh.issuer(raw),raw)

    def test_separate_pages(self):
        raw = '## Página 1\nPrefeitura de Belo Horizonte\nIPTU\n## Página 2'+INDEX
        self.assertIn('Página 2 · Município não confirmado',iptu_bh.report(raw))
