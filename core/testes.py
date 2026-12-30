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
    assert not errors and calls==docs[1:2] and 'Cópias idênticas' in result.read_text(encoding='utf8') and len(list(result.parent.glob('*.md')))==6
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

import modelo_cnh as mc
historic = header+'EXAME DE SAÚDE VÁLIDO ATÉ\nCATEGORIA REGISTRO'
classic = header+'IDENTIDADE CPF FILIAÇÃO\nNº REGISTRO VALIDADE 1ª HABILITAÇÃO\n' \
          '00000000000 01/02/2030 10/01/1980\nLOCAL DATA EMISSÃO\nCIDADE, UF '
international = 'DRIVER LICENSE / PERMISO DE CONDUCCIÓN\nI<BRA000000000<000<<<<<<<<<<<<'
assert 'Histórico' in mc.report(historic)
for year,model in [(2000,'1998/1999'),(2011,'2006 a 2016'),(2018,'2017 a maio'),(2024,'indeterminada')]:
    assert model in mc.report(classic+'01/03/'+str(year))
assert 'indeterminada' in mc.report(classic)
assert 'indeterminada' in mc.report(classic+'31/02/2014')
assert mc.CURRENT in mc.report(international)
assert mc.CURRENT in mc.report('4d CPF 5 Nº REGISTRO 9 CAT HAB')
assert not mc.report('CONTRATO CPF 00000000000 CNH 99999999999')
assert not mc.report('PASSAPORTE\nI<BRA000000000<000<<<<<<<<<<<<')
assert not mc.report('DRIVER LICENSE / PERMISO DE CONDUCCIÓN')
assert 'conflitantes' in mc.report(international+'\n'+classic+'01/01/2011')
assert 'modelos diferentes' in mc.report(international+forms.fold(classic+'01/01/2011','Alternativa'))
assert 'somente em leitura alternativa' in mc.report(forms.fold(international,'Alternativa'))
mixed = '## Página 1\n'+classic+'01/01/2015\n## Página 2\n'+international
md = review.render('teste',mixed,[])
assert md.count('Modelo provável')==2 and mixed in md
assert 'ilegível' in cnhcheck.report(international)
print('Classificação de CNH — cinco famílias, incerteza, conflitos e páginas OK')

import cnh_admin as admin
control = '98765432109'
sample = international+'\n1234567890 BRASILEIRO\n1234567890\nCIDADE, MG '+control+'\nMG123456789'
clean,notes = admin.prepare(sample)
assert control not in clean and '1234567890' not in clean and 'MG123456789' not in clean
assert all(label in notes for label in (admin.MIRROR,admin.RENACH,admin.SEC))
assert sample in review.render('teste',sample,[])
assert 'ilegível' in cnhcheck.report(clean)
for label in ('CPF','Registro'):
    personal = label+': '+control
    clean,_ = admin.prepare(sample+'\n'+personal)
    assert personal in clean and clean.count(control)==1
    assert admin.prepare(sample+'\n## Página 2\n'+personal)[0].endswith(personal)
for body in (historic,classic,'Recibo'):
    test = body+'\nCIDADE, MG '+control+'\nMG123456789'
    assert admin.prepare(test)==(test,'')
test = sample+forms.fold('Local data emissão\n98765432108\nRegistro 98765432108','Outra leitura')
assert admin.prepare(test)[0].count('98765432108')==1
assert admin.prepare(international+'\nCódigo de segurança: '+control)[0].count(control)==0
print('Separação de identificadores de CNH e preservação dos campos pessoais OK')

mrz_line = 'I<BRA987654321<090'+'<'*12
front = '4d CPF 5 Nº REGISTRO 9 CAT HAB\n'
assert 'Registro provável **98765432109**' in cnhcheck.report(front+mrz_line)
assert 'coincide' in cnhcheck.report(front+'Registro 98765432109\n'+mrz_line)
assert 'Divergência' in cnhcheck.report(front+'Registro 98765432108\n'+mrz_line)
assert 'somente na leitura alternativa' in cnhcheck.report(front+forms.fold(mrz_line,'OCR'))
assert not cnhcheck.report(mrz_line)
for bad in (mrz_line[:-1],mrz_line.replace('090','091'),mrz_line.replace('9','O'),international):
    assert 'Registro provável' not in cnhcheck.report(front+bad)
assert 'Registro provável' not in cnhcheck.report(classic+'01/01/2015\n'+mrz_line)
assert 'Registro provável' not in cnhcheck.report(front+mrz_line+forms.fold(classic+'01/01/2012','OCR'))
assert cnhcheck.report(front+mrz_line+'\n## Página 2\n'+front).count('Registro provável')==1
print('CNH internacional — MRZ, dígitos, conflitos, alternativas e isolamento por página OK')

from unittest.mock import patch
import cnh_cor
from PIL import ImageDraw
canvas=Image.new('RGB',(640,420),'white')
draw=ImageDraw.Draw(canvas)
for x in range(150,315,15):
    draw.rectangle((x,140,x+9,159),fill=(200,50,50))
with patch.object(cnh_cor,'digits',return_value='98765432109') as reader:
    assert not cnh_cor.recover(canvas,'Fatura')
    assert not cnh_cor.recover(canvas,front+'Registro 98765432109')
    assert not cnh_cor.recover(canvas,classic+'01/01/2000')
    assert not reader.called
    assert cnh_cor.recover(canvas,front)==['98765432109']
    assert cnh_cor.recover(canvas.convert('L'),front)==[]
    reader.return_value='98765432108'
    assert not cnh_cor.recover(canvas,front)
