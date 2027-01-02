"""Casos fictícios de composição do título e prévia de várias fontes."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n


def titles(text):
    kind,fields=n.classify(text)
    return [n.describe(kind,fields,l) for l in list(n.LEVELS)[:3]]


class Heading(unittest.TestCase):
    def test_form(self):
        for term in ('com','sem'):
            doc=f'Código\nAUTORIZAÇÃO DE USO {term.upper()}\nLOGO AQUI GARANTIA DO PRODUTO\nPRODUTOS DE TESTE\nNome:'
            self.assertEqual(titles(doc),['Autorização','Autorização de uso','Autorização de uso '+term+' garantia'])

    def test_qualifiers(self):
        for label in ('provisório','definitivo','não exclusivo','exclusivo'):
            self.assertEqual(titles('TERMO DE USO\n'+label.upper())[2],'Termo de uso '+label)
        self.assertEqual(titles('Licença de uso sem\nLOGOTIPO AQUI garantia')[2],'Licença de uso sem garantia')

    def test_boundary(self):
        for row in ('Nome: Ana','## Página 2\nGarantia','CPF: 000','Data: 10/01/2027'):
            self.assertEqual(titles('Autorização de venda com\n'+row)[2],'Autorização de venda')

    def test_preserve_specialized(self):
        self.assertEqual(titles('Termo de entrega\nEmissão: 14/06/2025\nCom apoio técnico.')[2],
                         'Termo de entrega - 2025-06-14')


class Batch(unittest.TestCase):
    def test_preview(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            files=[root/'1.txt',root/'2.txt']
            for src,term in zip(files,['SEM','COM']):
                src.write_text('AUTORIZAÇÃO DE USO '+term+'\nLOGO AQUI GARANTIA',encoding='utf8')
            def convert(path):
                return path.read_text(encoding='utf8')
            for level,expected in [('discreto','Markdown Inteligente - Autorizações'),
                                   ('descritivo','Autorizações de uso - 2 documentos'),
                                   ('detalhado','Autorizações de uso - Com e sem garantia')]:
                with patch.object(n,'ask',side_effect=[n.LEVELS[level],'Gravar arquivos']) as ask:
                    report,failed=inteligente.run(files,convert,naming=n.preview)
                self.assertFalse(failed)
                self.assertIn(report.name,ask.call_args.args[0])
                self.assertEqual(report.name,'00 - '+expected+'.md')
                self.assertTrue(report.parent.name.startswith('Markdown Inteligente - '))
                self.assertEqual(len(list(report.parent.glob('*.md'))),3)
            with patch.object(n,'ask',side_effect=[n.LEVELS['detalhado'],'']):
                self.assertEqual(inteligente.run(files,convert,naming=n.preview),(None,0))
            self.assertEqual(len(list(root.glob('Markdown*'))),3)

    def test_no_false_contrast(self):
        a=('Termo','Termo de uso','Termo de uso sem garantia')
        b=('Termo','Termo de uso','Termo de uso com prazo')
        for items in ([a,a],[a,b],[a,('Manual','Manual','Manual')]):
            self.assertNotIn('Com e sem',n.consolidated(items,'detalhado'))
        self.assertEqual(n.consolidated([a,('','','')],'detalhado'),'00 - Documentos diversos - 2 arquivos.md')
