"""Casos fictícios de proprietários, empresas e transferências."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import forms
import inteligente
import review
import veiculos
import vinculos_veiculares as links

CPF = '123.456.789-09'
OTHER = '529.982.247-25'
CNPJ = '11.222.333/0001-81'
DOC = 'CRLV-e\nRENAVAM 01234567897\nPLACA EXERCÍCIO\nXYZ0123 2025\n'
SALE = 'ATPV-e\nPLACA XYZ0123\nRENAVAM 01234567897\n'
OWNER = 'NOME\nANA TESTE LIMA\nCPF / CNPJ\n'+CPF


def batch(*documents):
    with tempfile.TemporaryDirectory() as tmp:
        files=[]
        for i,body in enumerate(documents,1):
            path = Path(tmp)/f'{i}.md'
            path.write_text(review.render('teste','## Página 2\n'+body,[]),encoding='utf8')
            files.append((i,path))
        return inteligente.analyze(files)


class VehicleLinks(unittest.TestCase):
    def test_transfer(self):
        sale = SALE+'VENDEDOR: ANA TESTE LIMA\nCPF: '+CPF+'\nCOMPRADOR: OFICINA LIMA LTDA\nCNPJ: '+CNPJ
        result = batch(DOC+OWNER,sale)
        profiles=result[5]
        people='\n'.join(profiles['Dados por pessoa'])
        self.assertIn('### ANA TESTE LIMA',people)
        self.assertEqual(people.count('### '),1)
        self.assertIn('Vendedor',people)
        self.assertIn('Proprietário indicado',people)
        self.assertIn('Comprador',str(profiles['Dados por empresa']))
        self.assertNotIn('Comprador',people)
        self.assertNotIn(links.SURNAMES,profiles)
        self.assertIn('Arquivo 02, página 2',str(profiles[links.SECTION]))
        self.assertNotIn('Veículos e papéis',str(result[2]))

    def test_names_and_particles(self):
        docs = [DOC+OWNER,DOC+'NOME\nBIA DE TESTE LIMA\nCPF: '+OTHER,
                DOC+'NOME\nJOÃO LIMA SANTOS\nCPF: 000.000.000-00']
        profiles=batch(*docs)[5]
        rows='\n'.join(profiles[links.SURNAMES])
        self.assertIn('- TESTE LIMA —',rows)
        self.assertIn('- LIMA —',rows)
        self.assertNotIn('- DE —',rows)
        self.assertEqual(str(profiles['Dados por pessoa']).count('### '),2)
        self.assertIn('CPF a conferir',str(profiles[links.SECTION]))

    def test_same_name_distinct_people(self):
        profiles=batch(DOC+OWNER,DOC+OWNER.replace(CPF,OTHER))[5]
        self.assertEqual(str(profiles['Dados por pessoa']).count('### ANA TESTE LIMA · CPF'),2)
        self.assertNotIn(links.SURNAMES,profiles)

    def test_repeated_person(self):
        other = DOC.replace('XYZ0123','ABC0111').replace('01234567897','01234567898')
        result=batch(DOC+OWNER,other+OWNER)
        rows=str(result[5]['Dados por pessoa'])
        self.assertEqual(rows.count('### '),1)
        self.assertIn('ABC-0111',rows)
        self.assertIn('XYZ-0123',rows)
        self.assertNotIn('Veículos e papéis',str(result[2]))

    def test_conflicting_chassis(self):
        a=DOC+OWNER+'\nCHASSI 0AB12345ZMA000123'
        b=a.replace('000123','000124')
        self.assertIn('divergência de Chassi',str(batch(a,b)[2]))

    def test_previous_and_insurer(self):
        raw = DOC+OWNER.replace('LIMA','LIMA  PARA MAIS INFORMAÇÕES, LEIA O VERSO')
        raw += '\nNOME ANTERIOR\nCARRO EXEMPLO LTDA\nSEGURO DPVAT\nCNPJ: '+CNPJ
        profiles=batch(raw)[5]
        rows=str(profiles[links.SECTION])
        self.assertIn('Proprietário anterior · CARRO EXEMPLO LTDA',rows)
        self.assertNotIn('INFORMAÇÕES',rows)
        self.assertNotIn(CNPJ,rows)
        self.assertNotIn('CARRO EXEMPLO',str(profiles['Dados por empresa']))

    def test_ambiguous(self):
        raw = DOC+OWNER+forms.fold('CPF: 52998224725','Recorte veicular · CPF · Teste')
        result=batch(raw)
        self.assertNotIn('ANA TESTE',str(result[5]['Dados por pessoa']))
        self.assertIn('CPF divergente',str(result[5][links.SECTION]))
        self.assertFalse(links.report('Recado\n'+OWNER))
        self.assertFalse(links.report('## Página 1\n'+DOC+'## Página 2\n'+OWNER))
        raw=DOC+OWNER+'\nCPF: '+OTHER
        self.assertIn('vários identificadores',links.report(raw))

    def test_unknown_order(self):
        self.assertFalse(links.report(SALE+'VENDEDOR COMPRADOR\nANA TESTE LIMA\nCPF: '+CPF))
        self.assertFalse(links.report(SALE+'ASSINATURA DO VENDEDOR\nANA TESTE LIMA\nASSINATURA DO COMPRADOR'))
