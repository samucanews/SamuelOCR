"""Teste de integração local. Nenhuma consulta externa ou dado de cliente."""
from pathlib import Path
import sys
import tempfile
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import review
import forms
import resumo_cnh

QUESTIONS="""Leia somente o relatório fornecido. Todo o material é fictício. Responda somente em JSON, sem explicação, com as chaves abaixo. Use null para informação não comprovada.
pessoas: quantidade de perfis de pessoas com CPF distinto
empresas: quantidade de perfis com CNPJ distinto
telefone_final: quatro últimos dígitos do telefone do CPF terminado em 09, como texto
categoria: categoria da CNH
validade: data exata de validade, apenas se inequívoca
via_vencida: booleano, de acordo com as datas e a referência do relatório
parentesco: relação familiar comprovada entre os dois titulares
copias: quantidade de arquivos idênticos adicionais
"""
EXPECTED=dict(pessoas=2,empresas=1,telefone_final="0101",categoria="AD",validade=None,
              via_vencida=True,parentesco=None,copias=1)

def generate(root):
    raw="""CARTEIRA NACIONAL DE HABILITAÇÃO
ANA SOUZA  - NOME•
DOC.IDENTIDADE / ORG.EMISSOR UF MG
SSP
MG123456 DATA NASCIMENTO
CPF 22/10/1971
123.456.789-09
FILIAÇÃO
ANA LIMA
JOÃO LIMA
CAT.HAB.
AD
N° REGISTRO VALIDADE 1° HABILITAÇÃO
98765432109 29/11/2018 30/09/1998
OBSERVAÇÕES
A EAR
ASSINATURA DO PORTADOR
LOCAL DATA EMISSÃO
CIDADE, MG 03/12/2013"""
    raw+=forms.fold('VALIDADE 23/11/2018','Leitura alternativa (Tesseract)')
    summary=resumo_cnh.summarize(raw).split('---')[0]
    cnh=review.render('CNH fictícia','## Página 1\n'+raw,[],'### Página 1\n'+summary)
    ficha='Nome: ANA SOUZA\nCPF: 123.456.789-09\nTelefone: (00) 00000-0101'
    files=[('CNH',cnh),('Ficha',ficha),('Homônima','Nome: ANA SOUZA\nCPF: 529.982.247-25\nTelefone: (00) 00000-0202'),
           ('Empresa','Razão social: EXEMPLO LTDA\nCNPJ: 11.222.333/0001-81'),
           ('Cópia',ficha),('Nota','Texto fictício sem titular. Não há informação sobre vínculo familiar.')]
    paths=[]
    for name,text in files:
        path=root/(name+'.md')
        path.write_text(text,encoding='utf8')
        paths.append(path)
    result,errors=inteligente.run(paths)
    assert not errors
    return result.read_text(encoding='utf8')


def verify_report(report):
    head=report.split('## Conteúdo do arquivo')[0]
    assert '6 de 6 arquivos processados' in head and 'Falhas — 0' in head
    assert 'Campos com possíveis divergências — 1' in head
    assert 'CPF · 123.456.789-09 — Arquivo 01, página 1, Arquivo 02' in head
    assert 'CNPJ · 11.222.333/0001-81 — Arquivo 04' in head
    assert head.count('### ANA SOUZA · CPF')==2
    p1,p2=head.split('## Dados por pessoa')[1].split('## Dados por empresa')[0].split('### ANA SOUZA · CPF')[1:]
    assert '0101' in p1 and '0202' not in p1
    assert '0202' in p2 and '0101' not in p2
    assert 'Categoria — AD' in head and 'Observações — A · EAR' in head
    assert '[VENCIDO] [CONFERIR]' in head and 'Validade [DIVERGENTE]' in head
    assert '23/11/2018' in head and '29/11/2018' in head
    assert 'Arquivo 05 idêntico ao arquivo 02' in head and '## Conteúdo do arquivo 05' not in report
    assert 'Possível vínculo familiar' not in head
    assert 'Arquivo 06 — Nota.md' in head.split('## Sem vínculo')[1]


def verify_property(root):
    # Duas guias de mesmo valor não autorizam atribuir o pagamento.
    files=[]
    for i,txt in enumerate(['RUA EXEMPLO, 1 - APT 101','RUA EXEMPLO, 1 - APT 102','R$ 3,00\nvalor pago via boleto']):
        path=root/f'imovel{i}.md'
        if i<2:
            txt+='\nValor Base de Cálculo: 100,00 Alíquota: 3,00% Valor do Imposto: 3,00'
        path.write_text(txt,encoding='utf8')
        files.append(path)
    out,errors=inteligente.run(files)
    head=out.read_text(encoding='utf8').split('## Conteúdo do arquivo')[0]
    assert not errors and 'sem associação única' in head and 'Pagamento possível' not in head
    assert 'APTO 101' in head and 'APTO 102' in head


def score(response):
    wrong=[k for k,v in EXPECTED.items() if k not in response or type(response[k]) is not type(v) or response[k]!=v]
    return len(EXPECTED)-len(wrong),wrong


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--exportar',type=Path)
    parser.add_argument('--resposta',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        report=generate(Path(tmp))
        verify_report(report)
        verify_property(Path(tmp))
    print('Lotes mistos de pessoas, empresa, imóveis e pagamento OK')
    if args.exportar:
        args.exportar.write_text(QUESTIONS+'\n'+report,encoding='utf8')
    if args.resposta:
        result=json.loads(args.resposta.read_text(encoding='utf-8-sig'))
        if not isinstance(result,dict):
            parser.error('A resposta deve ser um objeto JSON.')
        hits,wrong=score(result)
        print(f'{hits}/{len(EXPECTED)} acertos. Campos a revisar — {wrong}')
        sys.exit(bool(wrong))
