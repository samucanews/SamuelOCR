"""Pasta do consolidado, sem diálogos, OCR ou documentos reais."""
from datetime import datetime
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n


class BatchFolder(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.files=[self.root/'1.txt',self.root/'2.txt']
        for src,term in zip(self.files,['COM','SEM']):
            src.write_text('AUTORIZAÇÃO DE USO '+term+' GARANTIA',encoding='utf8')
        self.convert=Mock(side_effect=lambda p:p.read_text(encoding='utf8'))
        clock=patch.object(n,'datetime',wraps=datetime)
        self.clock=clock.start()
        self.addCleanup(clock.stop)
        self.clock.now.return_value=datetime(2026,2,3,4,5)

    def generate(self,choices,files=None):
        with patch.object(n,'ask',side_effect=choices) as dialog:
            report,fail=inteligente.run(files or self.files,self.convert,naming=n.preview)
        self.assertEqual(fail,0)
        if report and dialog.called:
            self.assertIn('Pasta → '+report.parent.name,dialog.call_args.args[0])
        return report

    def test_levels(self):
        for level,subject in [('discreto','Autorizações'),('descritivo','Autorizações de uso - 2 documentos'),
                              ('detalhado','Autorizações de uso - Com e sem garantia')]:
            report=self.generate([n.LEVELS[level],'Gravar arquivos'])
            self.assertEqual(report.parent.name,f'Markdown Inteligente - {subject} - 2026-02-03 04h05')
            self.assertTrue(report.name.startswith('00 - '))
        self.assertEqual(self.convert.call_count,6)

    def test_change_and_cancel(self):
        self.assertIsNone(self.generate([n.LEVELS['discreto'],'']))
        self.assertEqual(set(self.root.iterdir()),set(self.files))
        self.convert.reset_mock()
        report=self.generate([n.LEVELS['discreto'],'Mudar nomenclatura',
                              n.LEVELS['detalhado'],'Gravar arquivos'])
        self.assertIn('Com e sem garantia',report.parent.name)
        self.assertEqual(self.convert.call_count,2)

    def test_single_and_collisions(self):
        for suffix in ('',' (2)',' (3)'):
            report=self.generate([n.LEVELS['detalhado'],'Gravar arquivos'],self.files[:1])
            self.assertEqual(report.parent.name,'Markdown Inteligente - Autorização de uso com garantia - 2026-02-03 04h05'+suffix)
            self.assertEqual(list(report.parent.iterdir()),[report])

    def test_no_subject(self):
        report=self.generate([n.LEVELS['original'],'Gravar arquivos'])
        self.assertEqual(report.parent.name,'Markdown Inteligente - 2026-02-03 04h05')
        self.files[0].write_text('Texto de teste para arquivo único.',encoding='utf8')
        report=self.generate([],self.files[:1])
        self.assertEqual(report.parent.name,'Markdown Inteligente - 2026-02-03 04h05 (2)')

    def test_race(self):
        targets=n.Targets()
        targets.folder_subject='Assunto'
        proposed=n.batch_folder(self.root,targets)
        self.assertFalse(proposed.exists())
        self.clock.now.return_value=datetime(2026,2,3,4,6)
        proposed.write_text('ocupado')
        actual=n.batch_folder(self.root,targets,create=True)
        self.assertEqual(actual.name,proposed.name+' (2)')
        self.assertEqual(proposed.read_text(),'ocupado')

    def test_long_path(self):
        targets=n.Targets([self.root/'01 - Exemplo.md'])
        targets.folder_subject='Grupo '+('A'*70)
        base=self.root/('x'*110)
        with patch.object(n.os,'name','nt'):
            self.assertEqual(n.batch_folder(base,targets).name,'Markdown Inteligente - 2026-02-03 04h05')
