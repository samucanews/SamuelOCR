"""Exemplos fictícios. Não dependem de rede, modelo ou OCR."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n


class Names(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.stage=self.root/'tmp'
        self.stage.mkdir()

    def rows(self,texts):
        rows=[]
        for i,text in enumerate(texts,1):
            src=self.root/f'IMG_{i:04d}.jpg'
            src.write_bytes(bytes([i]))
            tmp=self.stage/f'{i}.md'
            tmp.write_text(text,encoding='utf8')
            rows.append((i,src,tmp))
        return rows

    def titles(self,texts,level='discreto'):
        return [x.name for x in n.plan(self.rows(texts),level)]

    def test_five(self):
        names=['Lia Silva','Célia Rosa','Carla Souza','Raul Reis','Caio Pires']
        docs=['CNH\nNome: '+x+'\nFiliação: Outra Pessoa\nEmissão: 10/05/2023\nCPF: 00000000000' for x in names]
        for mode,expected in [
            ('discreto',[f'CNH - {i:03d}.md' for i in range(1,6)]),
            ('descritivo',[f'CNH - {x}.md' for x in names]),
            ('detalhado',[f'CNH - {x} - 2023-05-10.md' for x in names])]:
            self.assertEqual(self.titles(docs,mode),expected)

    def test_conflicts(self):
        docs=['CNH\nNome: Ana Reis\nEmissão: 01/01/2020\nEmissão: 02/02/2020',
              'CNH\nNome: Ana Reis','CNH\nNome: Ana Reis\nNome: Maria Luz',
              'CNH\nFiliação: Ana Reis\nFace: Verso','CNH\nNome: ???','CNH\nNome: Ana Reis\nFace: Frente']
        self.assertEqual(self.titles(docs,'detalhado'),['CNH - Ana Reis.md','CNH - Ana Reis (2).md',
            'CNH - 003.md','CNH - Verso.md','CNH - 005.md','CNH - Ana Reis - Frente.md'])

    def test_dates(self):
        docs=['CNH\nNome: Lia Sousa\nEmissão: '+date for date in ('01/02/2020','03/04/2024','31/02/2022')]
        self.assertEqual(self.titles(docs,'detalhado'),['CNH - Lia Sousa - 2020-02-01.md',
            'CNH - Lia Sousa - 2024-04-03.md','CNH - Lia Sousa.md'])

    def test_injection_and_context(self):
        docs=['Rua da Praia, Natal RN','Feliz Nata1\nCom carinho\nLia','Merry Christmass',
              'Texto ambíguo','CNH\nNome: ../Segredo\nFiliação: Lia Reis',
              'CNH\nNome: Rua Bela Vista','Texto\n<details>CNH\nNome: Ana Rosa</details>',
              'CERTIDÃO DE NASCIMENTO\nRegistrado: Davi Rosa\nMãe: Lia Reis']
        self.assertEqual(self.titles(docs,'descritivo'),['IMG_0001.md','Bilhete de Natal.md',
            'Mensagem de Natal.md','IMG_0004.md','CNH - 005.md','CNH - 006.md',
            'IMG_0007.md','Nascimento - Davi Rosa.md'])

    def test_fields(self):
        docs=['Conta de água\nCompetência: 03/2026','IPTU\nExercício: 2025',
              'CERTIFICADO DE REGISTRO E LICENCIAMENTO\nModelo: Teste\nPlaca: ABC1234\nExercício: 2024',
              'Certidão de casamento\nCônjuge 1: Ana Rosa\nCônjuge 2: Leo Rosa',
              'Registro de imóveis\nMatrícula 12345\nMunicípio: Belo Horizonte',
              'Escritura pública de compra e venda\nData do ato: 04/05/2021']
        self.assertEqual(self.titles(docs,'detalhado'),['Conta de água - 2026-03.md','IPTU - 2025.md',
            'CRLV - Teste - 2024.md','Casamento - Ana Rosa e Leo Rosa.md',
            'Matrícula 12345.md','Escritura - Compra e venda - 2021-05-04.md'])

    def test_private(self):
        for name in ['CPF 123.456.789-01','ABZ1234','Rua Nova 42','CON','123456789','..','GPS -1,23','ABC_456']:
            self.assertEqual(n.fallback(name),'Documento')
        self.assertEqual(n.fallback('Ana Silva'),'Documento')
        self.assertEqual(n.fallback('IMG_0001'),'IMG_0001')
        self.assertEqual(self.titles(['## Metadados\nGPS\nCNH\n## Transcrição bruta (auditoria)\nFoto'] ),['IMG_0001.md'])

    def test_collision_after_cut(self):
        docs=['CNH\nNome: Maria Francisca Fernanda Gabriela Cristina Carolina '+x for x in ['Lima','Reis']]
        paths=self.titles(docs,'descritivo')
        self.assertTrue(paths[1].endswith(' (2).md'))
        self.assertTrue(all(len(Path(p).stem)<=50 for p in paths))

    def test_exclusive(self):
        rows=self.rows(['CNH','CNH'])
        (self.root/'cnh - 001.md').write_bytes(b'old')
        plans=n.plan(rows,'discreto')
        self.assertEqual(plans[0].name,'CNH - 001 (2).md')
        plans[0].write_bytes(b'other')
        with self.assertRaises(FileExistsError):
            n.publish(rows,plans)
        self.assertEqual(plans[0].read_bytes(),b'other')

    def test_general_level_labels(self):
        rows=self.rows(['CNH\nNome: Joana Souza','Merry Christmas\nTe amo\nLia'])
        with patch.object(n,'ask',return_value='') as dialog:
            self.assertIsNone(n.preview(rows))
        message,options=dialog.call_args.args
        self.assertEqual(list(n.LEVELS),['discreto','descritivo','detalhado','original'])
        self.assertEqual(options,list(n.LEVELS.values()))
        self.assertIn('dados pessoais',message)
        self.assertNotRegex(' '.join(options).casefold(),r'matrícula|imóvel|lote|cnh|titular')

    def test_preview(self):
        rows=self.rows(['CNH\nNome: Joana Souza'])
        with patch.object(n,'ask',side_effect=[n.LEVELS['discreto'],'Mudar nomenclatura',
                                         n.LEVELS['descritivo'],'Gravar arquivos']) as dialog:
            n.save([rows[0][1]],self.stage)
            self.assertNotIn('Joana Souza',dialog.call_args_list[1].args[0])
            self.assertIn('CNH - Joana Souza.md',dialog.call_args.args[0])
        self.assertTrue((self.root/'CNH - Joana Souza.md').is_file())

    def test_smart(self):
        files=[src for _,src,_ in self.rows(['',''])]
        calls=[]
        def convert(src):
            calls.append(src)
            return '# '+src.name+'\n\nMerry Christmas\nTe amo\nLia\n'
        with patch.object(n,'ask',side_effect=[n.LEVELS['discreto'],'']):
            self.assertEqual(inteligente.run(files,convert,naming=n.preview),(None,0))
        self.assertFalse(list(self.root.glob('Markdown*')))
        calls.clear()
        with patch.object(n,'ask',side_effect=[n.LEVELS['discreto'],'Gravar arquivos']):
            report,failed=inteligente.run(files,convert,naming=n.preview)
        self.assertFalse(failed)
        self.assertEqual(calls,files)
        self.assertEqual(report.name,'00 - Markdown Inteligente - Bilhetes de Natal.md')
        for i,f in enumerate(files,1):
            name=f'{i:02d} - Bilhete de Natal.md'
            self.assertIn(name,report.read_text(encoding='utf8'))
            self.assertIn(f.name,(report.parent/name).read_text(encoding='utf8'))

    def test_single(self):
        src=self.rows([''])[0][1]
        with patch.object(n,'ask') as ui:
            report,_=inteligente.run([src],lambda p:'Texto de teste para arquivo único.',naming=n.preview)
            ui.assert_not_called()
        self.assertEqual(list(report.parent.iterdir()),[report])

    def test_second_page_cancellation(self):
        rows=self.rows(['CNH']*10)
        with patch.object(n,'ask',side_effect=[n.LEVELS['discreto'],'Próxima página','']):
            n.save([r[1] for r in rows],self.stage)
        self.assertFalse(list(self.root.glob('*.md')))

    def test_ambiguous_roles(self):
        self.assertEqual(self.titles([
            'CNH\nNome: Lia Reis\nNome: Bia Reis',
            'CERTIDÃO DE CASAMENTO\nCônjuge 1: Lia Reis',
            'CNH\nNome: Lia Reis\n## Resumo auxiliar para conferência\nNome para conferência',
            '## Página 1\nCNH\nNome: Lia Reis\n## Página 2\nNome: Bia Reis',
        ],'descritivo'),['CNH - 001.md','Casamento - 002.md','CNH - 003.md','CNH - 004.md'])

    def test_windows_save(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('win_launch',Path(__file__).resolve().parents[1]/'windows/launch.py')
        launch=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launch)
        rows=self.rows(['',''])
        old=sys.path[:]
        self.addCleanup(lambda:sys.path.__setitem__(slice(None),old))
        with patch.object(launch,'configure'),patch('privacidade.choose',return_value='sensivel'), \
                patch.object(launch,'convert',return_value='CNH\nNome: Lia Reis') as convert, \
                patch.object(n,'ask',side_effect=[n.LEVELS['discreto'],'Gravar arquivos']), \
                patch.dict(n.os.environ):
            launch.main('save',[str(r[1]) for r in rows])
        self.assertEqual(convert.call_count,2)
        self.assertEqual(sorted(p.name for p in self.root.glob('*.md')),['CNH - 001.md','CNH - 002.md'])

    @unittest.skipUnless(sys.platform=='darwin','Ação do Finder')
    def test_finder_save(self):
        import plistlib
        import subprocess
        root=Path(__file__).resolve().parents[1]
        flow=next((root/'macos/Recursos').glob('Converter*/Contents/document.wflow'))
        script=plistlib.loads(flow.read_bytes())['actions'][0]['action']['ActionParameters']['COMMAND_STRING']
        # Mesma lógica de seleção e gravação, substituindo leitura e diálogo.
        script=script.replace('$HOME/Library/Application Support/Samuel OCR/v4.0-alpha.1','$base')
        script=script.replace('base="$base"','base="$TEST_CORE"').replace('$base/runtime/bin/python',sys.executable)
        import shutil
        for module in (root/'core').glob('*.py'):
            if module.name != 'engine.py':
                shutil.copyfile(module,self.stage/module.name)
        fake=self.stage/'engine.py'
        fake.write_text("import sys,pathlib\npathlib.Path(sys.argv[2]).write_text('Texto de teste')",encoding='utf8')
        rows=self.rows(['',''])
        env=dict(n.os.environ,TEST_CORE=str(self.stage),SAMUELOCR_TESTE_INSTALADOR='1')
        subprocess.run(['zsh','-c',script,'test',*[r[1] for r in rows]],env=env,check=True)
        for _,src,_ in rows:
            self.assertEqual(src.with_suffix('.md').read_text(),'Texto de teste')
