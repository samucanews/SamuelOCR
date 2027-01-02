"""Capas fictícias, com dados repetidos e conflitantes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import nomenclatura as n


def names(text):
    kind,fields = n.classify(text)
    return [n.describe(kind,fields,level) for level in ('discreto','descritivo','detalhado')]


class Covers(unittest.TestCase):
    def test_opening(self):
        text = ('## Página 1\nGuia de instalação\nNebula XT-007\n'
                '## Página 2\nNebula XT-007\nSensor de pressão\n'
                'O sensor de pressão requer manutenção.\n'
                '## Página 3\nTermo de garantia\nEmissão: 04/03/2025')
        self.assertEqual(names(text),['Guia','Guia de instalação - Nebula XT-007',
                                      'Guia - Nebula XT-007 - Sensor de pressão'])

    def test_dates(self):
        text = 'Manual do usuário\nModelo: AB 001\nO AB 001 tem garantia.\nEdição: 10/02/2024'
        self.assertIn('2024-02-10',names(text)[2])
        for extra in ('\nRevisão: 11/02/2024','\n## Página 3\nTermo de garantia'):
            self.assertNotIn('2024',names(text+extra)[2])
        self.assertNotIn('2024',names(text.replace('10/02','31/02'))[2])

    def test_unsafe_or_unconfirmed(self):
        for code in ('ABC1234','Maria MG 1234','PIN 1234','CPF 123','RG-456','Ana Silva','ana@example.org','XY 123456789'):
            self.assertNotIn(code,names(f'Manual do usuário\n{code}\n{code}')[2])
        for extra in ('','\nXX 021\nXX 022','\n## Página 3\nXX 022'):
            self.assertNotIn('022',names('Manual do usuário\nXX 022'+extra)[2])

    def test_other_topics(self):
        for heading in ('Relatório técnico','Projeto de instalação','Estudo de impacto'):
            text = heading+'\nControle de qualidade\nO controle de qualidade é essencial.'
            self.assertEqual(names(text)[2],heading+' - Controle de qualidade')

    def test_public_cover(self):
        text = '## Página 1\nAgenda de treinamento\nPublicação: 07/04/2025\n## Página 2\nTexto'
        self.assertEqual(names(text),['Agenda','Agenda de treinamento','Agenda de treinamento - 2025-04-07'])
        self.assertEqual(names(text.replace('treinamento','Maria'))[2],'Agenda de Maria - 2025-04-07')
