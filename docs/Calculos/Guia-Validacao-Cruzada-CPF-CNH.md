# SamuelOCR — Validação cruzada de CPF e registro da CNH

Referência da versão 4.0-alpha.6.1 para macOS e Windows.

## Por que cruzar os campos

O CPF e o registro da CNH têm 11 dígitos. Uma mesma sequência pode passar nos dois cálculos de módulo 11, mesmo com pesos e regras diferentes. Por isso, o SamuelOCR registra separadamente **onde o número foi lido** e **quais cálculos ele satisfaz**. A compatibilidade matemática não comprova titularidade, autenticidade ou validade da habilitação.

## Como o programa decide

1. Em cada página reconhecida como CNH, examine a leitura principal e as alternativas. Preserve os zeros à esquerda.
2. Localize os campos pelos rótulos e pela ordem das colunas no texto. Se o cabeçalho indicar registro antes de CPF, acompanhe essa ordem. A posição do primeiro número encontrado, sozinha, não determina sua função.
3. Reúna os candidatos da página antes de decidir. Uma repetição sem rótulo em outra leitura não transforma o registro em um segundo CPF.
4. Aplique os dois validadores a cada candidato. Compare os resultados com os campos identificados.
5. Registre divergências no Markdown e preserve a transcrição original. Quando houver dúvida, peça a conferência da página e do campo antes de usar o número em contrato.

## Decisões em casos de dúvida

| Evidência na mesma página | Resultado no Markdown |
|---|---|
| Passa nos dois cálculos e aparece apenas no campo de registro | Mantém o registro, retira o número dos candidatos a CPF e explica a coincidência. |
| Passa nos dois cálculos e aparece apenas no campo CPF | Mantém o CPF e avisa que também passa no cálculo de registro. |
| Passa nos dois cálculos sem rótulo seguro | Indica campo incerto e pede conferência. |
| O mesmo número aparece nos dois campos | Sinaliza rótulos conflitantes. Confira ambos no original, inclusive se um resumo exibir o número. |
| O número passa apenas no cálculo do outro campo | Alerta sobre a divergência sem trocar os campos automaticamente. |
| O mesmo número aparece em outra página | Reavalia o contexto daquela página de forma independente. |

## Região fiscal e UF de emissão

O nono dígito do CPF corresponde à região fiscal do endereço informado no cadastro inicial, conforme a [Receita Federal](https://www.gov.br/receitafederal/pt-br/assuntos/educacao-fiscal/educacao-fiscal/publicacoes/folhetos/cpf.pdf). Algumas regiões abrangem várias UFs. O dígito 6 corresponde a Minas Gerais.

A pessoa pode ter feito o CPF em uma região e emitido a CNH em outra. Quando o CPF passa no cálculo e há uma UF de emissão identificável, a comparação fornece contexto. **A UF nunca decide sozinha, invalida um CPF ou altera seus dígitos.** Sem UF segura, omita a comparação. A UF do órgão emissor da identidade pode ser diferente da UF da CNH.

## Exemplo sintético reproduzível

A sequência de teste `10000000108` passa nos dois cálculos. Seu nono dígito é 1. Em uma CNH emitida em MG, essa divergência regional gera apenas uma observação. Se o número estiver no campo de registro, mantenha-o ali. Se estiver no campo CPF, preserve essa identificação e informe a coincidência. Sem rótulo, peça confirmação.

Execute a partir da raiz do repositório, no ambiente Python do aplicativo.

```sh
python3 core/testes.py
```

Os testes incluem campos e colunas em ordem invertida, UFs diferentes, ausência de rótulo, conflito entre campos e repetição em outra página.

## Filiação e limites de leitura

No resumo da CNH, o programa procura o bloco de filiação e remove a faixa lateral “Válida em todo o território nacional” acompanhada de numeração quando reconhece esse padrão. Uma palavra isolada na linha seguinte pode ser a continuação do sobrenome. A separação é uma estimativa. Confira grafia e quebras de linha antes de atribuir parentesco.

A análise usa linhas e colunas reconstruídas pelo OCR. Duas CNHs na mesma página podem gerar ambiguidade. Uma repetição em leitura alternativa indica concordância sobre os dígitos, sem provar a qual pessoa pertencem.

## Referências do projeto

- [Cálculo do CPF](Guia-CPF-Receita-Federal.md) e [cálculo da CNH](Guia-CNH-CONTRAN.md)
- [Cruzamento, campos de CPF e região fiscal](../../core/cpfcheck.py)
- [Identificação e cálculo do registro](../../core/cnhcheck.py)
- [Tratamento da filiação](../../core/quality.py)
- [Testes de regressão](../../core/testes.py)
