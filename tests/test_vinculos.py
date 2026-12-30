import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import registro_civil
import vinculos

BASE = '123456015519872000010010000001'
ID = BASE + registro_civil.dv(BASE)
TEXT = f"""Certidão de casamento
Matrícula {ID}
Cônjuges: Ana Silva / Rui Lopes
Data do casamento: 18/03/1987
Comunhão parcial de bens
Testemunhas: Maria Lopes e Pedro Lopes
Filiação: Alfredo Silva e Paula Silva
"""


class Marriage(unittest.TestCase):
    def test_lote(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i in range(2):
                p = Path(tmp)/f'via{i}.md'
                p.write_text('## Página 1\n'+TEXT+f'Via {i}')
                paths.append(p)
            report, errors = inteligente.run(paths)
            self.assertEqual(errors,0)
            block = report.read_text().split('## Vínculos entre pessoas')[1].split('\n## ')[0]
            self.assertEqual(block.count('### Casamento '),1)
            for item in ['Ana Silva / Rui Lopes','Arquivo 01','Arquivo 02','18/03/1987','Comunhão parcial',ID]:
                self.assertIn(item,block)
            self.assertNotIn('Pedro Lopes',block)

    def test_sem_evidencia(self):
        for text in ['Ana Silva e Rui Silva', TEXT.replace('Cônjuges','Pais'), TEXT+TEXT,
                     '<details>'+TEXT+'</details>']:
            self.assertFalse(vinculos.collect(text,'teste',{},[]))

    def test_papel(self):
        groups, alerts = {}, []
        for ref in ('1','2'):
            vinculos.collect(TEXT.replace(ID,'Livro B 12 folha 3 termo 5\n1º Subdistrito de Exemplo'),ref,groups,alerts)
        self.assertEqual(len(groups),1)
        vinculos.render(groups,alerts)
        self.assertTrue(alerts)

    def test_cabecalho_e_cnh(self):
        groups, alerts, ids = {}, [], {}
        text = f"Certidão de casamento\nNOMES\nAna Silva - CPF: 529.982.247-25\nRui Lopes\nMatrícula {ID}\n"
        self.assertTrue(vinculos.collect(text*2,'A',groups,alerts))
        summary = "## CNH — resumo para conferência\n- **Nome** ANA SILVA\n- **CPF** 529.982.247-25"
        vinculos.identity(summary,'B',ids)
        vinculos.identity(summary.replace('ANA SILVA','ANA LIMA'),'C',ids)
        block = '\n'.join(vinculos.render(groups,alerts,ids))
        self.assertIn('CNH (B)', block)
        self.assertNotIn('CNH (C)', block)
        self.assertTrue(alerts)

    def test_assentos_distintos(self):
        groups, alerts = {}, []
        base = BASE[:-1]+'2'
        other = TEXT.replace(ID,base+registro_civil.dv(base))
        self.assertFalse(vinculos.collect(TEXT+other,'A',groups,alerts))
        vinculos.collect(TEXT,'B',groups,alerts)
        vinculos.collect(other,'C',groups,alerts)
        self.assertEqual(len(groups),2)

    def test_emissao(self):
        from datetime import date
        text = 'Dou fé. Certidão emitida em 19 de julho de 2023. Medida Provisória 2200-2, de 24/08/2001'
        self.assertEqual(set(registro_civil.issue_dates(text)),{date(2023,7,19)})
        text = 'Dou fé. Oficial de Registro Civil das Pessoas Naturais Cidade - MG, 24/09/2026. Assinado eletronicamente por: Ana Silva - 24/09/2026'
        result = registro_civil.issue_dates(text)
        self.assertEqual(result[date(2026,9,24)],{'assinatura eletrônica','fechamento'})
        self.assertFalse(registro_civil.issue_dates('Assinado eletronicamente por: Ana Silva - 10/02/2020'))

    def test_timeline(self):
        from datetime import date
        explicit = {'emissão expressa'}
        issues = {'A':{date(2026,9,24):explicit},'B':{},'C':{date(2027,1,1):explicit},
                  'D':{date(2026,1,1):explicit,date(2026,2,1):explicit}}
        alerts = []
        out = ' '.join(vinculos.timeline(issues,alerts,date(2026,12,30)))
        self.assertEqual(len(alerts),3)
        self.assertIn('97 dias',out)
        self.assertEqual(out.count('Mais recente'),1)
        self.assertNotIn('prazo',out)
        self.assertIn('prazo informado',' '.join(vinculos.timeline(issues,[],date(2026,12,30),90)))

    def test_anotacoes(self):
        notes = registro_civil.notes
        self.assertEqual(notes('Averbações / Anotações'),[])
        self.assertEqual(notes('CPF averbado.'),['Averbação de CPF'])
        self.assertFalse(notes('Não consta averbação de divórcio.'))
        self.assertIn('Menção a divórcio',notes('Averbado o divórcio.'))
        self.assertIn('Outra anotação',notes('Anotação de óbito.'))
        self.assertIn('Anotação de tipo não identificado',notes('Averbação: texto ilegível'))

    def test_nome_adotado(self):
        groups = {}
        vinculos.collect('Certidão de casamento\nCasamento de Rui Lopes\ncom Ana Silva, que passou a assinar Ana Silva Lopes\nAverbação', 'A',groups,[])
        block = '\n'.join(vinculos.render(groups,[]))
        self.assertIn('Rui Lopes / Ana Silva',block)
        self.assertIn('Ana Silva Lopes',block)
        self.assertIn('Menção a alteração de nome',block)
        self.assertNotIn('dissolução',block)


if __name__=='__main__':
    unittest.main()
