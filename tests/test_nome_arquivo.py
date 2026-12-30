import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import review
from registro_civil import filename_note

RAW = 'Certidão de casamento\nData do registro 18/03/1987\nCertidão emitida em 19 de julho de 2023'


class TestNome(unittest.TestCase):
    def test_formatos(self):
        for name in ('19 de julho 2003','19 de julho de 2003','19_07_2003','2003-07-19','19.07.2003'):
            with self.subTest(name=name):
                note=filename_note('Certidão '+name+'.pdf',RAW)
                self.assertIn('19/07/2003',note)
                self.assertIn('19/07/2023',note)

    def test_sem_aviso(self):
        for name in ('2023','31-02-2020','18 03 1987','19 de julho 2023','19 07 23','sem data','01-01-2020 e 02-02-2020'):
            self.assertFalse(filename_note(name+'.pdf',RAW))
        for body in (RAW+'\nCertidão emitida em 20/07/2023','CNH\nData de emissão 19/07/2023','Certidão de casamento','Certidão de nascimento\nData de emissão 01/01/2999'):
            self.assertFalse(filename_note('02-01-2020.pdf',body))

    def test_fechamento(self):
        note=filename_note('20_08_2018.jpg','Certidão de casamento\nDou fé. Cidade, 20/08/2014.')
        self.assertIn('provável',note)
        self.assertIn('20/08/2014',note)

    def test_copias(self):
        for names in [('19-07-2023','19-07-2003'),('19-07-2003','19-07-2023')]:
            with tempfile.TemporaryDirectory() as tmp:
                paths=[Path(tmp)/(n+'.pdf') for n in names]
                for p in paths:
                    p.write_bytes(b'teste')
                report,errors=inteligente.run(paths,lambda p:review.render(p,RAW,[]))
                self.assertFalse(errors)
                self.assertEqual(report.read_text().split('## Fontes e auditoria')[0].count('Nome do arquivo —'),1)
                for i,p in enumerate(paths,1):
                    md=next(report.parent.glob(f'{i:02d} - *.md')).read_text()
                    self.assertEqual('Nome do arquivo —' in md,'2003' in p.name)
                    self.assertEqual(p.read_bytes(),b'teste')
