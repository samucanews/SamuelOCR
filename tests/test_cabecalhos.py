"""Títulos sintéticos sem dependência de OCR, rede ou do nome de origem."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import nomenclatura as n


def names(text):
    kind,fields=n.classify(text)
    return [n.describe(kind,fields,level) for level in ('discreto','descritivo','detalhado')]


class Headings(unittest.TestCase):
    def test_qualification_and_citations(self):
        text=('## Página 1\nINSTITUIÇÃO MODELO\nCONTRATO PARTICULAR DE PRESTAÇÃO DE\n'
              'SERVIÇOS DE MANUTENÇÃO\nA pessoa portadora da carteira de identidade '
              'menciona a escritura pública e o IPTU.\n## Página 2\n'
              'Consta a matrícula no registro de imóveis. Lei de 11 de janeiro de 1999.\n'
              'Vila Azul/SP, 3 de abril de 2021.')
        self.assertEqual(names(text)[0:2],['Contrato','Contrato de prestação de serviços de manutenção'])
        self.assertLessEqual(len(names(text)[2]),50)

    def test_another_subject_and_stamp(self):
        text=('## Página 1\nTERMO DE RESPONSABILIDADE\n'
              'CARTEIRA DE IDENTIDADE\nNome: Pessoa Teste\nLei de 1 de março de 1995\n'
              '## Página 2\nVila Azul/MG, 2 de junho de 2024.')
        self.assertEqual(names(text),['Termo','Termo de responsabilidade',
                                      'Termo de responsabilidade - 2024-06-02'])
        self.assertEqual(names(text+'\nEmissão: 11/03/2021')[2],names(text)[1])
        self.assertEqual(names(text.replace('2 de junho','31 de junho'))[2],names(text)[1])

    def test_new_topics_and_root(self):
        self.assertEqual(names('CALIBRAÇÃO DE EQUIPAMENTOS\nA calibração de equipamentos foi realizada.')[1],
                         'Calibração de equipamentos')
        self.assertEqual(names('Projeto de reflorestamento\nO reflorestamento de áreas públicas exige planejamento.')[1],
                         'Projeto de reflorestamento')
        self.assertEqual(names('Relatório de inspeção\nEmissão: 11/02/2024')[2],
                         'Relatório de inspeção - 2024-02-11')

    def test_personal_documents(self):
        self.assertEqual(names('CARTEIRA DE IDENTIDADE\nNome: Ana Reis')[0],'RG')
        self.assertEqual(names('CNH\nNome: Ana Reis')[0],'CNH')
        self.assertEqual(names('Certidão de nascimento\nRegistrado: Ana Reis')[0],'Nascimento')
        self.assertNotEqual(names('A pessoa portadora da carteira de identidade assinou.')[0],'RG')

    def test_untrusted_text(self):
        text=('CONTRATO DE LOCAÇÃO - PESSOA PRIVADA\n'
              '<details>TERMO DE VISTORIA\nEmissão: 01/01/2005</details>\n'
              '## Resumo auxiliar para conferência\nEmissão: 01/01/2008')
        self.assertEqual(names(text)[2],'Contrato de locação')
        self.assertEqual('Declaração de Pessoa Privada',names('Declaração de Pessoa Privada\nNome: Pessoa Privada')[1])
        self.assertNotIn('Silva',names('CONTRATO DE LOCAÇÃO ANA SILVA\nCPF: 12345')[2])

    def test_second_document(self):
        for other in ('ANEXO I','TERMO DE ENTREGA'):
            text=f'## Página 1\nPLANO DE ATIVIDADES\n## Página 2\n{other}\nCidade, 3 de maio de 2020.'
            self.assertEqual(names(text)[2],'Plano de atividades')

    def test_layout(self):
        self.assertEqual(names('LOGO\n# Laudo técnico de vistoria\nCPF\nCadastro de pessoas físicas')[1],
                         'Laudo técnico de vistoria')
        self.assertEqual(names('PROJETO DE\nREFORMA\nA reforma prevista no projeto.')[1],'Projeto de reforma')

    def test_combinations_without_specific_templates(self):
        for kind in ('Programa','Estudo','Relatório','Plano','Manual','Projeto'):
            for topic in ('inspeção ambiental','manutenção preventiva','gestão de riscos',
                          'proteção de dados','controle de qualidade'):
                with self.subTest(kind=kind,topic=topic):
                    title=f'{kind} de {topic}'
                    body=(f'## Página 1\nInstituição fictícia\n{title.upper()}\n'
                          f'O documento trata de {topic}. A parte apresentou a carteira de identidade.\n'
                          '## Página 2\nA escritura pública menciona a matrícula no registro de imóveis.')
                    self.assertEqual(names(body)[:2],[kind,title])

    def test_competing_titles(self):
        text='INSTITUIÇÃO\n# PLANO DE MANUTENÇÃO\nINFORMAÇÕES\nPROTOCOLO DE REGISTRO'
        self.assertEqual(names(text)[1],'Plano de manutenção')
