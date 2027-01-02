"""A organização só recebe caminhos de um diretório temporário."""
import os
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
import organizar as o
import nomenclatura as n


class Organizar(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.folder=self.root/'historico'
        scratch=tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch=Path(scratch.name)
        self.a=self.root/'IMG_0001.JPG'
        self.b=self.root/'IMG_0002.JPG'
        self.a.write_bytes(b'primeiro')
        self.b.write_bytes(b'segundo')
        self.convert=Mock(return_value='Merry Christmas\nTe amo\nLia')

    def prep(self,paths,mode='copy'):
        items,errors=o.prepare(paths,mode,'discreto',self.folder,self.convert,scratch=self.scratch)
        self.assertEqual(errors,[])
        return items

    def run_mode(self,paths,mode):
        items=self.prep(paths,mode)
        targets=o.plan(items,mode)
        if mode=='copy':
            o.publish_copies(items,targets)
        else:
            results=o.apply(items,targets,mode,self.folder)
            self.assertTrue(all(msg.startswith('OK') for _,msg in results),results)
        return targets

    def test_copy(self):
        taken=self.root/'Bilhete de Natal.JPG'
        taken.write_bytes(b'outro')
        copies=self.run_mode([self.a,self.b,self.a],'copy')
        self.assertEqual([p.name for p in copies],['Bilhete de Natal.JPG','Bilhete de Natal (2).JPG'])
        dest=copies[0].parent
        self.assertRegex(dest.name,r'^Bilhetes de Natal - [0-9-]+ [0-9]{2}h[0-9]{2}$')
        report=dest/'00 - Bilhetes de Natal.md'
        self.assertEqual(set(dest.iterdir()),{*copies,report})
        text=report.read_text(encoding='utf8')
        self.assertNotIn('Markdown individuais',text)
        self.assertIn(copies[1].name,text)
        self.assertEqual(text.count('Te amo'),2)
        self.assertEqual(taken.read_bytes(),b'outro')
        for src,dst in zip([self.a,self.b],copies):
            self.assertEqual(src.read_bytes(),dst.read_bytes())
            self.assertFalse(src.samefile(dst))
        self.assertFalse(self.folder.exists())
        self.assertEqual(self.convert.call_count,2)

    def test_duplicate_across_folders(self):
        other=self.root/'outros'
        other.mkdir()
        duplicate=other/self.a.name
        duplicate.write_bytes(self.a.read_bytes())
        copies=self.run_mode([self.a,duplicate],'copy')
        self.assertEqual(copies[0].parent,copies[1].parent)
        self.assertEqual(copies[0].parent.parent,self.root)
        text=(copies[0].parent/copies.report_name).read_text(encoding='utf8')
        self.assertIn('Arquivo 02 idêntico ao arquivo 01',text)
        self.assertEqual(text.count('Te amo'),1)
        self.convert.assert_called_once_with(self.a)
        self.assertEqual(list(other.iterdir()),[duplicate])

    def test_removed_duplicate_not_in_report(self):
        self.b.write_bytes(self.a.read_bytes())
        self.convert.return_value=f'# {self.a.name}\n\nTeste de cópias'
        items=self.prep([self.a,self.b])[1:]
        targets=o.plan(items,'copy')
        o.publish_copies(items,targets)
        text=(targets[0].parent/targets.report_name).read_text(encoding='utf8')
        self.assertNotIn(self.a.name,text)
        self.assertIn(self.b.name,text)
        self.convert.assert_called_once()

    def test_copy_failure_leaves_no_output(self):
        items=self.prep([self.a,self.b])
        targets=o.plan(items,'copy')
        with patch('inteligente.organized_report',side_effect=OSError()):
            with self.assertRaises(OSError):
                o.publish_copies(items,targets)
        self.assertEqual(set(self.root.iterdir()),{self.a,self.b})
        self.b.write_bytes(b'modificado')
        with self.assertRaisesRegex(ValueError,'alterado'):
            o.publish_copies(items,targets)
        self.assertEqual(set(self.root.iterdir()),{self.a,self.b})

    def test_new_folder_same_minute(self):
        items=self.prep([self.a])
        first=o.plan(items,'copy')
        first[0].parent.mkdir()
        second=o.plan(items,'copy',stamp=first.folder_stamp)
        self.assertEqual(second[0].parent.name,first[0].parent.name+' (2)')
        o.publish_copies(items,second)
        self.assertFalse(list(first[0].parent.iterdir()))
        self.assertEqual(len(list(second[0].parent.iterdir())),2)

    def test_seven_copies_default_and_only_one_dialog_on_error(self):
        paths=[self.root/f'item-{i}.jpg' for i in range(7)]
        for i,path in enumerate(paths):
            path.write_bytes(bytes([i]))
        for fail in (False,True):
            with self.subTest(fail=fail):
                replies=[o.MODES['copy'],n.LEVELS['discreto'],'Próxima página','Concluir revisão','Criar cópias']
                if fail:
                    replies.append('Fechar')
                with patch.object(o,'ask',side_effect=replies) as ask, patch(
                        'inteligente.convert',self.convert), patch.object(
                        o,'publish_copies',wraps=o.publish_copies) as publish:
                    if fail:
                        publish.side_effect=PermissionError()
                    o.main(paths)
                publish.assert_called_once()
                self.assertEqual(ask.call_args_list[4].args[1],['Criar cópias','Voltar à prévia'])
                self.assertEqual(ask.call_count,len(replies))
                if fail:
                    self.assertIn('Sem permissão',ask.call_args.args[0])
                else:
                    dest,=[p for p in self.root.iterdir() if p.is_dir()]
                    self.assertEqual(len(list(dest.iterdir())),8)

    def test_preview_and_guide_names(self):
        from test_guias_iptu import sample
        for level in ('discreto','descritivo','detalhado'):
            with self.subTest(level=level),tempfile.TemporaryDirectory() as tmp:
                a,b=Path(tmp)/'a.pdf',Path(tmp)/'b.pdf'
                a.write_bytes(b'a')
                b.write_bytes(b'b')
                with patch('inteligente.convert',side_effect=[sample(),sample('10.555.003')]) as convert, patch.object(
                        o,'ask',side_effect=[o.MODES['copy'],n.LEVELS[level],'Concluir revisão',
                                            'Voltar à prévia','Concluir revisão','Criar cópias']) as ask:
                    o.main([a,b])
                self.assertEqual(convert.call_count,2)
                dest,=[x for x in a.parent.iterdir() if x.is_dir()]
                report,=dest.glob('*.md')
                preview=ask.call_args_list[2].args[0]
                self.assertIn(dest.name,preview)
                self.assertIn(report.name,preview)
                self.assertTrue(dest.name.startswith(report.stem[5:]+' - '))
                self.assertEqual(len(list(dest.glob('*.pdf'))),2)
                if level!='discreto':
                    self.assertIn('Guia 10.555.003',preview)
                if level=='detalhado':
                    self.assertIn('Rua Da Estação',report.name)
                self.assertIn('2 de 2 arquivos processados',report.read_text(encoding='utf8'))

    def test_rename_and_undo(self):
        paths=[self.a,self.b]
        renamed=self.run_mode(paths,'rename')
        self.assertFalse(self.a.exists())
        self.assertEqual(renamed[0].read_bytes(),b'primeiro')
        for record in self.folder.iterdir():
            self.assertNotIn('Te amo',record.read_text())
            if os.name!='nt':
                self.assertEqual(record.stat().st_mode&0o077,0)
        self.convert.reset_mock()
        self.assertEqual(self.run_mode(renamed,'undo'),paths)
        self.convert.assert_not_called()
        self.assertEqual(self.a.read_bytes(),b'primeiro')
        self.assertEqual(self.b.read_bytes(),b'segundo')
        self.assertFalse(list(self.folder.iterdir()))

    def test_undo_conflict(self):
        renamed=self.run_mode([self.a],'rename')
        self.a.write_bytes(b'novo')
        items=self.prep(renamed,'undo')
        results=o.apply(items,o.plan(items,'undo'),'undo',self.folder)
        self.assertIn('ocupado',results[0][1])
        self.assertEqual(self.a.read_bytes(),b'novo')
        self.assertEqual(renamed[0].read_bytes(),b'primeiro')
        self.assertTrue(list(self.folder.iterdir()))

    def test_modified_before_undo(self):
        renamed=self.run_mode([self.a],'rename')
        renamed[0].write_bytes(b'editado')
        items,errors=o.prepare(renamed,'undo','discreto',self.folder,self.convert)
        self.assertFalse(items)
        self.assertTrue(errors)
        self.assertEqual(renamed[0].read_bytes(),b'editado')

    def test_race(self):
        for mode in ['copy','rename']:
            items=self.prep([self.a],mode)
            targets=o.plan(items,mode)
            if mode=='copy':
                targets[0].parent.mkdir()
            targets[0].write_bytes(b'novo')
            if mode=='copy':
                with self.assertRaises(FileExistsError):
                    o.publish_copies(items,targets)
            else:
                results=o.apply(items,targets,mode,self.folder)
                self.assertIn('ocupado',results[0][1])
            self.assertEqual(self.a.read_bytes(),b'primeiro')
            self.assertEqual(targets[0].read_bytes(),b'novo')
            self.assertFalse(list(self.root.glob('.samuelocr-*')))

    def test_changed_and_partial(self):
        items=self.prep([self.a,self.b],'rename')
        targets=o.plan(items,'rename')
        self.a.write_bytes(b'mudou')
        results=o.apply(items,targets,'rename',self.folder)
        self.assertIn('alterado',results[0][1])
        self.assertFalse(targets[0].exists())
        self.assertEqual(targets[1].read_bytes(),b'segundo')

    def test_log_error(self):
        items=self.prep([self.a],'rename')
        targets=o.plan(items,'rename')
        self.folder.write_bytes(b'local indisponivel')
        o.apply(items,targets,'rename',self.folder)
        self.assertTrue(self.a.exists())
        self.assertFalse(targets[0].exists())

    def test_invalid_edit(self):
        for title in ('','..','../fuga','a/b','x\\y','CON','com1.txt','x:2','a\x00b','a'*51,'\u202ecod'):
            with self.assertRaises(ValueError):
                o.validate(title)

    @unittest.skipIf(os.name=='nt','Atalhos exigem permissões específicas no Windows')
    def test_symlink(self):
        link=self.root/'link.jpg'
        link.symlink_to(self.a)
        items,errors=o.prepare([link,self.b],'copy','discreto',self.folder,self.convert)
        self.assertEqual([i.source for i in items],[self.b])
        self.assertEqual(len(errors),1)

    def test_cancel_confirmation(self):
        for mode in ('copy','rename'):
            with patch.object(o,'ask',side_effect=[o.MODES[mode],n.LEVELS['discreto'],'Concluir revisão','']), \
                 patch.object(o,'history',return_value=self.folder),patch('inteligente.convert',self.convert):
                o.main([self.a,self.b])
            self.assertEqual(set(self.root.iterdir()),{self.a,self.b})

    def test_edit_remove(self):
        items=self.prep([self.a,self.b])
        answers=iter(['Editar título',0,'Assunto novo','Retirar da seleção',1,'Concluir revisão','Criar cópias'])
        def choose(message,opts,**kwargs):
            action=next(answers)
            return opts[action] if isinstance(action,int) else action
        with patch.object(o,'ask',side_effect=choose):
            selected,targets=o.review(items,'copy')
        self.assertEqual(len(selected),1)
        self.assertEqual(targets[0].name,'Assunto novo.JPG')
        self.assertEqual(targets.report_name,'00 - Assunto novo.md')
        self.assertTrue(targets[0].parent.name.startswith('Assunto novo - '))
        o.publish_copies(selected,targets)
        self.assertEqual(len(list(targets[0].parent.iterdir())),2)
        self.assertTrue(self.b.exists())
        self.assertEqual(self.convert.call_count,2)

    def test_noop(self):
        self.convert.return_value='Texto sem assunto claro'
        items=self.prep([self.a],'rename')
        self.assertEqual(o.plan(items,'rename'),[self.a])
        self.assertEqual(o.apply(items,[self.a],'rename',self.folder)[0][1],'Sem alteração.')
        self.assertFalse(self.folder.exists())

    def test_separate_action(self):
        for path in (ROOT/'macos/Recursos').glob('*.workflow/Contents/document.wflow'):
            script=plistlib.loads(path.read_bytes())['actions'][0]['action']['ActionParameters']['COMMAND_STRING']
            self.assertEqual('organizar.py' in script,path.parent.parent.name.startswith('Organizar '))

    def test_cancel_after_error(self):
        with patch.object(o,'ask',side_effect=[o.MODES['copy'],n.LEVELS['discreto'],'']), \
             patch('inteligente.convert',self.convert):
            o.main([self.root/'inexistente.jpg',self.b])
        self.assertEqual(set(self.root.iterdir()),{self.a,self.b})

    def test_full_flow(self):
        with patch.object(o,'history',return_value=self.folder),patch('inteligente.convert',self.convert):
            with patch.object(o,'ask',side_effect=[o.MODES['rename'],n.LEVELS['discreto'],
                       'Concluir revisão','Voltar à prévia','Concluir revisão','Confirmar renomeação','Fechar']):
                o.main([self.a])
            renamed=self.root/'Bilhete de Natal.JPG'
            self.assertTrue(renamed.exists())
            with patch.object(o,'ask',side_effect=[o.MODES['undo'],'Concluir revisão','Restaurar nomes','Fechar']):
                o.main([renamed])
            self.assertEqual(self.a.read_bytes(),b'primeiro')
            self.assertFalse(renamed.exists())
            self.assertEqual(self.convert.call_count,1)
