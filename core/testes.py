import quality
from PIL import Image
assert quality.cnh('ARTEIRA NACIONAL DE HABILITAÇÃO / DRIVER LICENSE')
assert not quality.cnh('Cartório de Registro de Imóveis')
assert len(quality.warnings('6/10/202 15/11/2931'))==2
assert not quality.warnings('10/06/2024 10/06/2034')
assert quality.differences('50 dias. Consta do contrato','60 dias. Consta do contrato')[0].startswith('Prazo')
assert quality.differences('Prestação número 42','Prestação número 43')
assert not quality.differences('60 dias','60 dias')
im=Image.new('RGB',(900,1600),'white')
corrected=quality.rectify(im,[[[.14,.25],[.82,.25],[.87,.81],[.10,.81]]])
assert 650<corrected.width<790 and 870<corrected.height<990
print('Testes de perspectiva, títulos, datas, linhas e prazos OK')
import forms
assert '77.136' in forms.certificate('Nascimento N.o m.136\nNascimento N.o 77.136')
assert 'incompleta' in forms.certificate('Nascimento N.o m.136')
f='Minha Claro Vencimento Valor\nR Exemplo 013/123456 01/01/2026 100,00\nClaro net virtua 20,00\nClaro tv + 50,00\nServiços móveis 25,00\nItens eventuais 5,00\nSOO MEGA'
assert 'soma confere' in forms.wrap(f) and 'ambígua' in forms.wrap(f)
assert 'soma confere' not in forms.wrap(f.replace('100,00','101,00'))
print('Testes de certidão e fatura OK')
sample="""CARTEIRA NACIONAL DE HABILITAÇÃO
NOME DE TESTE
DOC. IDENTIDADE
000.000.000-00 02/03/1980
Nº REGISTRO VALIDADE 1ª HABILITAÇÃO
00000000000 03/04/2029 01/02/2001
DATA EMISSÃO
10/12/2019"""
old=dict(quality.old_license(sample))
assert old['Nome']=='NOME DE TESTE' and old['Validade']=='03/04/2029' and old['Emissão']=='10/12/2019' and old['Primeira habilitação']=='01/02/2001'
assert not quality.old_license('NOME E SOBRENOME\nPESSOA DE TESTE 01/01/2003\nDOC. IDENTIDADE')
print('Teste de CNH antiga OK')
import review
assert review.compare('MARILA DA SILVA','MARILIA DA SILVA')
assert not review.compare('MARILIA DA SILVA','MARILIA DA SILVA')
assert 'Sem texto' in review.render('teste','',[])
assert 'desconhecido' in review.render('arquivo','formato desconhecido',[])
print('Conferência universal OK')
import cpfcheck as cp
assert len(cp.STATES)==len(cp.NAMES)==27 and set(cp.NAMES)==cp.STATES
for k in range(10):
    n='01234567'+str(k)
    for j in [9,10]:
        n+=str(sum(int(x)*(j+1-i) for i,x in enumerate(n))*10%11%10)
    assert cp.valid(n)
    b='CNH CPF: '+n+'\nLOCAL DATA EMISSÃO\nBELO HORIZONTE, MG 01/01/2020'
    r=cp.report(b)
    assert f'dígito **{k}**' in r and ('incluída' if k==6 else 'fora da região') in r
    assert 'inválidos' in cp.report('CPF '+n[:-1]+str((int(n[-1])+1)%10))
    assert 'não identificada' in cp.report('CNH CPF '+n+'\nNATURALIDADE CIDADE/MG\nSSP MG')
assert not cp.valid('00000000000')
assert not cp.extract('Registro 01234567890')
assert not cp.extract('CNPJ 12.345.678/0001-00')
assert cp.extract('CPF 012,345.678-90')==['01234567890']
assert 'omitida' in cp.report('CNH CPF 012.345.678-90 e 012.345.679-90 DETRAN/MG')
print('CPF: 10 regiões, 27 UFs e identificação da CNH OK')
assert cp.issuer('CARTEIRA NACIONAL DE HABILITAÇÃO\nASSINATURA DO EMISSOR\nMINAS GERAIS')=='MG'
assert cp.issuer('CNH DETRAN/SP\nASSINATURA DO EMISSOR\nMINAS GERAIS') is None
assert cp.scan('Documento avulso 01234567890')=={'01234567890':False}
assert cp.scan('CPF nº 01234567890')=={'01234567890':True}
assert cp.extract('Contrato 012.345.\n678-90')==['01234567890']
assert not cp.extract('Telefone: 31999999999')
assert 'CIN — MG' in cp.report('CARTEIRA DE IDENTIDADE PCMG CPF 012.345.678-90')
print('Leitura geral, CPF sem rótulo e CIN OK')

# A divergência deve gerar alerta sem substituir caracteres do documento.
assert list(forms.ambiguous_digits('812345678-90','B12345678-90'))
assert not list(forms.ambiguous_digits('812345678-90','812345678-90'))
assert not list(forms.ambiguous_digits('812345678-90','B12345678-91'))

import cpfcheck
sample="""NOME
NOME EXEMPLO
DOC.IDENTIDADE/ORG.EMISSOR/UF
MG1234567 SSP MG
CPF DATANASCIMENTO
123.456.789-09 01/01/1980
FILIACAO
CAT.HAB.
B
NREGISTRO VALIDADE
00012345678 01/01/2030 01/01/2000
OBSERVACOES"""
summary=dict(quality.old_license(sample))
assert summary['Categoria']=='B' and summary['Identidade']=='MG1234567 · SSP/MG'
assert 'Filiação' in summary and 'Observações' in summary
assert '00012345678' not in cpfcheck.scan(sample)
assert '00012345678' in cpfcheck.scan('CPF: 00012345678')

ficha = ('FICHA CADASTRAL – PESSOA FÍSICA - RESIDENCIAL\n'
         'DADOS DO(A) PRETENDENTE\nINFORMAÇÕES PROFISSIONAIS')
md = review.render('qualquer.pdf', ficha, [])
assert md.count(review.PLANEJA)==1 and md.endswith(ficha+'\n')
assert md.index('Código do imóvel') < md.index('Aluguel') < md.index('Tipo do imóvel') < md.index('Dados do proprietário') < md.index('Dados do inquilino') < md.index('Documentação')
assert review.ficha_planeja('IMOVELQUEESTASENDOALUGADO DADOS DO PRETENDENTE DADOS DO CONJUGE REFERENCIAS PESSOAIS')
assert not review.ficha_planeja(ficha.replace('RESIDENCIAL','COMERCIAL'))
assert not review.ficha_planeja(ficha.replace('FÍSICA','JURÍDICA'))
assert review.PLANEJA not in review.render('ficha cadastral.pdf','Nome CPF Referências pessoais',[])
print('Orientações do Planeja OK')