red_row=forms.fold('Faixa vermelha · 98765432109','OCR direcionado da CNH · conferir no original')
assert 'Coincide' in cnhcheck.report(front+mrz_line+red_row)
assert 'Divergência' in cnhcheck.report(front+'Registro 98765432108'+red_row)
assert not cpfcheck.scan(front+red_row)
assert '98765432109' in cpfcheck.scan(front+red_row+'\nCPF 98765432109')
print('CNH — cor, controle de execução, divergência e isolamento de CPF OK')

child = header+'NOME\nANA SILVA\nFILIACAO\nJOSE DA SILVA\nVÁLIDA EM TODO O TERRITÓRIO NACIONAL 1234567890 MARIA CRUZ\n— PERMISSÃO'
entry = inteligente.family_entry(child,'- **Nome** Ana Silva')
assert entry==('ANA SILVA',['JOSE DA SILVA','MARIA CRUZ'])
entries={(1,'1'):entry,(2,'1'):('MARIA CRUZ',[]),(3,'1'):('LUIZ DA SILVA',[])}
linked=set()
assert 'MARIA CRUZ' in inteligente.family_links(entries,linked)[0] and linked=={1,2}
entries[4,'1']=('MARIA CRUZ',[])
assert not inteligente.family_links(entries,set())
assert not inteligente.family_entry(child+'\nFILIAÇÃO','- **Nome** Ana Silva')
print('Filiação entre CNHs, homônimos e sobrenomes isolados OK')

# Etapa 1. Rótulos próximos, cópia de análise e códigos de rodapé.
blur = classic.replace('REGISTRO','REGISTPO').replace('00000000000','98765432109')+'01/03/2014'
blur += '\nDiretor DETRAN MG 12345678909\nMG123456789'
checked=review.render('teste',blur,[])
assert '2006 a 2016' in checked and 'Registro **98765432109**' in checked and blur in checked
assert '12345678909' not in checked.split('## Transcrição')[0]
assert mc.labels('REGISTPO DE IMÓVEIS')=='REGISTPO DE IMÓVEIS'
digital=modern.replace('REGISTRO','REGISTR0').replace(' 987',' | | 987')
digital+='\nASSINADO DIGITALMENTE\nDEPARTAMENTO ESTADUAL DE TRÂNSITO\nLOCAL 98765432108\nMG123456789'
checked=review.render('teste',digital,[]).split('## Transcrição')[0]
assert 'Registro **98765432109**' in checked and '98765432108' not in checked
scrambled=('TERRITÓRIO NACIONAL PLASTIFICAR\n98765432109\nVALIDADE FILIAÇÃO 123.456.789-09\n'
           'MG123456789 98765432108 01/03/2014 02/03/2000')
def front_check(raw):
    return review.render('teste',raw,[]).split('## Transcrição')[0]
assert 'Possível registro **98765432109**' in front_check(scrambled)
for bad in (scrambled.replace('98765432109',both),scrambled+'\n99999999999',
            scrambled.replace('98765432109','CPF 98765432109'),
            scrambled.replace('TERRITÓRIO','DOCUMENTO'),scrambled.replace('789-09','789-08')):
    assert 'Possível registro' not in front_check(bad)
assert 'Possível registro' not in front_check(scrambled.replace('VALIDADE','## Página 2\nVALIDADE'))
print('Etapa 1 — títulos corrompidos, campos numerados e recuperação contextual OK')

import resumo_cnh as rc
assert rc.family(['FILIAÇÃO','ANA COSTA','LUIZ DA','SILVA','PERMISSÃO'])==['ANA COSTA','LUIZ DA SILVA']
assert rc.family(['FILIAÇÃO','ANA COSTA','LUIZ COST','VÁLIDA EM TODO O TERRITÓRIO NACIONAL 1234567890 A','ACC'])==['ANA COSTA','LUIZ COSTA']
assert not rc.family(['FILIAÇÃO','ANA COSTA','LUIZ COST','X','ACC'])
assert not rc.family(['FILIAÇÃO','ANA COSTA','ANA SILVA','JOSÉ SILVA','ACC'])
assert rc.summarize('Contrato de locação\nNOME\nANA LIMA')=='Contrato de locação\nNOME\nANA LIMA'
test_classic=header+'''ANA SOUZA  - NOME•
DOC.IDENTIDADE / ORG.EMISSOR UF MG
SSP
MG123456 DATA NASCIMENTO
CPF 22/10/1971
123.456.789-09
FILIAÇÃO
ANA LIMA
JOÃO LIMA
САТ.НАВ.
AD
N° REGISTRO VALIDADE 1° HABILITAÇÃO
98765432109 29/11/2018 30/09/1998
OBSERVAÇÕES
A EAR
ASSINATURA DO PORTADOR
LOCAL DATA EMISSÃO
CIDADE, MG 03/12/2013'''
summary=rc.summarize(test_classic).split('---')[0]
for value in ['**Nascimento** 22/10/1971','**Emissão** 03/12/2013','**Validade** 29/11/2018','**Primeira habilitação** 30/09/1998','**Categoria** AD','**Observações** A · EAR','SSP/MG','ANA LIMA / JOÃO LIMA']:
    assert value in summary,(value,summary)
test_current=header+'''3 DATA, LOCAL E UF DE NASCIMENTO
01/01/1990, CIDADE, MG
4a DATA EMISSÃO 4b VALIDADE ACC
01/01/2024 01/01/2030 D
4c DOC IDENTIDADE / ÓRG EMISSOR / UF
MG123456 SSP MC
4d CPF 5 Nº REGISTRO 9 CAT HAB
123.456.789-09 98765432109 B'''
summary=rc.summarize(test_current).split('---')[0]
for value in ['**Nascimento** 01/01/1990\n','**Naturalidade** CIDADE','**UF de nascimento** MG','**Categoria** B','UF a conferir','**Emissão** 01/01/2024']:
    assert value in summary,(value,summary)
