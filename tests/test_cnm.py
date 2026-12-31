import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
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
