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
assert md.count(review.PLANEJA)==1 and md.endswith(ficha+'\n\n---\n\n'+review.FOOTER+'\n')
assert md.index('Código do imóvel') < md.index('Aluguel') < md.index('Tipo do imóvel') < md.index('Dados do proprietário') < md.index('Dados do inquilino') < md.index('Documentação')
assert review.ficha_planeja('IMOVELQUEESTASENDOALUGADO DADOS DO PRETENDENTE DADOS DO CONJUGE REFERENCIAS PESSOAIS')
assert not review.ficha_planeja(ficha.replace('RESIDENCIAL','COMERCIAL'))
assert not review.ficha_planeja(ficha.replace('FÍSICA','JURÍDICA'))
assert review.PLANEJA not in review.render('ficha cadastral.pdf','Nome CPF Referências pessoais',[])
print('Orientações do Planeja OK')

import cnhcheck
assert cnhcheck.valid('98765432109')
for bad in ('98765432108','00000000000','11111111111','9876543210','9876543210B','098765432109'):
    assert not cnhcheck.valid(bad)
header='CARTEIRA NACIONAL DE HABILITAÇÃO\n'
legacy=header+'NREGISTRO VALIDADE\n98765432109 01/01/2030\nESPELHO 12345678901'
modern=header+'4d CPF 5 Nº REGISTRO 9 CAT HAB\n123.456.789-09 98765432109 B'
for body in (legacy,modern,header+'Nº REGISTRO: 987654321-09'):
    out=review.render('doc',body,[])
    assert 'Dígitos compatíveis pelo módulo 11' in out and body in out
    assert '98765432109' not in cp.scan(body)
assert cp.scan(modern)=={'12345678909':True}
assert not cnhcheck.report('Ficha cadastral CNH Registro: 98765432109')
assert 'incompleto' in cnhcheck.report(header+'ESPELHO 98765432109')
assert 'incompatíveis' in cnhcheck.report(header+'Registro: 98765432108')
assert 'divergentes' in cnhcheck.report(legacy+forms.fold('Registro: 98765432108','Outra leitura'))
assert 'Página 2' in cnhcheck.report('## Página 1\nMatrícula\n## Página 2\n'+modern)
print('CNH — módulo 11, campos separados e divergências OK')

import cnpjcheck as cj
for value in ('11.222.333/0001-81', '11222333000181', '12.ABC.345/01DE-35',
              '12abc34501de35', '00.000.000/0001-91'):
    assert cj.valid(value)
    assert 'Dígitos compatíveis.' in cj.report('CNPJ: '+value)
    for pos in (-2,-1):
        bad=list(value)
        bad[pos]=str((int(bad[pos])+1)%10)
        assert not cj.valid(''.join(bad))
for bad in ('00000000000000','12.ABC.345/01DE-3S','12.ABC.345/01DE-3','12.ÁBC.345/01DE-35'):
    assert not cj.valid(bad)
assert not cj.report('123.456.789-09\nABCDEF12345678\n123456789012345')
assert 'possível CNPJ' in cj.report('11222333000181')
assert 'incompatíveis' in cj.report('11.222.333/0001-82')
assert 'sem leitura completa' in cj.report('CNPJ 12.ABC.345/01DE-3S')
assert 'Somente na leitura alternativa' in cj.report(forms.fold('12.ABC.345/01DE-35','OCR'))
dual='## Página 1\nCPF 123.456.789-09\n## Página 2\nCNPJ: 12.ABC.345/\n01DE-35'
md=review.render('documento',dual,[])
assert 'Página 2 · **12.ABC.345/01DE-35**' in md and 'Conferência de CPF' in md and dual in md
print('CNPJ numérico e alfanumérico OK')

import iptu_bh as bh
index='102007H002D075X'
for code in (index,'102 007H 002D 075 X','102.007H.002D.075-X','102007H002D075-X'):
    raw='Prefeitura de Belo Horizonte\nÍndice cadastral: '+code
    doc=review.render('imovel.pdf',raw,[])
    assert 'Zona 102, quarteirão 007H, lote 002D, inscrição 075, DV X' in doc
    assert index in doc and raw in doc
assert '1100740010098' in bh.report('PBH\n110074 001 009-8')
assert 'Possível padrão' in bh.report('Cartório de Belo Horizonte\nInscrição imobiliária\n'+index)
for city in ('Sabará','Nova Lima','Contagem'):
    text=bh.report('Cartório de Belo Horizonte\nMunicípio do imóvel: '+city+'\nÍndice cadastral: '+index)
    assert city in text and 'Zona 102' not in text