print('Etapa 2 — filiação, datas, naturalidade, identidade, categoria e códigos OK')

import leitura
from types import SimpleNamespace
assert leitura.score('CPF 123.456.789-09\nNASCIMENTO 01/02/1990',65)>leitura.score('TERRITÓRIO NACIONAL',99)
assert leitura.score('')<leitura.score('A')
assert leitura.dates('31/02/2010 01/01/2001')=={'01/01/2001'}
gray=Image.new('RGB',(320,240),'gray')
assert leitura.monochrome(gray) and not leitura.monochrome(Image.new('RGB',(30,30),'red'))
assert leitura.enhance(gray).size==(960,720) and gray.size==(320,240)
pg=SimpleNamespace(get_size=lambda:(100,200),get_rotation=lambda:270)
obj=SimpleNamespace(get_bounds=lambda:(0,0,200,100),get_matrix=lambda:SimpleNamespace(a=200,b=0,c=0,d=100))
assert leitura.full_scan(pg,obj) and leitura.transformed(pg,obj)
pg.get_rotation=lambda:0
obj.get_bounds=lambda:(0,0,50,50)
assert not leitura.full_scan(pg,obj) and not leitura.transformed(pg,obj)
combined=leitura.combine('Principal','Original'+forms.fold('Outra','Alternativa'),'Incorporada')
assert forms.plain(combined).strip()=='Principal' and 'Outra' in combined and combined.count('<details>')==2
print('Etapa 3 — seleção, rotação de PDF, contraste e preservação das alternativas OK')

import separacao
sheet=Image.new('RGB',(1450,1000),'white')
pen=ImageDraw.Draw(sheet)
for x in (40,810):
    pen.rectangle((x,60,x+580,920),fill='#ededed',outline='black',width=12)
    pen.rectangle((x,60,x+580,175),fill='#424242')
assert [side for side,_ in separacao.boxes(sheet)]==['esquerda','direita']
assert [side for side,_ in separacao.boxes(sheet.rotate(90,expand=True))]==['superior','inferior']
assert not separacao.boxes(sheet.crop((0,0,725,1000)))
columns=Image.new('L',(1300,1000),255)
pen=ImageDraw.Draw(columns)
for y in range(50,950,38):
    for x in (50,720):
        pen.rectangle((x,y,x+520,y+7),fill=0)
assert not separacao.boxes(columns)
assert not separacao.boxes(Image.new('L',(500,500),255))
assert separacao.clean_copy(columns).size==columns.size
separated='## Página 1\n\n> Origem — Página original 1 · documento 1 · esquerda\nCPF 123.456.789-09\n\n## Página 2\n\n> Origem — Página original 1 · documento 2 · direita\nCPF 529.982.247-25'
combined=review.render('teste',separated,[])+ '\n## Leituras integrais para conferência\nCPF 111.444.777-35'
sections=list(inteligente.pages(combined))
assert len(sections)==2
for (page,body,summary),side,cpf in zip(sections,('esquerda','direita'),('12345678909','52998224725')):
    assert side in page and inteligente.evidence(body,summary)[0]=={('CPF',cpf)}
print('Etapa 4 — recortes, documento único, colunas e isolamento dos titulares OK')

import habilitacao as hab
assert set(hab.CODES)==set('ABCDEFGHIJKLMNOPQRSTUVX')|{'EAR'}
assert set(hab.CATEGORIES)=={'A','B','C','D','E','AB','AC','AD','AE','ACC'}
for code in hab.CODES:
    assert hab.interpret('OBSERVAÇÕES\n'+code,{})['Observações']==code
for category in hab.CATEGORIES:
    assert hab.interpret('CAT.HAB.\n'+category,{})['Categoria']==category
key_a='Lentes corretivas obrigatórias (A)'
key_ear='Atividade remunerada (EAR)'
assert hab.interpret('CAT.HAB. A\nOBSERVAÇÕES\nEAR',{})[key_a]==hab.ABSENT
assert hab.interpret('4a EMISSÃO 4b VALIDADE ACC\n01/01/2022 01/01/2032 D\nACC D\nB1 A1 D1',{})['Categoria']==hab.CHECK
assert hab.interpret('12 OBSERVAÇÕES\nA ; EAR ;',{})[key_ear]=='Sim'
assert hab.interpret('OBSERVAÇÕES\nEXERCE ATIV REMUNERADA',{})[key_ear]=='Sim'
assert hab.interpret('OBSERVAÇÕES\nASSINATURA DO PORTADOR\nA',{})[key_a]==hab.CHECK
assert hab.interpret('OBSERVAÇÕES\nA'+forms.fold('OBSERVAÇÕES\nB','Outra'),{})[key_a]==hab.CHECK
assert hab.interpret('OBSERVAÇÕES\nZ',{})['Código Z']==hab.CHECK
assert hab.interpret('ACC ACC',{})['Categoria']=='ACC'
assert hab.interpret('ACC CAT.HAB.',{})['Categoria']==hab.CHECK
assert 'Atividade remunerada (EAR)** Sim' in rc.summarize(test_classic)
assert 'Lentes corretivas obrigatórias (A)** Sim' in rc.summarize(test_classic)
assert 'Lentes corretivas' not in rc.summarize('Ficha comum\nOBSERVAÇÕES\nA EAR')
with TemporaryDirectory() as tmp:
    docs=[]
    for i,(year,cat,codes) in enumerate([(2021,'AB','A EAR'),(2016,'B','X'),(2016,'B','X')]):
        body=test_classic.replace('03/12/2013','03/12/'+str(year)).replace('\nAD\n','\n'+cat+'\n').replace('A EAR',codes)
        summary=rc.summarize(body).split('---')[0]
        path=Path(tmp)/f'{i}.md'
        path.write_text(review.render('exemplo','## Página 1\n'+body,[],'### Página 1\n'+summary),encoding='utf8')
        docs.append(path)
    path,errors=inteligente.run(docs)
    output=path.read_text(encoding='utf8').split('## Conteúdo do arquivo')[0]
    assert not errors and 'Cópias idênticas' in output and output.count('Nova emissão')==1
    assert output.index('03/12/2016')<output.index('03/12/2021')
    assert 'B → AB' in output and 'Atividade remunerada (EAR) — Sim' in output
