import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'core'))
import registro_civil as civil
import cruzamento
import inteligente

PAPER = 'Certidão de casamento\nLivro B 12 folha 3 termo 5\n'
ID = ('CNPJ','11222333000181')


class Offices(unittest.TestCase):
    def test_ordinais(self):
        text = 'Primeiro Subdistrito de Belo Horizonte\nCartório do 1° Subdistrito de Belo Horizonte\nOri RTÓRIO DO 1ª SUBDISTRITO DE BELO HORIZONTE'
        self.assertEqual(civil.offices(text),(['1º SUBDISTRITO DE BELO HORIZONTE'],False))
        self.assertTrue(civil.offices(text.splitlines()[-1])[1])

    def test_cidades_distintas(self):
        index = cruzamento.Index()
        for i,city in enumerate(('Sabará','Belo Horizonte'),1):
            index.add((i,'1'),PAPER+'1º Subdistrito de '+city,'',set(),set())
        self.assertEqual(len(index.groups),2)

    def test_contato(self):
        email='nome+teste@exemplo.com.br'
        body=PAPER+'Primeiro Subdistrito de Sabará\nRegistro Civil do\nPrimeiro Subdistrito\nCNPJ: 11.222.333/0001-81\nE-mail: '+email+' Nacional'
        ids,attrs,_=inteligente.evidence(body,'')
        self.assertIn(('E-MAIL',email),attrs)
        index=cruzamento.Index()
        index.add((1,'1'),body,'',{ID},attrs)
        result=index.finish()
        self.assertFalse(result['Dados por empresa'])
        self.assertIn('CNPJ da serventia',' '.join(result['Registros civis']))

    def test_empresa(self):
        body=PAPER+'1º Subdistrito de Sabará\nEmpresa Exemplo Ltda\nCNPJ: 11.222.333/0001-81\nE-mail: teste@exemplo.com'
        index=cruzamento.Index()
        index.add((1,'1'),body,'',{ID},set())
        result=index.finish()
        self.assertTrue(result['Dados por empresa'])
        self.assertFalse(any('serventia' in row for row in result['Registros civis']))

    def test_inicial(self):
        body='Ana Sousa\nNascimento: 2000\nFiliação\nJoão Castro\nMaria Silva I/'
        self.assertIn('Maria Silva I',' '.join(civil.marriage(body)))
        self.assertNotIn('Maria Silva I',' '.join(civil.marriage(body+'\nMaria Silva//')))


if __name__=='__main__':
    unittest.main()
