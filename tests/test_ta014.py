"""Combinações fictícias de assunto, objeto e fecho."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import nomenclatura as n


def names(text):
    kind,fields=n.classify(text)
    return [n.describe(kind,fields,level) for level in ('discreto','descritivo','detalhado')]


TITLE='Contrato por instrumento particular de promessa de\ncompra e venda'
PROPERTY=('Edifício Vila Azul, situado em local fictício\n'
          'Pessoa residente no apartamento 339 do Edifício Vila Azul.\n'
          'Objeto: Apartamento n.º 007 do Edifício Vila Azul.')
END='Vila Azul, 13 de março de 2020.\n## Página 3\nCOMPRADOR\nTESTEMUNHAS:\nCPF:'
DOC=TITLE+'\n'+PROPERTY+'\n## Página 2\n'+END


class Composition(unittest.TestCase):
    def test_long(self):
        result=names(DOC)
        self.assertEqual(result,['Contrato','Contrato de promessa de compra e venda',
                                 'Promessa de compra e venda - Vila Azul - Apto 007'])
        again=n.fit(result[2],50,2)
        self.assertLessEqual(len(again),50)
        self.assertTrue(again.endswith('Apto 007 (2)'))

    def test_gap(self):
        for noun in ('PLANO','RELATÓRIO','PROGRAMA','TERMO'):
            for prefix in ('EM DOCUMENTO PRIVADO','EXPERIMENTAL INTERSETORIAL','MEDIANTE INSTRUMENTO PÚBLICO'):
                text=f'{noun} {prefix} DE GESTÃO DE RISCOS\nO documento trata da gestão de riscos.'
                self.assertEqual(names(text)[1],noun.capitalize()+' de gestão de riscos')

    def test_signature(self):
        base='TERMO DE ENTREGA\n## Página 2\n'
        self.assertEqual(names(base+END)[2],'Termo de entrega - 2020-03-13')
        self.assertEqual(names(base+END+'\n## Página 4\nASSINATURAS\nCPF:')[2],
                         'Termo de entrega - 2020-03-13')
        for tail in ('ANEXO I','CLÁUSULA FINAL','Emissão: 01/01/2021','Cidade, 1 de maio de 2020.'):
            self.assertEqual(names(base+END+'\n'+tail)[2],'Termo de entrega')
        self.assertEqual(names(base+END.split('COMPRADOR')[0]+'continuação do texto')[2],'Termo de entrega')

    def test_uncertain_object(self):
        for doc in (DOC.replace('Objeto:','Domicílio:'),DOC.replace('Vila Azul, situado','Lago Azul, situado'),
                    DOC.replace('007 do','007 e Sala 09 do'),DOC+'\nANEXO I',
                    DOC+'\nOutro objeto: Apartamento 002 do Edifício Vila Azul.',
                    DOC.replace('Edifício Vila Azul, situado','Pessoa, situada')):
            self.assertNotIn('Apto',names(doc)[2])
            self.assertNotIn('339',names(doc)[2])

    def test_different_unit(self):
        doc=DOC.replace('Apartamento n.º 007','Sala 38B').replace('Edifício','Condomínio')
        self.assertTrue(names(doc)[2].endswith('Vila Azul - Sala 38B'))

    def test_other_object(self):
        text='PROPOSTA COMERCIAL\nServiço: Manutenção preventiva\nA manutenção preventiva será mensal.'
        self.assertEqual(names(text)[2],'Proposta comercial - Manutenção preventiva')
        for alt in (text.split('\nA ')[0],text+'\nObjeto: Reforma',
                    text.replace('Manutenção preventiva','Ana Reis')):
            self.assertEqual(names(alt)[2],'Proposta comercial')

    def test_no_free_text(self):
        self.assertNotIn('Privado',names('PLANO ESPECIAL DE ATIVIDADES - CPF PRIVADO')[1])
        self.assertNotIn('Privada',names('PLANO DE ATIVIDADES\nObjeto: Pessoa Privada\nPessoa Privada')[2])
