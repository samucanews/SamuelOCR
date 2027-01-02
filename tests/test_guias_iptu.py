"""TA-016. Valores sintéticos, sem consulta cadastral ou validação de DV."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import guias_iptu as g
import inteligente
import nomenclatura as n


def sample(number='10.555.002',unit='035',index='000123 004 001-2',year='2024'):
    code=g.compact(index)
    return (f'## Conferência de índice cadastral\n\n  - Para copiar após conferência — `{code}`\n\n'
            '## Transcrição bruta (auditoria)\n## Página 1\n'
            f'IPTU / {year}\nIdentificador: {code} 12/01/2024\n'
            f'Endereço: RUA DA ESTAÇÃO, 51 - SALA {unit} - CENTRO Data de vencimento\n'
            'Índice Cadastral Lançamento Número da Guia\n'
            f'{index} 987.009.775 {number}\nTipo do Imóvel: SALA\n')


def title(text,level='detalhado'):
    return n.describe(*n.classify(text),level)


class Guides(unittest.TestCase):
    def test_columns(self):
        self.assertEqual(title(sample(),'discreto'),'IPTU')
        self.assertEqual(title(sample(),'descritivo'),'IPTU 000123 004 001-2')
        self.assertEqual(title(sample()),'IPTU 2024 - 000123 004 001-2 - Rua Da Estação, 51 - Sala 035')
        self.assertEqual(title('IPTU\nGuia | Exercício | Inscrição Imobiliária\n002222 | 2023 | 004-111A'),
                         'IPTU 2023 - 004-111A')
        self.assertEqual(title('IPTU\nCadastro imobiliário Guia\n001234 000099'),
                         'IPTU 001234')
        self.assertEqual(title('IPTU\nLançamento Índice Cadastral Guia\n000222 001234 999990'),
                         'IPTU 001234')

    def test_uncertain(self):
        for text in [sample().replace('001-2','001-8'),sample()+'Inscrição cadastral: 555666\n',
                     sample().replace('Identificador: 000','Identificador: 222'),
                     sample().replace('## Transcrição','Somente em leitura complementar.\n## Transcrição')]:
            self.assertEqual(title(text),'IPTU')
            self.assertTrue(n.classify(text)[1].issue)
        self.assertNotIn('2024',title(sample()+'Exercício: 2022'))
        self.assertEqual(title('IPTU\nLançamento Número da Guia\n999999 888888'),'IPTU')
        self.assertEqual(title('IPTU\nÍndice cadastral Lançamento Guia\n999999 888888'),'IPTU')

    def test_address(self):
        for raw in [sample().replace('Endereço:', 'Endereço de correspondência:'),
                    sample().replace('Tipo do Imóvel: SALA','Tipo do Imóvel: LOJA'),
                    sample()+'Endereço: Rua Outra, 100 - Sala 002',
                    sample()+'## Página 2\nOutra via']:
            self.assertNotIn('Estação',title(raw))

    def test_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            paths=[root/f'{j}.txt' for j in range(3)]
            docs=[sample(),sample('10.555.003'),sample('10.555.004','036','000123 004 002-3')]
            for p,doc in zip(paths,docs):
                p.write_text(doc,encoding='utf8')
            convert=Mock(side_effect=lambda p:p.read_text(encoding='utf8'))
            with patch.object(n,'ask',side_effect=[n.LEVELS['descritivo'],'Mudar nomenclatura',
                             n.LEVELS['detalhado'],'Gravar arquivos']),patch.object(g,'read',wraps=g.read) as read:
                report,failed=inteligente.run(paths,convert,naming=n.preview)
            self.assertEqual((failed,convert.call_count,read.call_count),(0,3,3))
            self.assertEqual(report.name,'00 - IPTU 2024 - Rua Da Estação, 51 - 3 guias.md')
            self.assertIn(report.stem[5:],report.parent.name)
            files=sorted(report.parent.glob('*.md'))[1:]
            for file,suffix in zip(files,['Guia 10.555.002.md','Guia 10.555.003.md','Sala 036.md']):
                self.assertTrue(file.name.endswith(suffix))
                self.assertIn(file.name,report.read_text(encoding='utf8'))

    def test_single(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'x.txt'
            path.write_text(sample(),encoding='utf8')
            report,errors=inteligente.run([path],lambda p:p.read_text(encoding='utf8'),
                naming=lambda rows,tmp:n.plan(rows,'detalhado',tmp))
            self.assertFalse(errors)
            self.assertEqual(report.stem,'00 - '+title(sample()))
            self.assertIn(title(sample()),report.parent.name)

    def test_shared_context(self):
        guides=[n.classify(sample())[1],n.classify(sample(year='2023').replace('ESTAÇÃO','VILA'))[1]]
        self.assertEqual(g.consolidated(guides,'detalhado'),'00 - IPTU - 2 guias.md')