assert not bh.report('CPF 123.456.789-09\nCNPJ 11222333000181\n'+index)
assert not bh.report('IPTU BH\nCNPJ: 11222333000181')
header='IPTU BH\nÍndice cadastral: '
other=header+'102007H002D07SX'
doc=bh.report(header+index+forms.fold(other,'Leitura alternativa (Tesseract)'))
assert 'posição 14' in doc and 'S ou 5' in doc and 'Tesseract' in doc
assert 'Coincidência' in bh.report(header+index+forms.fold(header+index,'Leitura alternativa (Apple Vision)'))
doc=bh.report('## Página 1\nIPTU BH\nApartamento 301 Índice cadastral: '+index+
              '\nVaga 12 Índice cadastral: 102007H002D0751\n## Página 2\n'+header+index)
assert 'APARTAMENTO 301' in doc and 'VAGA 12' in doc and 'páginas 1, 2' in doc and 'Possível divergência' not in doc
print('Índice BH — padrão, municípios, leituras e imóveis OK')
sab=bh.report('Prefeitura Municipal de\nSabará\nInscrição cadastral\nExercício\n01.0002.0003-004')
assert '01.0002.0003-004' in sab and 'Zona ' not in sab

from versao import VERSION
for summary in ('', 'Resumo de teste'):
    md = review.render('teste.pdf', 'Texto original', [], summary)
    assert md.count(review.FOOTER)==1
    assert md.rstrip().endswith(f'*Gerado pelo SamuelOCR · versão {VERSION}*')
    assert md.index('Texto original') < md.index(review.FOOTER)
    if summary:assert md.index(summary) < md.index(review.FOOTER)
print('Rodapé com versão OK')

# Não reconhecer o sufixo de um processo municipal como CNPJ.
assert not cj.scan('Processo 31.12345678/2025-90')
assert not cj.scan('31.12345678/2025-90')
assert not cj.scan('Protocolo nº 12345678/2025-90')
assert cj.scan('CNPJ n. 11.222.333/0001-81') == {'11222333000181':True}

import imoveis
sample = """Matrícula 12.345 Data 01/01/2025
Área privativa principal de 50,1200mz, área privativa acessória de 10,3000m2,
área privativa total de 60,4200m², área de uso comum de 9,5800m²,
área real total de 70,0000m.
AV-2-12.345. Protocolo nº 123, em 01/01/2025. IMÓVEL EM CONSTRUÇÃO.
Escrevente. xxzz
Av-3-12.345. Protocolo nº 456, em 02/02/2025. BAIXA DE CONSTRUÇÃO.
## Página 2
A Prefeitura concedeu a baixa de construção total.
Data da averbação: 05/02/2025."""
report = imoveis.report(sample)
assert report.count('Soma confere') == 2 and report.count('m² provável') == 2
assert 'baixa total posterior' in report and '05/02/2025' in report and 'xxzz' not in report
assert sample in review.render('teste',sample,[])
assert 'Divergência' in imoveis.report(sample.replace('70,0000','70,0001'))
assert 'baixa total posterior' not in imoveis.report(sample.replace('total.', 'parcial.'))
assert 'Soma confere' not in imoveis.report(sample+'\nMatrícula 67.890 Livro 2')
assert imoveis.report(sample+forms.fold(sample,'Leitura alternativa')) == report
assert not imoveis.report('Comprimento 12m. Matrícula escolar 123.')
assert '1.002,50' in imoveis.report('Área real total de 1.002,50 m²')
print('Imóveis, somas e continuidade dos atos OK')

import registro_civil as rc
example = '001883 01 55 1987 1 00018 050 0000566 65'
digits = example.replace(' ', '')
assert rc.dv(digits[:30]) == '65'
for code, (book, kind) in rc.BOOKS.items():
    base = digits[:14]+code+digits[15:30]
    record = base+rc.dv(base)
    result = rc.report(record)
    assert kind in result and 'Livro — '+book in result and 'compatíveis' in result
    assert all(x in result for x in ('00018','050','0000566','1987'))
raw = '## Página 3\nMatrícula\n'+example.replace(' 050','\n050')
out = review.render('teste',raw,[])
assert raw in out and 'Página 3 · leitura principal' in out
assert 'divergentes' in rc.report(digits[:-1]+'6')
assert 'sem verificação' in rc.report(example[:-2]+'XX')
assert 'incompleta' in rc.report('Certidão de casamento\nMatrícula '+digits[:-1])
assert not rc.report('9'*32) and not rc.report(digits+'0')
assert rc.report(example+forms.fold(example,'Alternativa')).count('- Livro —')==1
assert 'mais de uma' in rc.report(example+forms.fold(digits[:-1]+'0','Alternativa'))
print('Registro civil — exemplo CRC, livros, páginas, divergências e leituras alternativas OK')

