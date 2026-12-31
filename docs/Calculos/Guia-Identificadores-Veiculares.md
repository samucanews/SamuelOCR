# Número do CRV, códigos de segurança e motor

A etapa 4.5 faz triagem por rótulo, posição e formato. Não calcula dígitos, não consulta cadastros e não comprova autenticidade.

## Interpretação

- **Número do CRV**. O perfil de 12 dígitos preserva zeros iniciais. A [Resolução CONTRAN 512/2014, art. 2º](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao512-2014.pdf#page=2) descreve a numeração dos impressos. O número de série no alto de um CRLV em papel não identifica o CRV. No CRLV-e, procurar o campo específico. Se houver asteriscos, manter a indicação de máscara.
- **Segurança**. Separar os rótulos do CRV, CRLV-e e CLA. O [DetranRS](https://www4.detran.rs.gov.br/codigo-de-seguranca-do-crv) descreve o código de 11 dígitos do CRV e duas disposições no papel. O recorte sem rótulo cobre o caso de linhas sobrepostas no alto à direita em um CRV reconhecido. Um número isolado em outra região não basta. Os resumos indicam tipo e origem. A transcrição e as alternativas individuais podem conter o valor completo. Proteja os arquivos ao compartilhar.
- **Motor**. O aplicativo busca uma sequência ao lado do rótulo ou na linha de valores. Separa placa e exercício nos formulários em colunas. Conserva hífens e asteriscos internos. A faixa de 6 a 16 caracteres alfanuméricos com pelo menos três algarismos é uma heurística do OCR. Leituras com menos de nove caracteres podem estar incompletas. Não existe aqui uma regra de validação por fabricante.

## Exemplos fictícios

| Entrada | Resultado esperado |
| --- | --- |
| Número do CRV 009876543210 | Preservar os dois zeros |
| Número do CRV *** | Indicar máscara, sem completar o número |
| Código de segurança do CLA seguido de 11 dígitos | Identificar o tipo e não usar o código como CPF ou RENAVAM |
| MOTOR XXA*0123456* | Preservar a sequência com os asteriscos |

Com coordenadas suficientes, a releitura usa recortes temporários com ajustes de contraste. Falta de rótulo, cortes, mudanças de diagramação, assinaturas e sobreposição da impressão podem impedir a recuperação. Se houver alternativas diferentes, confira os caracteres no documento. O campo de segurança pode exigir conferir vários recortes na auditoria.

[Implementação](../../core/identificadores_veiculares.py) · [Testes com dados fictícios](../../tests/test_identificadores_veiculares.py)
