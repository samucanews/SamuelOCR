"""TA-011. Nenhum provedor de nuvem ou motor é necessário."""
import errno
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import lote
import nomenclatura


class Batch(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.paths=[self.root/f'tela{i}.png' for i in range(8)]
        for i,p in enumerate(self.paths):
            p.write_bytes(bytes([i]))
        self.calls=[]
        self.blocked=set(self.paths[1:])
        real=Path.stat
        def local(p,*args,**kwargs):
            if p in self.blocked:
                return SimpleNamespace(st_flags=0x40000000,st_mode=stat.S_IFREG)
            return real(p,*args,**kwargs)
        self.enterContext(patch.object(Path,'stat',local))
        self.enterContext(patch.object(nomenclatura,'ask',side_effect=lambda msg,opts,**kw:opts[0]))

    def convert(self,p):
        self.calls.append(p)
        return '# '+p.name+'\n\nTexto disponível para leitura de teste.'

    def smart(self,prompt=lote.retry):
        return inteligente.run(self.paths,self.convert,naming=nomenclatura.preview,prompt=prompt)

    def test_partial_no_open(self):
        real=Path.open
        opened=[]
        def spy(p,*args,**kwargs):
            opened.append(p)
            return real(p,*args,**kwargs)
        with patch.object(Path,'open',spy):
            report,errors=self.smart()
            self.assertEqual(errors,7)
            self.assertIn('1 de 8 arquivos processados · Falhas — 7',report.read_text())
            self.assertEqual(len(list(report.parent.iterdir())),2)
            self.assertEqual(report.read_text().count(lote.CLOUD),7)
            self.assertEqual(lote.save(self.paths,self.convert),1)
        self.assertEqual(self.calls,[self.paths[0]]*2)
        self.assertFalse(set(opened)&self.blocked)

    def release(self,total,failures):
        self.assertEqual(total,8)
        self.assertEqual(list(failures),[1,3])
        self.blocked.clear()
        return True

    def test_retry_smart(self):
        self.blocked={self.paths[0],self.paths[2]}
        report,errors=self.smart(self.release)
        self.assertEqual(errors,0)
        self.assertCountEqual(self.calls,self.paths)
        self.assertEqual(len(list(report.parent.iterdir())),9)
        text=report.read_text()
        self.assertLess(text.index('Arquivo 01'),text.index('Arquivo 02'))

    def test_retry_save(self):
        self.blocked={self.paths[0],self.paths[2]}
        self.assertEqual(lote.save(self.paths,self.convert,self.release),8)
        self.assertCountEqual(self.calls,self.paths)
        self.assertEqual(len(list(self.root.glob('*.md'))),8)

    def test_all_and_cancel(self):
        self.assertIsNone(lote.save(self.paths,self.convert,lambda *_:None))
        self.assertEqual(self.smart(lambda *_:None),(None,0))
        self.assertEqual(len(list(self.root.iterdir())),8)
        self.blocked=set(self.paths)
        self.assertEqual(lote.save(self.paths,self.convert),0)
        report,errors=self.smart()
        self.assertEqual(errors,8)
        self.assertEqual(list(report.parent.iterdir()),[report])
        self.assertIn('0 de 8',report.read_text())

    def test_windows_flags(self):
        for flag in (0x1000,0x40000,0x400000):
            with patch.object(Path,'stat',return_value=SimpleNamespace(st_file_attributes=flag)):
                with self.assertRaises(lote.Unavailable):
                    lote.check(self.paths[0])

    def test_temporary_error_mixed(self):
        self.blocked.clear()
        self.paths[1]=self.root/'teste.pdf'
        self.paths[1].touch()
        def convert(p):
            if p==self.paths[0]:
                raise OSError(errno.EDEADLK,'texto privado')
            return self.convert(p)
        report,errors=inteligente.run(self.paths,convert,naming=nomenclatura.preview)
        self.assertEqual(errors,1)
        self.assertIn('temporariamente indisponível',report.read_text())
        self.assertNotIn('texto privado',report.read_text())
        self.assertEqual(self.calls,self.paths[1:])
