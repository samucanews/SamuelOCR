"""Casos fictícios de fichas em colunas e remissões imperfeitas."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import nomenclatura as n


def title(text, level='detalhado'):
    return n.describe(*n.classify(text),level)


class Fichas(unittest.TestCase):
    sheet=('Registro de Imóveis\nMatrícula Registro Anterior\nLivro nº 2\n'
           '01234 Registro Geral Mat. 99300\nCURITIBA - PARANÁ\n'
           'Imóvel constituído pelo aptº 12, na rua do Sol, nº 77, Bairro Alto, n/capital,\n'
           'Proprietário com sede na Rua da Lua, 11.\nAV.1-01234\nR-2-01234\n')
    deed=('## Página 1\nEscritura pública de venda\nCarteira de Identidade\n'
          'Imóvel matriculado sob o nº 01234 no cartório.\n## Página 3\n'
          'Registro de Imóveis\nMatrícula Livro Nº 2 Registro Anterior\n'
          'Registro Geral Vide abaixo\n01234 Registro de Imóveis\n'
          'Imóvel\nconstituído pela fração ideal, confrontações da planta respectiva, '
          'que corresponderá ao Apto. de Cobertura 21, do Edifício Azul (em construção), '
          'na Rua Central, 42, com área de 30m2.\nAV.1-01234\n'
          'Índice cadastral do\nimóvel: 01020\n')
    table=('Registro de Imóveis\nImóvel Registro anterior\nBairro Novo Índice\n'
           '01.234 Lote 01 Quadra 09\nCaracterísticas\n'
           'Lote 01 do quarteirão 03 da Vila Velha, atual quarteirão 09 do Bairro Novo, '
           'com área de 100m2.\nMatrícula 01.234 Livro 2\nAV-1-01.234\n')
    ref=('Registro de Imóveis\nMatrícula 01.234 Livro 2\n'
         'Imóvel: Apartamento 42, Rua Central, 10, área 33m2.\nProprietário Exemplo\n'
         'Matrícula 01.234, referente ao imóHI situado na Rua Central, 10 I Apto. 42, '
         'nesta cidade de Vila Azul/SP.')

    def test_columns(self):
        self.assertEqual(title(self.sheet),'Matrícula 01.234 - Rua do Sol, 77 - Apto 12 - Alto - Curitiba PR')
        self.assertEqual(title(self.sheet,'discreto'),'Matrícula')
        self.assertNotIn('Curitiba',title(self.sheet.replace('PARANÁ','SP')))
        self.assertEqual(title(self.sheet.replace('R-2-01234','R-2-99300')),'Matrícula')
        self.assertEqual(title(self.sheet.split('AV.')[0]),'Matrícula')

    def test_protocol(self):
        text=('Registro de Imóveis\nMatrícula 12345 P.000567 Data 03/02/2001\n'
              'Imóvel: Lote 08, da quadra 07, bairro Verde, do Bairro VERDE, área 30m2.\nR-2-12.345')
        self.assertEqual(title(text),'Matrícula 12.345 - Lote 08 - Quadra 07 - Verde')
        self.assertEqual(title(text.replace('R-2-12.345','R-2-567')),'Matrícula')

    def test_table(self):
        self.assertEqual(title(self.table),'Matrícula 01.234 - Lote 01 - Quadra 09 - Novo')
        self.assertEqual(title(self.table.replace('Quadra 09','Quadra 03')),'Matrícula 01.234')
        self.assertEqual(title(self.table.replace('Lote 01 Quadra','Lote 04 Quadra')),'Matrícula 01.234')

    def test_mixed(self):
        self.assertEqual(title(self.deed,'discreto'),n.MIXED)
        self.assertEqual(title(self.deed,'descritivo'),n.MIXED+' 01.234')
        self.assertEqual(title(self.deed),n.MIXED+' 01.234 - Rua Central, 42 - Cobertura 21 - Azul')
        self.assertNotEqual(title(self.deed.split('## Página 3')[0]),n.MIXED)
        self.assertEqual(title(self.deed.replace('01234 no','98765 no')),n.MIXED)
        self.assertTrue(n.warning(n.MIXED,'detalhado',n.MIXED))

    def test_reference(self):
        self.assertTrue(title(self.ref).endswith('Vila Azul SP'))
        for bad in ('10 I Apto. 22','19 I Apto. 42'):
            self.assertNotIn('Vila Azul',title(self.ref.replace('10 I Apto. 42',bad)))
        self.assertNotIn('Vila Azul',title(self.ref.replace('01.234, referente','02.345, referente')))
        self.assertEqual(title(self.ref.replace('Proprietário','<details>'+'a'*68000+'</details>Proprietário')),title(self.ref))