print('Etapa 5 — códigos, categorias, duplicatas e histórico OK')
assert hab.interpret('CAT.HAB. A'+forms.fold('CAT.HAB. B','Alternativa'),{})['Categoria']==hab.CHECK
with TemporaryDirectory() as tmp:
    siblings=[]
    for i,(name,cpf) in enumerate([('ANA SILVA','123.456.789-09'),('LUIZ SILVA','529.982.247-25')]):
        page=child.replace('ANA SILVA',name)+'\nCPF '+cpf
        path=Path(tmp)/f'{i}.md'
        path.write_text(review.render('teste','## Página 1\n'+page,[],'### Página 1\n- **Nome** '+name),encoding='utf8')
        siblings.append(path)
    report,errors=inteligente.run(siblings)
    assert not errors and 'Filiação coincidente' in report.read_text(encoding='utf8')
print('Filiação compartilhada e divergência entre categorias OK')

import validade
from datetime import date,timedelta
ref=date(2026,12,30)
def reminder(delta):
    return validade.notice(header+'VALIDADE\n'+(ref+timedelta(days=delta)).strftime('%d/%m/%Y'),today=ref)
assert not reminder(31)
assert 'faltam 30 dias' in reminder(30) and 'amanhã' in reminder(1) and 'hoje' in reminder(0)
assert 'art. 162' in reminder(-30) and 'Já passaram' in reminder(-31)
assert 'identificação' in reminder(-1)
assert not validade.notice('FATURA\nRG\nVencimento 01/01/2020',today=ref)
assert not validade.notice(header+'NASCIMENTO 01/01/1980\nDATA EMISSÃO 01/01/2010',today=ref)
assert 'inconclusiva' in validade.notice(header+'VALIDADE 31/02/2020',today=ref)
assert 'inconclusiva' in validade.notice(header+'VALIDADE 01/01/2020'+forms.fold('VALIDADE 02/01/2020','Outra'),today=ref)
other=validade.notice('CARTEIRA PROFISSIONAL\nVálida até 01/01/2020',today=ref)
assert 'terminou' in other and 'dirigir' not in other
assert '29/11/2018' in validade.notice(test_classic,today=ref)
assert not validade.notice(test_current,today=ref)
print('Validade — prazos, datas conflitantes, boletos e outras carteiras OK')
with TemporaryDirectory() as tmp:
    test_file=Path(tmp)/'documento.md'
    test_file.write_text(review.render('teste',test_classic,[]),encoding='utf8')
    assert 'validade impressa terminou' in test_file.read_text(encoding='utf8')
    out,fail=inteligente.run([test_file])
    assert not fail and 'Validade das vias apresentadas' in out.read_text(encoding='utf8')

# Etapa 1 — a mesma leitura repetida não multiplica as pendências.
with TemporaryDirectory() as tmp:
    inputs=[]
    for i,alt in enumerate(('23/11/2018','29/97/2018','23/11/2018')):
        f=Path(tmp)/f'via{i}.md'
        other=forms.fold('VALIDADE '+alt,'Outra leitura')
        raw=test_classic+other+other
        f.write_text(review.render('teste',raw,[]),encoding='utf8')
        inputs.append(f)
    report,fail=inteligente.run(inputs)
    top=report.read_text(encoding='utf8').split('## Arquivos')[0]
    assert not fail and 'Campos com possíveis divergências — 1' in top,top
    assert 'Leituras descartadas — 1' in top and '29/97/2018' in top,top
    assert top.count('23/11/2018')==1 and '29/11/2018' in top,top
    assert 'Arquivo 03' not in top
print('Markdown Inteligente — contadores e cópias OK')

# Etapa 2 — cálculo, repetição, ausência e leitura têm significados distintos.
assert inteligente.reading_status('Observações',inteligente.habilitacao.CHECK,'OBSERVAÇÕES')=='[NÃO LIDO]'
assert inteligente.reading_status('Observações',inteligente.habilitacao.CHECK,'NOME')=='[NÃO LOCALIZADO]'
assert inteligente.reading_status('Categoria',inteligente.habilitacao.CHECK,'CAT.HAB.')=='[NÃO LIDO]'
assert '[DIVERGENTE] [CONFERIR]' in top and '[DESCARTADO]' in top and '[PROVÁVEL]' in top
with TemporaryDirectory() as tmp:
    docs=[]
    for i,content in enumerate(('CPF: 123.456.789-09','CPF: 123.456.789-09','Outro texto\nCPF: 123.456.789-09')):
        f=Path(tmp)/f'doc{i}.md'
        f.write_text(content,encoding='utf8')
        docs.append(f)
    for count in (2,3):
        result,fail=inteligente.run(docs[:count])
        head=result.read_text(encoding='utf8').split('## Conteúdo do arquivo')[0]
        assert not fail and '[VALIDADO]' in head and '[VENCIDO]' not in head
        assert ('[VALIDADO] [COINCIDENTE] CPF' in head)==(count==3)
        assert '## Como interpretar os marcadores' in head