old = """REGISTRO CIVIL
LIVRO 93 - B
FOLHAS 97 - V
TÊRMO 17.443
assentos de casamento
CELEBRADO no dia 29 de novembro de 1.985"""
for field in ('Verso','17443','29/11/1985','Livro — B','sem validação matemática'):
    assert field in rc.report(old)
assert 'Frente' in rc.report('Certidão de nascimento Liv. A-12 Fls. 34-F Termo nº 567')
assert 'Livro — C' in rc.report('Certidão de óbito Livro C-4 Folha 3 Termo 001')
assert not rc.report('Registro de imóveis Livro B-10 Folha 32 Termo 78')
assert not rc.report(old.replace('TÊRMO','texto'))
assert not rc.report(old.replace('FOLHAS','## Página 2\nFOLHAS'))
assert 'Emissão — 25/01/2024' in rc.report(old+'\nCertidão emitida em 25 de Janeiro de 2024')
assert 'Data do casamento' not in rc.report(old.replace('29 de novembro','31 de novembro'))
print('Certidões antigas OK')

# Sequências sintéticas. Não usar dados pessoais nos testes distribuídos.
header = "CARTEIRA NACIONAL DE HABILITAÇÃO\n"
both = '10000000108'
assert cp.valid(both) and cnhcheck.valid(both)
for layout in ('CPF 12345678909\nREGISTRO '+both,
               'REGISTRO '+both+'\nCPF 12345678909',
               'CPF REGISTRO\n12345678909 '+both,
               'REGISTRO CPF\n'+both+' 12345678909'):
    body = header+'DETRAN MG\n'+layout+'\n'+forms.fold(both,'Outra leitura')
    check = cp.report(body)
    assert 'Campo de registro' in check and '123.456.789-09' in check, check
    assert 'divergem' in check and '100.000.001-08' not in check
    assert both in cnhcheck.report(body)
for state in ['MG','DF','SP']:
    check = cp.report(header+'DETRAN '+state+'\nCPF '+both)
    assert 'Campo de CPF' in check and '100.000.001-08' in check
assert 'Campo incerto' in cp.report(header+both)
assert 'conflitantes' in cp.report(header+'CPF '+both+'\nREGISTRO '+both)
assert '100.000.001-08' in cp.report(header+'Registro '+both+'\n## Página 2\nCPF '+both)
assert quality.family_lines(['FILILAÇÃO','ANA LIMA','VÁLIDA EM TODO O TERRITÓRIO NACIONAL 123456789 SILVA','PERMISSÃO']).startswith('ANA LIMA SILVA')
assert quality.family_lines(['FILIAÇÃO','ANA LIMA','BRUNO LIMA','ACC']).startswith('ANA LIMA / BRUNO LIMA')
print('CNH e CPF — colisão, ordem, UF, páginas, conflito e filiação OK')

import cnm
code = '123456.3.0000042-28'
sample_cnm = 'CNM '+code+'\nMatrícula nº 42 Livro nº 3'
assert cnm.dv('12345630000042') == '28'
assert int('1234563000004228') % 97 == 1
assert 'Matrícula e livro conferem' in cnm.report(sample_cnm)
assert 'Registro Auxiliar' in cnm.report(code)
assert 'Dígitos divergentes' in cnm.report(sample_cnm.replace('-28','-29'))
assert 'Divergência com o cabeçalho' in cnm.report(sample_cnm.replace('42 Livro','43 Livro'))
assert 'Divergência com o cabeçalho' in cnm.report(sample_cnm[:-1]+'2')
assert 'incompleto' in cnm.report('CNM 123456.3.0000042-2')
assert 'fora do padrão' in cnm.report('CNM 123456.4.0000042-28')
assert not cnm.report('Cartão 1234563000004228')
assert not cnm.report('Matrícula 123.456 Livro 2')
assert 'compatíveis' in cnm.report('Código Nacional de Matrícula\n1234563000004228')
assert 'compatíveis' in cnm.report('CNM 123456 3 0000042 28')
assert 'somente em leitura alternativa' in cnm.report(forms.fold(code,'Alternativa'))
mixed = cnm.report(sample_cnm+forms.fold(code[:-1]+'9','Alternativa'))
assert 'CNMs distintos' in mixed and 'livro conferem' not in mixed
repeat = cnm.report('## Página 1\n'+sample_cnm+'\n## Página 2\n'+code)
assert repeat.count(code)==1 and 'Página 2 — Sem cruzamento' in repeat
assert sample_cnm in review.render('teste',sample_cnm,[])
print('CNM — cálculo, divergências, alternativas e páginas OK')

