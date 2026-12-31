import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import cnm
import inteligente
import review

CODE = 'CNM 123456.3.0000042-28'
HEADER = 'Matrícula nº 42 Livro nº 3'
WRONG = CODE + '\n' + HEADER.replace('42', '43')


class CnmSummary(unittest.TestCase):
    def batch(self, *texts):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        paths = []
        for i, raw in enumerate(texts):
            path = Path(folder.name) / f'ficha{i}.md'
            path.write_text(review.render('teste', raw, []), encoding='utf8')
            paths.append(path)
        report, failed = inteligente.run(paths)
        self.assertEqual(failed, 0)
        return report.read_text(encoding='utf8').split('## Arquivos')[0]

    def test_three_files(self):
        summary = self.batch(CODE+'\n'+HEADER, WRONG, '## Página 1\n'+CODE+'\n## Página 2\n'+HEADER)
        self.assertIn('Campos com possíveis divergências — 1 ·', summary)
        self.assertEqual(summary.count('Arquivo 02, página 1'), 1)
        self.assertIn('0000042', summary)
        self.assertIn('43', summary)
        individual = review.render('teste', WRONG, [])
        self.assertIn('Divergência com o cabeçalho', individual)
        self.assertNotIn('Nenhuma divergência detectada', individual)
        self.assertIn(WRONG, individual)

    def test_book_and_duplicate(self):
        raw = '## Página 7\n'+CODE+'\n'+HEADER[:-1]+'2'
        summary = self.batch(raw, raw)
        self.assertIn('Campos com possíveis divergências — 1 ·', summary)
        self.assertIn('Arquivo 01, página 7', summary)
        self.assertIn('livro', summary.lower())

    def test_no_unsafe_link(self):
        alt = '<details>'+CODE+'</details>'
        summary = self.batch(HEADER+'\n'+alt, WRONG+'\n<details>'+CODE[:-1]+'9</details>',
                             CODE+'\n'+HEADER, CODE, HEADER)
        self.assertIn('Campos com possíveis divergências — 0 ·', summary)



BASE = '65432120012345'
LAND = 'CNM '+BASE+cnm.dv(BASE)
OFFICE = '7º REGISTRO DE IMÓVEIS\nDE VILA TESTE'
GRID = """-MATRÍCULA- IMÓVEL Registro Anterior
Bairro Modelo
ÍNDICE R. 777
12.345  05  21  99
LOTE  QUADRA  SEÇÃO"""
DEED = """## Página 1
ESCRITURA PÚBLICA DE COMPRA E VENDA
## Página 2
da matrícula nº 12.345 do Cartório do 7º Ofício de Registro de Imóveis de Vila
Teste – MG."""
SHEET = f'## Página 1\n{LAND}\n{OFFICE}\n'


class PropertyComparison(unittest.TestCase):
    def report(self, *texts):
        with tempfile.TemporaryDirectory() as d:
            paths = []
            for i, text in enumerate(texts):
                path = Path(d)/f'{i}.md'
                path.write_text(review.render('teste', text, []), encoding='utf8')
                paths.append(path)
            report, failed = inteligente.run(paths)
            self.assertEqual(0, failed)
            return report.read_text(encoding='utf8').partition('## Fontes e auditoria')[0]

    def test_layout(self):
        check = cnm.check_page(SHEET + GRID)
        self.assertEqual(check.header, '12.345')
        self.assertEqual(check.reading, 'principal')
        check = cnm.check_page(SHEET + GRID.replace('12.345', '12.346'))
        self.assertTrue(check.conflict)
        self.assertIn('12346', check.status)

    def test_alternative(self):
        raw = SHEET+'12.34\nRegistro Anterior\nR. 777\n<details><summary>Apple Vision</summary>\n'+GRID+'</details>'
        single = review.render('teste', raw, [])
        self.assertIn('Matrícula 12.345 no cabeçalho e 0012345 no CNM', single)
        self.assertIn(raw, single)
        result = self.report(DEED, raw)
        self.assertIn('Escritura · Arquivo 01, página 2', result)
        self.assertIn('Ficha · Arquivo 02, página 1', result)
        self.assertIn('alternativa de Apple Vision', result)
        self.assertIn('7º Registro de Imóveis de Vila Teste', result)
        self.assertIn('Campos com possíveis divergências — 0 ·', result)

    def test_ambiguous_layout(self):
        for text in ('12.345\nRegistro Anterior\nR. 777', GRID.replace('LOTE  QUADRA','PROTOCOLO'),
                     GRID+'\n<details>'+GRID.replace('12.345','12.346')+'</details>'):
            self.assertFalse(cnm.check_page(SHEET+text).header)

    def test_reject_weak_matches(self):
        for deed, sheet in (
            (DEED.replace('7º', '8º'), SHEET),
            (DEED.replace('Teste', 'Nova'), SHEET),
            (DEED.replace('MG', 'SP'), SHEET.replace('VILA TESTE','VILA TESTE - MG')),
            (DEED.replace('12.345','12.346'), SHEET),
            (DEED.replace('ESCRITURA PÚBLICA','FICHA'), SHEET),
            (DEED, SHEET.replace(OFFICE,'')),
            (DEED, SHEET.replace(LAND,LAND[:-2]+'00')),
        ):
            with self.subTest(deed=deed, sheet=sheet):
                self.assertNotIn('Matrícula, CNM e escritura', self.report(deed, sheet+GRID))

    def test_multiple_registries(self):
        base = '76543220012345'
        result = self.report(DEED, SHEET+GRID, SHEET.replace(LAND,'CNM '+base+cnm.dv(base))+GRID)
        self.assertIn('vários CNMs possíveis', result)
        self.assertNotIn('Matrícula, CNM e escritura', result)