print('Markdown Inteligente — marcadores por campo e legenda OK')

# Etapa 3 — a fonte acompanha o valor e o nome nunca é chave de identidade.
with TemporaryDirectory() as tmp:
    def perfis(*texts):
        inputs=[]
        for i,text in enumerate(texts):
            f=Path(tmp)/f'perfil{i}.md'
            f.write_text(text,encoding='utf8')
            inputs.append(f)
        out,errors=inteligente.run(inputs)
        assert not errors
        return out.read_text(encoding='utf8').split('## Conteúdo do arquivo')[0]
    ana='Nome: Ana Silva\nCPF: 123.456.789-09'
    outra='Nome: Ana Silva\nCPF: 529.982.247-25'
    empresa='Razão social: Exemplo LTDA\nCNPJ: 11.222.333/0001-81'
    result=perfis(ana,outra,empresa)
    assert result.count('### Ana Silva · CPF')==2 and 'Sem vínculo' not in result
    assert '## Dados por empresa' in result and '### Exemplo LTDA' in result
    result=perfis(ana,ana+'\nTelefone: 3133334444','Texto sem identificador')
    assert result.count('### Ana Silva')==1 and 'Arquivo 01, Arquivo 02' in result
    assert 'Arquivo 03' in result.split('## Sem vínculo')[1]
    result=perfis(ana,ana.replace('Ana','Beatriz'))
    assert '### Nome divergente' in result and '[DIVERGENTE]' in result
    result=perfis(ana+'\n'+outra.replace('Ana','Beatriz')+'\n'+empresa)
    assert '### Ana Silva\n\n- CPF 123.456.789-09' in result
    assert '### Beatriz Silva\n\n- CPF 529.982.247-25' in result
    assert '### Exemplo LTDA' in result
    result=perfis('Nome: Ana Silva','Nome: Ana Silva\nDocumento sem CPF')
    assert '## Dados por pessoa' not in result and '## Sem vínculo' in result
print('Markdown Inteligente — perfis, empresas, homônimos e páginas mistas OK')

# Etapa 4 — compactar só a apresentação de lotes, mantendo a trilha de auditoria.
with TemporaryDirectory() as tmp:
    base=Path(tmp)
    alt=forms.fold('RUIDO_TESTE','Leitura alternativa (Tesseract)')
    extra=forms.fold('COMPLEMENTO_TESTE','Segunda leitura do formulário')
    raw='## Página 1\nTexto original'+alt+extra+'\n## Página 2\nOutra página'
    complete=review.render('original.pdf',raw,['Data divergente — conferir.',
        'Conferir grafia ou números — Vision «ANA» / Tesseract «ANNA»'])
    original=base/'original.md'
    original.write_bytes(complete.replace('\n','\r\n').encode('utf8'))
    copy=base/'copia.md'
    copy.write_bytes(original.read_bytes())
    result,errors=inteligente.run([original,copy])
    data=result.read_text(encoding='utf8')
    assert not errors and 'RUIDO_TESTE' not in data and 'COMPLEMENTO_TESTE' in data
    assert 'Outra página' in data and 'Data divergente' in data and 'ANNA' in data
    assert data.count('## Conteúdo do arquivo')==1 and 'Cópias idênticas' in data
    assert all(f.read_bytes()==original.read_bytes() for f in result.parent.glob('0[12]*.md'))
    result,errors=inteligente.run([original])
    assert complete in result.read_text(encoding='utf8')
    assert inteligente.compact_source(alt)==alt
    assert 'RUIDO_TESTE' in inteligente.compact_source(review.render('teste',alt,[]))
    archive='# teste.zip\n\nItens com texto — 1 de 2\n\n## Pendências do ZIP\n\n- Falhou\n\n## Item ZIP A\n\n'+complete+'\n---\n\n'+review.FOOTER+'\n'
    compact=inteligente.compact_source(archive)
    assert 'Falhou' in compact and 'Texto original' in compact and 'RUIDO_TESTE' not in compact
print('Markdown Inteligente — compactação, arquivos individuais, ZIP e cópias OK')

# Etapa 5 — distinguir a via vencida da data exata e de uma hipótese de recorte.
def conflito_data(principal,outra):
    return header+'VALIDADE '+principal+forms.fold('VALIDADE '+outra,'Outra')
past=conflito_data('01/01/2020','02/01/2020')
assert 'via vencida em todas' in validade.notice(past,today=ref)
for last in ('30/12/2026','01/01/2030'):
    assert 'vencida' not in validade.notice(conflito_data('01/01/2020',last),today=ref)
invalid=conflito_data('01/97/2020','01/07/2020')
assert '[PROVÁVEL] 01/07/2020' in validade.notice(invalid,today=ref)
def recorte_obs(c):
    return forms.fold('Código candidato · '+c,'Recorte das observações da CNH')
for c in ('A','X'):
    values=hab.interpret('OBSERVAÇÕES\nASSINATURA'+recorte_obs(c),{})
    assert '[PROVÁVEL] '+c in values['Observações']
    assert values['Atividade remunerada (EAR)']==hab.CHECK
assert hab.interpret('OBSERVAÇÕES\nASSINATURA'+recorte_obs('A')+recorte_obs('X'),{})['Observações']==hab.CHECK
with TemporaryDirectory() as tmp:
    doc=Path(tmp)/'teste.md'
    doc.write_text(review.render('teste',past,[]),encoding='utf8')
    out,fail=inteligente.run([doc])
    assert not fail and '[VENCIDO] [CONFERIR]' in out.read_text(encoding='utf8')
