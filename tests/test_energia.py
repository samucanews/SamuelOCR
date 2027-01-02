"""Contas sintéticas de diferentes emissores, sem identificar clientes."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n
import review


def bill(month='ABR/2025',unit='SL 007',provider='COPEL'):
    return (f'DOCUMENTO AUXILIAR DA NOTA FISCAL DE ENERGIA ELÉTRICA ELETRÔNICA\n'
            f'{provider} Distribuição\nAV TESTE 111\nReferente a  Vencimento  Valor a pagar\n'
            f'Titular de teste  {month}  02/05/2025  123,00\nRUA DO EXEMPLO 88 {unit}\n'
            'Nº da instalação\nConsumo kWh\nHistórico MAR/2025\n')


class Energy(unittest.TestCase):
    def test_levels(self):
        kind,fields=n.classify(bill())
        self.assertEqual(kind,'Conta de energia')
        self.assertEqual(n.describe(kind,fields,'discreto'),kind)
        self.assertEqual(n.describe(kind,fields,'descritivo'),kind+' - COPEL - 2025-04')
        self.assertEqual(n.describe(kind,fields,'detalhado'),kind+' - COPEL - 2025-04 - Rua Do Exemplo, 88 - Sala 007')

    def test_reference_and_alternative(self):
        for month in ['ABRI2025','04/2025','ABR / 2025']:
            text=bill(month)+'<details>'+bill('MAR/2025','AP 12')+'</details>'
            title=n.describe(*n.classify(text),'detalhado')
            self.assertIn('2025-04',title)
            self.assertNotIn('2025-03',title)
            self.assertNotIn('Apto',title)
        for value in ('ABR/2025 FEV/2025','','12/05/2025'):
            self.assertNotIn('2025-',n.describe(*n.classify(bill(value)),'detalhado'))

    def test_other_documents(self):
        for raw in ['NOTA FISCAL ELETRÔNICA\nProduto energia solar\nValor a pagar',
                    'CONTRATO DE SERVIÇOS\n'+bill(),'Comprovante de pagamento\n'+bill(),
                    '## Página 1\n'+bill()+'## Página 2\nContrato de locação']:
            self.assertNotIsInstance(n.classify(raw)[1],n.energia.Bundle)

    def test_missing_label_never_uses_issuer(self):
        raw=bill().replace('Referente a','').replace('RUA DO EXEMPLO','RUADO EXEMPLO')
        title=n.describe(*n.classify(raw),'detalhado')
        self.assertIn('Sala 007',title)
        self.assertNotIn('Teste',title)
        self.assertNotIn('Teste',n.describe(*n.classify(raw.replace('Vencimento','')),'detalhado'))

    def test_other_provider(self):
        raw='Fatura de luz\nConcessionária: Exemplo\nCompetência: 07/2020\nVencimento: 08/08/2020'
        self.assertEqual(n.describe(*n.classify(raw),'detalhado'),'Conta de energia - EXEMPLO - 2020-07')

    def test_consolidated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a,b=root/'a.pdf',root/'b.pdf'
            a.write_bytes(b'a')
            b.write_bytes(b'b')
            def convert(p):
                raw='## Página 1\n'+bill()
                if p==a:
                    raw+='\n## Página 2\n'+bill('MAI/2025','LJ 04')
                return review.render(p,raw,[])
            report,failed=inteligente.run([a,b],convert,naming=lambda rows,f:n.plan(rows,'detalhado',f))
            self.assertFalse(failed)
            self.assertIn('Contas de energia - COPEL',report.name)
            self.assertIn('Loja 04',report.parent.name)
            text=report.read_text(encoding='utf8')
            self.assertIn('Arquivo 01, página 2 — COPEL · 2025-05',text)
            self.assertIn('Arquivo 02, página 1 — COPEL · 2025-04',text)
            self.assertNotIn('AV TESTE',report.name)
