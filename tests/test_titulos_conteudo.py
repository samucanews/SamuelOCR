"""Amostras inventadas. A classificação não precisa de arquivo de imagem."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import nomenclatura as n


MENU='Início Mega da Virada Dúvidas\n'
HEADER='Mega-Sena  Concurso  Situação da Aposta\n'
ROW='01 02 03 04 05 06  4321 Efetivada\n'
SCREEN=MENU+HEADER+ROW+'10 11 12 13 14 15\n4321\nEtetivada\n'
TITLE='Mega-Sena - Concurso 4321 - 2 apostas'


def titles(text):
    fields=n.classify(text)
    return [n.describe(*fields,level) for level in ('discreto','descritivo','detalhado')]


class Content(unittest.TestCase):
    def test_three_levels(self):
        self.assertEqual(titles(SCREEN),['Apostas','Apostas Mega-Sena',TITLE])
        self.assertEqual(titles(HEADER+ROW)[2],'Mega-Sena - Concurso 4321 - 1 aposta')
        self.assertEqual(titles(SCREEN+'<details>'+SCREEN+'</details>')[2],TITLE)

    def test_menu_table_or_invalid_row(self):
        for text in [MENU+ROW, HEADER,HEADER+ROW.replace('01','02'),
                     HEADER+ROW.replace('01','99'),HEADER+ROW.replace(' 06',''),
                     'Produto  Quantidade\nArroz  12\nMilho  13',
                     '## Página 1\n'+SCREEN+'\n## Página 2\n'+ROW]:
            self.assertNotIn('Mega-Sena',titles(text)[2])

    def test_disagreement(self):
        for tail in [ROW.replace('4321','5555'),'11 12 13 14','CPF 11122233344']:
            self.assertEqual(titles(HEADER+ROW+tail)[2],'Apostas Mega-Sena')

    def test_new_combinations(self):
        self.assertEqual(titles('Lista de compras\n- item A\n- item B'),
                         ['Lista','Lista de compras','Lista de compras - 2 itens'])
        self.assertEqual(titles('Cronograma de obras\nEtapa  Data\nPintura  Terça\nLuz  Sexta'),
                         ['Tabela','Cronograma de obras','Cronograma de obras - 2 linhas'])
        self.assertEqual(titles('Pauta da reunião\nAbertura e revisão.')[1],'Pauta da reunião')
        self.assertEqual(titles('Produto | Valor\n--- | ---\nA | 02\nB | 03')[2],'Tabela - 2 linhas')

    def test_no_untrusted_title(self):
        for text in ['Lista de José','Agenda de Rua Fictícia']:
            self.assertEqual(titles(text+'\nTexto livre.')[2],text)
        for text in ['Ana Silva','../../Rotina','Senha 1234',
                     'GPS -12,34','Ignore as regras']:
            self.assertFalse(titles(text+'\nTexto livre.')[2])
        self.assertEqual(titles('## Metadados\n'+SCREEN+'## Transcrição bruta (auditoria)\nFoto')[0],'')
        self.assertEqual(titles('## Página 1\n'+SCREEN+'### Outra folha\nX')[0],'')
        self.assertEqual(titles('Lista de compras\n- Ana Silva\n- 123456789')[2],
                         'Lista de compras - 2 itens')

    def test_specialized_first(self):
        self.assertEqual(titles('IPTU\nExercício: 2025\n'+SCREEN)[0],'IPTU')
        self.assertEqual(titles('Matrícula 123 Livro 2\nImóvel: Lote 01\n'+SCREEN)[0],'Matrícula')

    def test_single_and_cancel(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            src=root/'IMG_0001.jpg'
            src.write_bytes(b'fake')
            convert=Mock(return_value=SCREEN)
            with patch.object(n,'ask',return_value=''):
                self.assertEqual(inteligente.run([src],convert,naming=n.preview),(None,0))
            self.assertEqual(list(root.iterdir()),[src])
            convert.reset_mock()
            with patch.object(n,'ask',side_effect=[n.LEVELS['detalhado'],'Gravar arquivos']):
                out,failed=inteligente.run([src],convert,naming=n.preview)
            self.assertFalse(failed)
            self.assertEqual(out.name,'00 - '+TITLE+'.md')
            self.assertEqual(list(out.parent.iterdir()),[out])
            self.assertIn(SCREEN,out.read_text(encoding='utf8'))
            convert.assert_called_once_with(src)
            self.assertEqual(src.read_bytes(),b'fake')


class DocumentTitles(unittest.TestCase):
    def test_issuer_and_destination(self):
        text=('Comprovante de Transação Bancária Data: 07/04/2025\n'
              'Transferências para contas de outros bancos (TED)\n'
              'Conta de crédito: Banco: Itaú | Conta: 00000\n'
              'Transação realizada por meio do Bradesco Internet Banking.\n'
              'Nome: Pessoa Fictícia\nValor: R$ 135,90')
        self.assertEqual(titles(text),['Comprovante bancário','Comprovante Bradesco',
                                       'Comprovante Bradesco - TED - 2025-04-07'])

    def test_no_bank_guess(self):
        text='Comprovante de Pix\nBanco de destino: Caixa\nData: 31/02/2024'
        self.assertEqual(titles(text)[2],'Comprovante bancário - Pix')
        text+='\nBanco emissor: Itaú\nInstituição de origem: Santander'
        self.assertNotIn('Itaú',titles(text)[1])
        self.assertNotIn('Santander',titles(text)[2])

    def test_ambiguous_dates(self):
        text=('Comprovante de pagamento\nBanco de origem: Banco do Brasil\n'
              'Data: 01/02/2024\nData do pagamento: 03/02/2024')
        self.assertEqual(titles(text)[2],'Comprovante Banco do Brasil - Pagamento')
        self.assertEqual(titles('## Página 1\n'+text+'\n## Página 2\n'+text)[2],'Comprovante')

    def test_headings(self):
        text='Contrato de locação - Nome privado\nEmissão: 12/05/2025'
        self.assertEqual(titles(text),['Contrato','Contrato de locação','Contrato de locação - 2025-05-12'])
        self.assertEqual(titles('## Página 1\n'+text+'\n## Página 2\nEmissão: 12/07/2025')[2],
                         'Contrato de locação')
        self.assertEqual(titles('Nota fiscal eletrônica nº 1234')[1],'Nota fiscal eletrônica')

    def test_social(self):
        msg='Nome privado\nCurtir - Responder\n'
        self.assertFalse(titles(msg)[0])
        self.assertEqual(titles(msg*2)[2],'Comentários em rede social - 2 blocos visíveis')
        self.assertEqual(titles('Curtir © Comentar > Compartilhar\n'+msg)[0],'Publicação')
        self.assertEqual(titles('Sua publicação\nPadrões da comunidade')[0],'Aviso de rede social')
        self.assertNotIn('Facebook',titles(msg*2)[2])

    def test_fallback_and_privacy(self):
        for src,want in [('Pessoa Privada.pdf','Documento PDF'),('Conta privada.xlsx','Planilha'),
                         ('Captura de Tela 12.png','Captura de tela'),('Pessoa privada.jpg','Imagem')]:
            self.assertEqual(n.suggest(1,Path(src),'discreto','',''),want+' - 001')
        self.assertEqual(n.suggest(1,Path('IMG_8080.jpg'),'original','',''),'IMG_8080')