print('Markdown Inteligente — observações e datas divergentes OK')

# Fechamento — proximidade só ordena alternativas já presentes.
choices=[date(2019,4,9),date(2019,4,3)]
hint=validade.disputed(choices,'10/04/2014','')
assert '[PROVÁVEL] 09/04/2019' in hint and '03/04/2019' in hint
for issued,body in [('10/04/2014','2ª VIA'),('10/04/2014','PPD'),('',''),('01/03/2014','')]:
    assert '[PROVÁVEL]' not in validade.disputed(choices,issued,body)
assert '[PROVÁVEL]' not in validade.disputed(choices,'06/04/2014','')
assert '[PROVÁVEL]' in validade.disputed([date(2033,6,2),date(2033,6,10)],'03/06/2023','')
for code in ('A','X'):
    parsed=hab.interpret('OBSERVAÇÕES\nASSINATURA'+recorte_obs(code),{})
    shown=dict(hab.observation_fields(parsed))
    assert shown['Observações']==code and shown['Interpretação']==hab.CODES[code]
    assert '[PROVÁVEL]' in shown['Confirmação das observações']
    assert shown[key_ear]=='Não confirmada' and key_a not in shown
example=review.render('teste','## Página 1\n'+test_classic,[])
assert '## Transcrição bruta (auditoria)' in example
assert list(inteligente.pages(example))==list(inteligente.pages(example.replace('Transcrição bruta (auditoria)','Transcrição')))
assert '### Transcrição bruta (auditoria)' in inteligente.compact_source(example)
print('Coerência temporal, observações e auditoria OK')

# Listas técnicas — selecionar por cobertura e integridade, sem motor preferencial.
def log_sample(host,clock):
    return '\n'.join(f'{i}.{host}   {clock}' for i in range(4))
good=log_sample('cdn.example.org','12:34:56')
bad=log_sample('cdn.example.org','12:34:76')+' palavras soltas sem valor adicional'
broken=log_sample('cdn:example:org','12:34:56')
for other in (bad,broken,good.replace('12:34:56',''),good.replace('cdn.example.org','')):
    for pair in ([(good,0),(other,100)],[(other,100),(good,0)]):
        scores=leitura.selection_scores(pair)
        assert pair[scores.index(max(scores))][0]==good
assert leitura.technical_signals('00:00:00 23:59:59 24:00:00 01:60:00 12:00:60')==(0,2,3)
for candidates in ([(test_classic,70),(test_current,82)],[(test_classic,35),(good,80)],
                   [('Texto livre 11:00:00',80),('',0)]):
    assert leitura.selection_scores(candidates)==[leitura.score(*item) for item in candidates]
print('Seleção de leituras técnicas e preservação da pontuação documental OK')

# Leituras normalizadas — coordenadas relativas a cada variante, sem alterar dígitos.
import ocr_reading as ocr
regions=[dict(text='09:00:00',confidence=.8,x=.6,y=.15,h=.1),
         dict(text='exemplo.org',confidence=.4,x=.1,y=.15,h=.1),
         dict(text='00012',confidence=None,x=.2,y=.8,h=.1)]
for engine in ('Apple Vision','RapidOCR'):
    result=ocr.from_regions(engine,regions,(1000,500))
    assert result.engine==engine and result.text=='exemplo.org  09:00:00\n00012'
    assert result.confidence==60 and result.lines[-1][0].confidence is None
    assert result.lines[0][0].w is None
    assert ocr.from_regions(engine,[],(1,1)).candidate()==('',0)
tsv='header\n5\t1\t1\t1\t1\t1\t100\t50\t200\t50\t40\texemplo.org\n5\t1\t1\t1\t1\t2\t600\t50\t100\t50\t80\t09:00:00\n5\t1\t1\t1\t2\t1\t200\t375\t100\t50\t-1\t00012'
record=ocr.from_tsv(tsv,'PSM 6',(1000,500))
assert record.engine=='Tesseract' and record.variant=='PSM 6'
assert record.candidate()==('exemplo.org 09:00:00\n00012',60)
assert record.lines[0][0]==ocr.Fragment('exemplo.org',40,.1,.15,.1,.2)
assert record.lines[1][0].confidence is None
assert 'RapidOCR L1' in review.compare('MARILA DA SILVA','MARILIA DA SILVA','RapidOCR')[0]
assert 'RapidOCR' in quality.differences('50 dias','60 dias','RapidOCR')[0]
print('Vision, RapidOCR e Tesseract — formato, linhas, origem e confiança OK')

# A ausência de uma célula não pode deslocar o restante da lista.
def lista_ocr(values, x):
    return ocr.from_regions('RapidOCR',[
        dict(text=v,confidence=.9,x=x,y=.1+i*.2,h=.04)
        for i,v in enumerate(values) if v],(800,600))
hosts=lista_ocr(['a.example',None,'c.example','a.example'],.1)
clocks=lista_ocr(['09:00:00','09:00:01','09:00:02','09:00:03'],.7)
extra=lista_ocr(['24.de','99:00:01','09:00:12',None],.7)
rows=leitura.compare_rows([hosts,clocks,extra])
assert [r[0] for r in rows]==['a.example','—','c.example','a.example']
assert rows[1][1]=='09:00:01' and 'horário divergente (09:00:12)' in rows[2][-1]
assert not leitura.compare_rows([hosts,clocks,lista_ocr(['CPF','NOME'],.1)])
assert not leitura.compare_rows([hosts])
print('Comparação por posição, lacunas, divergências e proteção de formulários OK')

