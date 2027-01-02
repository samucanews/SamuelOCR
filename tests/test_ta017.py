"""TA-017. Casos fictícios de lotes mistos e evidências alternativas."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import cnm
import guias_iptu
import nomenclatura as n


class TestMixed(unittest.TestCase):
    def test_footer(self):
        raw=('CERTIDÃO\nLivro: 54-A\nFolhas: 09\nESCRITURA de permuta\n'
             'Emolumentos e fiscalização\n<details>OCR\nESCRITURA PÚBLICA DE PERMUTA\n</details>')
        kind,fields=n.classify(raw)
        self.assertEqual(kind,'Certidão de Escritura')
        self.assertEqual(fields.detailed,'Certidão de Escritura de Permuta - Livro 54-A - Folha 09')
        self.assertEqual(n.classify('Emolumentos e fiscalização')[0],'Emolumentos e taxas')
        self.assertNotIn('Permuta',n.classify(raw.replace('de permuta','de cessão'))[1].detailed)

    def test_extra_columns(self):
        raw=('IPTU / 2022\nNúmero da Guia Índice Cadastral Número do Lançamento Data Vencimento\n'
             '005566 000111 002 003-4 887799 01/01/2023')
        guide=guias_iptu.read(raw)
        self.assertEqual((guide.number,guide.index,guide.year),('005566','000111 002 003-4','2022'))
        self.assertFalse(guias_iptu.read(raw.replace('887799 ','')).index)

    def test_unknown_column(self):
        raw='IPTU\nGuia | Distrito | Índice Cadastral | Parcela\n000099 | Norte | 001234 | 7'
        self.assertEqual(guias_iptu.read(raw).index,'001234')
        self.assertFalse(guias_iptu.read(raw.replace('Norte | ','')).index)

    def test_alternative(self):
        head=('## Código Nacional de Matrícula (CNM)\n'
              'Página 1 — Matrícula 12.345 no cabeçalho e 0012345 no CNM. Leitura alternativa de Vision compatível.')
        code='11111120012345'
        desc='Casa nº 321 da rua Modelo, demais dados'
        raw='## Página 1\nCNM '+code+cnm.dv(code)+'\n'+desc+'\n'
        original=raw+'<details>\n'+desc+'\n</details>'
        fields=n.alternate_sheet(head,raw,original)
        self.assertEqual(fields.detailed,'Matrícula 12.345 - Rua Modelo, 321')
        self.assertEqual(n.alternate_sheet(head,raw,raw).detailed,'Matrícula 12.345')
        for other in (head.replace('12.345','12.346'),head.replace('Página 1','Página 2'),head+' divergência'):
            self.assertIsNone(n.alternate_sheet(other,raw,original))
        self.assertIsNone(n.alternate_sheet(head,raw,original+'\nCNM 222222.2.0012345-11'))

    def test_group(self):
        items=[(k,'','') for k in ('Certidão de Escritura','IPTU','Matrícula','Matrícula')]
        self.assertEqual(n.consolidated(items,'detalhado'),
                         '00 - Certidão de Escritura, IPTU e Matrículas - 4 arquivos.md')
        self.assertIn('Documentos diversos',n.consolidated(items+[('','','')],'detalhado'))

    def test_missing_and_conflicting_columns(self):
        row='Índice Cadastral  Região  Guia  Data de Vencimento\n'
        self.assertFalse(guias_iptu.read(row+'000012  Leste  554433  sem data').index)
        self.assertFalse(guias_iptu.read(row+'000012  Leste  554433  05/02/2028',
                         '## Conferência de índice cadastral\nPara copiar após conferência — `000013`').index)

    def test_reuse_with_alert(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            stage=root/'stage.txt'
            stage.write_text('Teste',encoding='utf8')
            rows=[(1,root/'a.pdf',stage),(2,root/'b.pdf',stage)]
            cache={}
            titles=n.AlternativeSheet('Matrícula 123','Matrícula 123 - Rua Modelo, 10')
            with patch.object(n,'classify',return_value=('Matrícula',titles)) as classify:
                for level in ('discreto','descritivo','detalhado'):
                    warnings={}
                    targets=n.plan(rows,level,guide_cache=cache,warnings=warnings)
                    self.assertNotEqual(*targets)
                    self.assertEqual('leitura alternativa' in warnings[1],level!='discreto')
                self.assertEqual(classify.call_count,1)
