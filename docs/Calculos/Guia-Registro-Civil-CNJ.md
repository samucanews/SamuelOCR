# Matrícula de registro civil — estrutura e cálculo dos dígitos verificadores

O SamuelOCR usa a matrícula para separar livro, folha e termo de certidões de nascimento, casamento e óbito. A conferência é local. A compatibilidade dos dígitos não comprova autenticidade, titularidade ou existência do registro.

## Fontes

- [CNJ — artigo 473, na redação do Provimento 182/2024](https://atos.cnj.jus.br/atos/detalhar/5751) define as posições e os tipos de livro.
- [Central de Informações do Registro Civil — manual técnico, versão 2.7 (PDF)](https://sistema.registrocivil.org.br/manuais/carga_registros_webservice_v2.7.pdf#page=104) apresenta os multiplicadores e o exemplo de cálculo. Procure por “Número da Matrícula”.
- [Sirc — matrícula e tipos de livro](https://sirc.gov.br/guias/guia-sirc-cartorios/disposicoes-gerais/matricula-e-tipos-de-livro-de-registro/) explica os registros antigos com XX.

## Estrutura de 32 posições

Exemplo técnico com os grupos separados conforme o CNJ.

`001883 01 55 1987 1 00018 050 0000566 65`

| Posições | Campo | Exemplo |
|---|---|---|
| 1–6 | Código Nacional da Serventia | 001883 |
| 7–8 | Acervo (01 indica acervo próprio) | 01 |
| 9–10 | Serviço de registro civil | 55 |
| 11–14 | Ano do registro | 1987 |
| 15 | Tipo de livro | 1 |
| 16–20 | Livro | 00018 |
| 21–23 | Folha | 050 |
| 24–30 | Termo | 0000566 |
| 31–32 | Verificadores | 65 |

Preserve os zeros à esquerda. O ano identifica o registro e pode diferir do ano do fato ou da emissão da certidão.

| Código | Livro | Ato |
|---|---|---|
| 1 | A | Nascimento |
| 2 | B | Casamento |
| 3 | B Auxiliar | Casamento religioso com efeito civil |
| 4 | C | Óbito |
| 5 | C Auxiliar | Natimorto |
| 6 | D | Registro de proclamas |
| 7 | E | Demais atos do registro civil |

## Cálculo pelo módulo 11

1. Separe os 30 primeiros dígitos. Multiplique cada um pelo peso correspondente, de 31 a 2, da esquerda para a direita.
2. Some os produtos, multiplique a soma por 10 e obtenha o resto da divisão por 11. Se o resto for 10, use 1. Nos demais casos, use o próprio resto.
3. Acrescente o primeiro dígito calculado à base. Repita com os 31 dígitos e pesos de 32 a 2.
4. Compare o par calculado com as posições 31 e 32 da leitura original.

| Etapa | Soma ponderada | Soma × 10 | Resto por 11 | Dígito |
|---|---:|---:|---:|---:|
| Primeiro | 1501 | 15010 | 6 | 6 |
| Segundo | 1601 | 16010 | 5 | 5 |

O resultado é `65`. Se os dígitos divergirem, confira a matrícula inteira. Um erro na base também altera o resultado. Para registros antigos com `XX`, o programa informa que não houve conferência numérica.

## Implementação e teste

A função [dv em registro_civil.py](../../core/registro_civil.py) recebe a base como texto. Para reproduzir o exemplo, execute o trecho abaixo em Python dentro da pasta `core`.

```python
from registro_civil import dv, report

matricula = "00188301551987100018050000056665"
assert dv(matricula[:30]) == matricula[30:] == "65"
print(report(matricula))
```

Os [testes automatizados](../../core/testes.py) cobrem os sete tipos de livro, leituras alternativas, quebras de linha, divergências e XX. O resumo mantém as leituras separadas quando há mais de uma matrícula. Para uma certidão antiga sem matrícula padronizada, confira livro, folha e termo diretamente no documento.