# Tentativas repetidas de um motor não superam dois motores independentes.
from dataclasses import replace
def coluna_motor(engine,valor,score):
    return ocr.from_regions(engine,[dict(text=valor,confidence=score,x=.1,y=.1+i*.2,h=.04)
                                    for i in range(4)],(800,600))
weak=coluna_motor('Tesseract','abc.example',.74)
strong=coluna_motor('Tesseract','abc.example',.87)
vision=coluna_motor('Apple Vision','abd.example',.95)
rapid=replace(vision,engine='RapidOCR')
assert 'único mecanismo' in leitura.compare_rows([strong,weak,clocks])[0][-1][0]
assert not any('domínio' in msg for msg in leitura.compare_rows([strong,strong,clocks])[0][-1])
winner=leitura.compare_rows([strong,strong,weak,vision,rapid,clocks])[0]
assert winner[0]=='abd.example' and 'abc.example' in winner[-1][0]
assert leitura.compare_rows([strong,weak,vision,clocks])[0][0]=='abc.example'
assert leitura.compare_rows([strong,replace(vision,engine='Tesseract'),vision,clocks])[0][0]=='abd.example'
print('Voto por motor, abstenção, empate e confiança limitada OK')

# Redução de alertas sem apagar alternativas ou tratar confiança como certeza.
noise=coluna_motor('Tesseract','xyz.example',.25)
clean=[strong,replace(strong,variant='contraste'),noise,clocks]
table=leitura.comparison_table(clean)
assert '[CONFERIR]' not in table and 'xyz.example' in table and 'auditoria' in table
assert 'domínio divergente' in leitura.comparison_table([strong,strong,replace(noise,engine='RapidOCR'),clocks])
assert 'domínio divergente' in leitura.comparison_table([strong,noise,clocks])
assert 'confiança limitada' in leitura.comparison_table([strong,coluna_motor('Tesseract','abc.example',.82),clocks])
assert 'horário em uma única leitura' in leitura.comparison_table([strong,strong,coluna_motor('Tesseract','10:15:30',.89)])
assert 'horário divergente' in leitura.comparison_table([*clean,coluna_motor('Tesseract','11:12:13',.1)])
print('Triagem de alertas, conflitos e preservação de alternativas OK')

# Coincidência visual não autoriza substituir o domínio.
for left,right in [('torne.example','tome.example'),('fila.example','flla.example'),
                   ('c0de.example','code.example')]:
    assert leitura.visual_groups([(left,1),(right,2)])==[{left:[1],right:[2]}]
assert not leitura.visual_groups([('fila.example',1),('flla.test',2)])
weak_icon=ocr.Fragment('X',20,.01,.3,.04,.02)
mixed=replace(vision,lines=tuple((weak_icon,*line) if i==1 else line for i,line in enumerate(vision.lines)))
checks=leitura.compare_rows([mixed,rapid,clocks])
assert [i for i,r in enumerate(checks) if 'domínio em linha de baixa confiança' in r[-1]]==[1]
print('Confiança por ocorrência e grafias semelhantes OK')

# Telas com temas opostos e proteção contra documentos e fundos vazios.
for bg,fg,theme in [(35,220,'escuro'),(235,20,'claro')]:
    screen=Image.new('L',(600,320),bg)
    draw=ImageDraw.Draw(screen)
    for y in range(30,300,50):
        draw.line((0,y,599,y),fill=fg)
        draw.text((25,y+8),'portal.example 12:04:20',fill=fg)
    assert leitura.screen_theme(screen,['Menu principal'])==theme
    assert leitura.screen_theme(screen,['CPF NOME REGISTRO']) is None
    assert leitura.screen_theme(screen,['']) is None
    if theme=='escuro':
        assert leitura.light_background(screen).getpixel((0,0))>220
        assert screen.getpixel((0,0))==bg
assert leitura.screen_theme(Image.new('L',(600,320),30),['Menu']) is None
print('Capturas claras, escuras e proteção de documentos OK')
inverted_variant='PSM 3 · modo escuro com fundo invertido'
dark_host=replace(coluna_motor('Tesseract','abd.example',.99),variant=inverted_variant)
dark_clock=replace(coluna_motor('Tesseract','12:05:01',.96),variant=inverted_variant)
old_clock=coluna_motor('Tesseract','12:05:07',.60)
fallback=leitura.compare_rows([strong,old_clock,dark_host,dark_clock])
assert fallback[0][:2]==('abc.example','12:05:01')
assert 'horário divergente (12:05:07)' in fallback[0][-1]
assert 'domínio divergente (abd.example)' in fallback[0][-1]

import rede
assert list(rede.extract('192.0.2.1:443 [2001:db8::a]:53'))==[
    ('IPv4','192.0.2.1'),('Porta','443'),('IPv6','2001:db8::a'),('Porta','53')]
assert list(rede.extract('2001:db8::1:443 ::ffff:192.0.2.4 ::1'))==[
    ('IPv6','2001:db8::1:443'),('IPv6','::ffff:192.0.2.4'),('IPv6','::1')]
assert list(rede.extract('MAC 02:ab:cd:00:11:22 02-AB-CD-00-11-22 02ab.cd00.1122'))==[
    ('MAC','02:ab:cd:00:11:22'),('MAC','02-AB-CD-00-11-22'),('MAC','02ab.cd00.1122')]
assert list(rede.extract('porta 65535 TCP/443 53/udp dport=65536'))==[
    ('Porta','65535'),('Porta','443'),('Porta','53'),('Porta [CONFERIR]','65536')]
assert list(rede.extract('https://user:pass@host.example:8443/a?token=x#frag'))==[
    ('URL','https://host.example:8443/a'),('Porta','8443')]
