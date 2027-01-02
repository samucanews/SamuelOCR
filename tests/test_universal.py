"""Amostras fictícias sem tabelas de tipos ou palavras específicas no motor."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n


def names(doc):
    kind,fields=n.classify(doc)
    return [n.describe(kind,fields,l) for l in list(n.LEVELS)[:3]]


class Universal(unittest.TestCase):
    def test_open_vocabulary(self):
        for topic in ('cerâmica raku','jardinagem vertical','acústica submarina','trilhas noturnas'):
            title='Encontro de '+topic
            result=names(title+'\nEmpresa: Lua Azul\nData: 05/03/2027')
            self.assertEqual(result[:2],['Encontro',title+' - Lua Azul'])
            self.assertTrue(result[2].casefold().endswith(topic+' - lua azul - 2027-03-05'))
            self.assertLessEqual(len(result[2]),50)

    def test_plain_heading(self):
        self.assertEqual(names('Biodiversidade marinha\nA biodiversidade inclui várias espécies de corais.')[1],
                         'Biodiversidade marinha')

    def test_keywords(self):
        self.assertEqual(names('A exposição sobre aves migratórias foi inaugurada.\n'
                               'As aves migratórias voltam no verão.')[0],'Aves migratórias')
        self.assertEqual(names('Receita de bolo de cenoura\nTempo de preparo: 40 minutos')[2],
                         'Receita de bolo de cenoura - 40 minutos')

    def test_roles(self):
        self.assertEqual(names('Contrato de locação\nLocatário: João Silva\nData: 11/12/2026')[2],
                         'Contrato de locação - João Silva - 2026-12-11')
        self.assertIn('Validade 2030',names('CNH\nNome: João Silva\nValidade: 01/02/2030')[2])
        self.assertIn('Ana Cruz',names('Comprovante de Pix\nFavorecido: Ana Cruz\nData: 10/03/2026')[2])
        self.assertIn('00123',names('Festival de inverno\nCódigo: 00123')[2])

    def test_uncertainty(self):
        for extra in ('Nome: Joana\nNome: Ana','Data: 30/02/2026','Endereço: ../Casa','Nome: AUX',
                      'Nome: fora|pasta','Nome: A\\B','GPS: 20.000, 4.000','Nome: fora\u202eabc'):
            self.assertEqual(names('Festival de inverno\n'+extra)[2],'Festival de inverno')
        self.assertFalse(names('## Metadados do arquivo\nTítulo: Local secreto\n'
                               '## Transcrição bruta (auditoria)\n???')[0])

    def test_markdown(self):
        with tempfile.TemporaryDirectory() as root:
            src=Path(root)/'001.txt'
            text='Oficina de vitrais\nAutor: Ana Cruz\nData: 10/03/2026'
            src.write_text(text)
            stage=Path(root)/'stage.md'
            stage.write_text(text)
            for level,title in zip(n.LEVELS,names(text)):
                self.assertEqual(n.plan([(1,src,stage)],level)[0].name,title+'.md')
                report,failed=inteligente.run([src],lambda p:p.read_text(),
                    naming=lambda rows,tmp:n.plan(rows,level,tmp))
                self.assertFalse(failed)
                self.assertEqual(report.name,'00 - '+title+'.md')
            self.assertEqual(src.read_text(),text)