import inteligente
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    docs=[root/name for name in ('Ficha.md','Ficha.pdf','Contrato.pdf','Avulso.md','Outro.md')]
    for f in docs:f.write_text('texto avulso',encoding='utf8')
    docs[0].write_text('## Página 2\nNome: Pessoa Teste\nCPF: 123.456.789-09',encoding='utf8')
    docs[4].write_text('Nome: Outra Pessoa\nCPF: 123.456.789-09',encoding='utf8')
    calls=[]
    def fake(path):
        calls.append(path)
        return 'Nome: Pessoa Teste\nCPF: 123.456.789-09'
    result,errors=inteligente.run(docs,fake)
    assert not errors and calls==docs[1:3] and len(list(result.parent.glob('*.md')))==6
    body=result.read_text(encoding='utf8')
    assert 'Campos com possíveis divergências — 1' in body
    assert 'Arquivo 01, página 2' in body and 'Possíveis divergências' in body and 'Sem vínculo' in body
    single,errors=inteligente.run([docs[0]],fake)
    assert single.parent!=result.parent and len(list(single.parent.glob('*.md')))==1
    partial,errors=inteligente.run([root/'ausente.pdf',docs[0]],fake)
    assert errors==1 and 'ausente.pdf' in partial.read_text(encoding='utf8')
    assert not inteligente.evidence('CPF: 123.456.789-00','')[0]
print('Markdown Inteligente — lote, fontes, divergências, reutilização e falha parcial OK')

import zipfile, pacote, cruzamento
assert 'compatíveis' in cnm.report('CNM123456.3 0000042-28')
assert 'Soma confere' in imoveis.report(sample.replace('mz','m*').replace('m²','m3'))
assert not pacote.useful(pacote.redact('## Transcrição\nContent from the zip file `/Users/teste/file.zip`:\n## File: a.pdf'))
assert not inteligente.evidence('NOME DO TRANSMITENTE CNPJ/CPF','')[1]
assert not inteligente.evidence('NOME QUE CADA UM DOS CÔNJUGES PASSOU A UTILIZAR','')[1]
rgtest='CARTEIRA DE IDENTIDADE\nREGISTRO MG-1.234.567 DATA DE 01/02/2000\nEXPEDIÇÃO\nPESSOA TESTE\nCAS. LV-12B FL-23V\nCPF 123.456.789-09'
assert cruzamento.rg(rgtest)['Casamento']=='LV-12B FL-23V'
assert '## RG' in review.render('teste',rgtest,[])
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    archive=root/'dados.zip'
    with zipfile.ZipFile(archive,'w') as z:
        z.writestr('../../fora.md','CPF: 123.456.789-09')
        z.writestr('outro/fora.md','Outro conteúdo')
        z.writestr('erro.md',' ')
        z.writestr('interno.zip','')
    result=inteligente.convert(archive)
    assert '2 de 4' in result and 'Pendências do ZIP' in result
    assert str(root) not in result and not (root/'fora.md').exists()
    assert len(list(inteligente.pages(result)))==2
    docs=[root/f'{i}.md' for i in range(3)]
    def lote(*texts):
        for f,t in zip(docs,texts):f.write_text(t,encoding='utf8')
        path,fail=inteligente.run(docs[:len(texts)])
        assert fail==0
        return path.read_text(encoding='utf8').split('## Conteúdo do arquivo')[0]
    bill='RUA EXEMPLO, 1 - APT 101\nValor Base de Cálculo: 100,00 Alíquota: 3,00% Valor do Imposto: 3,00'
    paid='R$ 3,00\nvalor pago via boleto\nde\nPessoa Dos Santos\nSantos Silva\n123 banco\ncpf: 123.456.789-09'
    multi=lote(bill,bill.replace('101','102'),paid)
    assert 'sem associação única' in multi and 'Pagamento possível por valor' not in multi
    single=lote(bill,paid,'CPF: 123.456.789-09\nNome: Pessoa Dos Santos Silva')
    assert 'Pagamento possível por valor' in single and 'Campos com possíveis divergências — 1' in single
    assert 'diverge' in lote(bill.replace('3,00%', '2,00%'))
    civiltest=old+'\ncomunhão parcial de bens'
    assert 'Regime de bens — Comunhão parcial (Arquivo 01, Arquivo 02)' in lote(civiltest,civiltest.replace('93 - B','B-00093'))
print('Alpha 2 — ZIP, privacidade, RG, vínculos, impostos, ambiguidades e certidões OK')
company = 'EXEMPLO LTDA 11.222.333/0001-81'
assert cruzamento.associations(company,'',{('CNPJ','11222333000181')},set())
assert not pacote.useful('## Transcrição\n\n---\n\n'+review.FOOTER)
assert 'Users' not in pacote.redact('Content from the zip file `/Users/test/file.zip`:')
assert not inteligente.evidence('NOME DO TRANSMITENTE CNPJ/CPF','')[1]