assert list(rede.extract('https://[2001:db8::1]/docs.'))==[('URL','https://[2001:db8::1]/docs')]
assert not list(rede.extract('1.2.3.4.5 999.1.2.3 2001::a::b 12:34:56 23:59:59 12.345.678/0001-90 123.456.789-00 03/05/2020'))
assert not list(rede.extract('www.teste www.exemplo.org',table=True))
assert not rede.lines('<details>192.0.2.1</details>')
print('Endereços de rede, portas, MAC, URLs e exclusões OK')
damaged='MAC @2:AB:CD:34:56:78'
assert 'Alternativa' not in rede.lines(damaged)[0]
assert 'Alternativa [CONFERIR] `02:AB:CD:34:56:78`' in rede.lines(damaged+forms.fold('MAC 02:AB:CD:34:56:78','Tesseract'))[0]
assert 'Alternativa' not in rede.lines(damaged+forms.fold('MAC 02:AB:CD:34:56:78\nMAC 12:AB:CD:34:56:78','Tesseract'))[0]

import tabelas
def sample_table(data):
    return ocr.from_regions('RapidOCR',[
        dict(text=v,x=.05+j*.32,y=.09+i*.09,w=.16,h=.04,confidence=.9)
        for i,row in enumerate(data) for j,v in enumerate(row) if v],(900,600))
sample=sample_table([['Item','Qtd','Valor'],['A|B','','12,00'],['X','2','3'],['X','2','3']])
rendered=tabelas.render([sample])
assert r'| A\|B | — | 12,00 |' in rendered and rendered.count('| X | 2 | 3 |')==2
assert not tabelas.render([sample_table([['uma linha']]*5)])
assert not tabelas.render([sample_table([['um','dois']]*2)])
assert not tabelas.render([sample_table([['CNH','CARTEIRA NACIONAL DE HABILITAÇÃO'],['CPF','VALIDADE'],['REGISTRO','HABILITAÇÃO']])])
assert not tabelas.render([ocr.from_regions('Apple Vision',[dict(text='abc',x=.1,y=.5,h=.01)]*8,(800,600))])
print('Tabelas posicionais, lacunas, duplicatas e proteção de CNH OK')

import sobreposicao as overlap
def captured(name,keys,kind='log',day='24/12/2026'):
    return name,kind,overlap.days(day),[(str(i),key,'11:30:10' if kind=='log' else '')
        for i,key in enumerate(keys,1)]
keys=['alfa.example','beta.example','gama.example','delta.example']
left=captured('A',['inicio.example']+keys)
right=captured('B',keys+['fim.example'])
assert '4 linhas' in overlap.report([right,left])[0]
assert not overlap.report([left,captured('B',keys,day='25 de dezembro de 2026')])
assert not overlap.report([left,captured('B',keys[-2:])])
assert not overlap.report([left,captured('B',keys[::-1])])
assert not overlap.report([captured('A',keys[:1]*5),captured('B',keys[:1]*4)])
assert not overlap.report([left,('B','log',set(),[(n,k,'12:30:10') for n,k,t in right[3]])])
assert overlap.report([captured('A',keys,'texto'),captured('B',keys,'texto')])
assert 'linhas 2–5' in overlap.report([captured('A',['titulo','inicio']+keys,'tabela'),
    captured('B',['titulo']+keys+['fim'],'tabela')])[0]
print('Sobreposição por sequência, ordem inversa, cabeçalhos e exclusões OK')

import cronologia
events=cronologia.collect('A','2026-12-25T01:30:00 fim\n24/12/2026 21:00:00 inicio\n31/02/2026 12:00:00 dia impossivel\n24/12/2026 25:00:00 hora impossivel','')
timeline='\n'.join(cronologia.render(events,[]))
assert timeline.index('inicio')<timeline.index('fim')<timeline.index('Data ou horário a conferir')
assert '2 sem posição segura' in timeline
a=events[0]
b=replace(a,ref=('B','1'))
c=replace(a,ref=('C','1'))
assert '2 repetições agrupadas' in cronologia.render([a,b,c],[(a.ref,b.ref),(b.ref,c.ref)])[0]
assert '0 repetições agrupadas' in cronologia.render([a,b],[])[0]
for alt in (replace(b,text='outro'),replace(b,day=None),replace(b,issues='horário divergente'),replace(b,clock='01:31:00')):
    assert '0 repetições agrupadas' in cronologia.render([a,alt],[(a.ref,b.ref)])[0]
assert not cronologia.collect('A','<details>2026-12-24 01:00:00 A\n2026-12-24 02:00:00 B</details>','')
print('Cronologia, datas inválidas, conflitos e origens preservadas OK')

# A inversão é outra tentativa do mesmo motor. Só remover o alerta de leitura
# única quando ambas as leituras forem fortes e não houver alternativa.
same_dark=replace(strong,variant=inverted_variant)
assert 'domínio em uma única leitura' in leitura.comparison_table([strong,clocks])
assert 'domínio em uma única leitura' not in leitura.comparison_table([strong,same_dark,clocks])
assert 'domínio em uma única leitura' in leitura.comparison_table([strong,replace(weak,variant=inverted_variant),clocks])
assert 'domínio divergente' in leitura.comparison_table([strong,same_dark,vision,clocks])
alertas=list(inteligente.technical_alerts('domínio divergente (b.example), grafia semelhante a c.example, horário não lido, hora inválida 27:00:00'))
assert alertas==[(True,'domínio divergente (b.example) · grafia semelhante a c.example'),
                 (False,'horário não lido · hora inválida 27:00:00')]
print('Triagem por campo sem perda de motivos e alternativas OK')
