"""Opção explícita, por seleção, sem depender do desktop durante os testes."""
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
import inteligente
import metadados
import privacidade
import review


class PrivacyTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for key in ('SAMUELOCR_FOTOS','SAMUELOCR_METADADOS','SAMUELOCR_TESTE_INSTALADOR'):
            os.environ.pop(key,None)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_once_per_selection(self):
        for platform,ui in [('darwin','mac'),('win32','windows')]:
            with patch.object(sys,'platform',platform),patch.object(privacidade,ui) as dialog:
                self.assertEqual(privacidade.choose(['a.pdf','b.zip','c.docx','foto.jpg.md']),'padrao')
                dialog.assert_not_called()
                dialog.return_value='Incluir GPS'
                files=['Pessoal.'+ext[1:].upper() for ext in privacidade.IMAGES]+['outro.pdf']
                self.assertEqual(privacidade.choose(files),'sensivel')
                dialog.assert_called_once()
                message=dialog.call_args.args[0]
                self.assertIn('9 imagens',message)
                self.assertNotIn('Pessoal',message)
                self.assertIn('GPS',message)
                dialog.return_value='Sem GPS'
                self.assertEqual(privacidade.choose(['foto.heic']),'padrao')
                for invalid in ('','cancelar','sensivel','erro'):
                    dialog.return_value=invalid
                    self.assertEqual(privacidade.choose(['foto.jpg']),'cancelar')

    def test_installer_no_dialog(self):
        os.environ['SAMUELOCR_TESTE_INSTALADOR']='1'
        with patch('privacidade.mac') as mac,patch('privacidade.windows') as windows:
            self.assertEqual(privacidade.choose(['amostra.png']),'padrao')
            mac.assert_not_called()
            windows.assert_not_called()

    def test_mixed(self):
        photo = self.folder/'a.JPG'
        pdf = self.folder/'b.pdf'
        old = self.folder/'c.md'
        photo.write_bytes(b'photo')
        pdf.write_bytes(b'pdf')
        def convert(path):
            if path == photo:
                metadata = metadados.photo((200,100),{315:'Autor privado',305:'Editor X',42033:'Serial privado'},
                                          {36867:'2020:12:24 10:00:00'},
                                          {1:'S',2:20,3:'W',4:40})
            else:
                metadata = metadados.document_fields({'Author':'Autor do PDF'}.get,'PDF')
            return review.render(path,'## Página 1\nTexto do arquivo',[],metadata=metadata)
        os.environ['SAMUELOCR_FOTOS']='sensivel'
        old.write_text(convert(photo).replace('Autor privado','Autor antigo'),encoding='utf8')
        before = [p.read_bytes() for p in (photo,pdf,old)]
        for mode in ('padrao','sensivel','padrao'):
            os.environ['SAMUELOCR_FOTOS']=mode
            report,failed = inteligente.run([photo,pdf,old],convert)
            self.assertFalse(failed)
            for path in (report,report.parent/'01 - a.md'):
                text = path.read_text(encoding='utf8')
                self.assertIn('Captura EXIF',text)
                for field in ('Autor privado','Editor X'):
                    self.assertEqual(text.count(field),1)
                self.assertEqual(text.count('latitude -20.000000'),int(mode=='sensivel'))
                for field in ('Autor do PDF','Autor antigo','Serial privado'):
                    self.assertNotIn(field,text)
        self.assertEqual(before,[p.read_bytes() for p in (photo,pdf,old)])

    def test_archived_photo(self):
        os.environ['SAMUELOCR_FOTOS']='sensivel'
        def run(args,**kwargs):
            self.assertNotIn('SAMUELOCR_FOTOS',kwargs['env'])
            Path(args[-1]).write_text('Leitura',encoding='utf8')
        with patch('inteligente.subprocess.run',side_effect=run):
            self.assertEqual(inteligente.convert(Path('foto.jpg'),archived=True),'Leitura')

    @unittest.skipUnless(sys.platform=='darwin','Ações do Finder')
    def test_cancel_all_mac_actions(self):
        workflows = list((ROOT/'macos/Recursos').glob('*.workflow/Contents/document.wflow'))
        self.assertEqual(len(workflows),4)
        workflows=[f for f in workflows if not f.parent.parent.name.startswith('Organizar ')]
        self.assertEqual(len(workflows),3)
        for flow in workflows:
            script = plistlib.loads(flow.read_bytes())['actions'][0]['action']['ActionParameters']['COMMAND_STRING']
            query = '"$base/runtime/bin/python" "$base/privacidade.py" "$@"'
            self.assertEqual(script.count(query),1)
            script = script.replace(query,'printf cancelar').replace('/usr/bin/pbcopy','false')
            subprocess.run(['zsh','-c',script,'test',self.folder/'a.jpg'],check=True)
            self.assertFalse(list(self.folder.iterdir()))
