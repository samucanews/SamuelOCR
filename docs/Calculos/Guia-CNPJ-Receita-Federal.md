# Guia Completo: CNPJ (Numérico e Alfanumérico), Links Oficiais e Cálculo Matemático

Este documento reúne os links oficiais da **Receita Federal** e do **Serpro**, o detalhamento matemático completo do algoritmo de validação dos dígitos verificadores do **CNPJ** (Módulo 11) — incluindo a regra do **CNPJ Alfanumérico** (em vigor desde julho de 2026) — e uma implementação de referência em Python.

## 1. Links Oficiais (Receita Federal / Serpro / Gov.br)

* **Manual oficial de cálculo (Gov.br):** [Manual de Cálculo do DV do CNPJ — Receita Federal](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/documentos-tecnicos/cnpj/manual-dv-cnpj.pdf/view)

* **PDF direto com exemplo prático (Serpro):** [Cálculo dos dígitos verificadores de CNPJ alfanumérico (PDF)](https://www.serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf)

* **Perguntas e respostas oficiais:** [CNPJ Alfanumérico — Perguntas e Respostas (Gov.br)](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf)

## 2. Estrutura do CNPJ

O CNPJ é composto por **14 posições** no formato `AA.AAA.AAA/AAAA-DD`:

* **Posições 1 a 8 (Raiz):** identificam a empresa/entidade. Podem conter números (`0`–`9`) e, no formato alfanumérico, letras maiúsculas (`A`–`Z`).

* **Posições 9 a 12 (Ordem/Filial):** identificam o estabelecimento (ex.: `0001` para matriz). Também aceitam números e letras maiúsculas no formato alfanumérico.

* **Posições 13 e 14 (Dígitos Verificadores):** permanecem **sempre numéricos** (`0`–`9`), calculados pelo algoritmo **Módulo 11**.

## 3. Regra de Conversão (ASCII − 48)

Para unificar o cálculo entre CNPJs numéricos e alfanuméricos, a Receita Federal define que cada uma das 12 primeiras posições seja convertida para um valor inteiro **subtraindo 48 do seu código ASCII**:

$$
v_i = \text{ASCII}(c_i) - 48
$$

* **Dígitos (`0` a `9`):** o código ASCII vai de `48` a `57`. Subtraindo `48`, mantêm o próprio valor ($0$ a $9$).

* **Letras maiúsculas (`A` a `Z`):** o código ASCII vai de `65` a `90`. Subtraindo `48`, resultam nos valores de $17$ a $42$:

  * `A` $= 65 - 48 = 17$

  * `B` $= 66 - 48 = 18$

  * `C` $= 67 - 48 = 19$

  * `D` $= 68 - 48 = 20$

  * `E` $= 69 - 48 = 21$

  * ...

  * `Z` $= 90 - 48 = 42$

> **Nota:** Para CNPJs compostos apenas por números, a conversão retorna exatamente os próprios dígitos, preservando 100% de compatibilidade com o cálculo clássico.

## 4. Cálculo Matemático dos Dígitos Verificadores

O cálculo utiliza o **Módulo 11** com pesos de $2$ a $9$ distribuídos da direita para a esquerda (reiniciando em $2$ após o peso $9$).

### Passo 1: Cálculo do 1º Dígito Verificador ($\text{DV}_1$)

Multiplicam-se os 12 valores convertidos pelos pesos:

$$
w^{(1)} = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
$$

Calcula-se a soma ponderada e o resto da divisão por $11$:

$$
S_1 = \sum_{i=1}^{12} v_i \cdot w_i^{(1)}
$$

$$
R_1 = S_1 \bmod 11
$$

**Regra de definição do** $\text{DV}_1$**:**

$$
\text{DV}_1 = \begin{cases} 0 & \text{se } R_1 \in \{0, 1\} \\ 11 - R_1 & \text{se } R_1 \ge 2 \end{cases}
$$

### Passo 2: Cálculo do 2º Dígito Verificador ($\text{DV}_2$)

Acrescenta-se $\text{DV}_1$ ao final da sequência (totalizando **13 posições**, onde $v_{13} = \text{DV}_1$). Multiplicam-se os 13 valores pelos pesos:

$$
w^{(2)} = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
$$

Calcula-se a soma ponderada e o resto da divisão por $11$:

$$
S_2 = \sum_{i=1}^{13} v_i \cdot w_i^{(2)}
$$

$$
R_2 = S_2 \bmod 11
$$

**Regra de definição do** $\text{DV}_2$**:**

$$
\text{DV}_2 = \begin{cases} 0 & \text{se } R_2 \in \{0, 1\} \\ 11 - R_2 & \text{se } R_2 \ge 2 \end{cases}
$$

## 5. Exemplos Práticos Passo a Passo

### Exemplo A — CNPJ Numérico Tradicional (`11.222.333/0001`)

Valores: `[1, 1, 2, 2, 2, 3, 3, 3, 0, 0, 0, 1]`

1. **Cálculo de** $\text{DV}_1$**:**


   $$
   S_1 = (1\cdot 5) + (1\cdot 4) + (2\cdot 3) + (2\cdot 2) + (2\cdot 9) + (3\cdot 8) + (3\cdot 7) + (3\cdot 6) + (0\cdot 5) + (0\cdot 4) + (0\cdot 3) + (1\cdot 2) = 102
   $$

   $$
   R_1 = 102 \bmod 11 = 3 \implies \text{DV}_1 = 11 - 3 = 8
   $$

2. **Cálculo de** $\text{DV}_2$ **(incluindo `8` no final):**


   $$
   S_2 = (1\cdot 6) + (1\cdot 5) + (2\cdot 4) + (2\cdot 3) + (2\cdot 2) + (3\cdot 9) + (3\cdot 8) + (3\cdot 7) + (0\cdot 6) + (0\cdot 5) + (0\cdot 4) + (1\cdot 3) + (8\cdot 2) = 120
   $$

   $$
   R_2 = 120 \bmod 11 = 10 \implies \text{DV}_2 = 11 - 10 = 1
   $$

* **Resultado Final:** **`11.222.333/0001-81`**

### Exemplo B — CNPJ Alfanumérico (`12.ABC.345/01DE` — manual do Serpro)

Valores após `ASCII - 48`: `[1, 2, 17, 18, 19, 3, 4, 5, 0, 1, 20, 21]`

1. **Cálculo de** $\text{DV}_1$**:**


   $$
   S_1 = (1\cdot 5) + (2\cdot 4) + (17\cdot 3) + (18\cdot 2) + (19\cdot 9) + (3\cdot 8) + (4\cdot 7) + (5\cdot 6) + (0\cdot 5) + (1\cdot 4) + (20\cdot 3) + (21\cdot 2) = 459
   $$

   $$
   R_1 = 459 \bmod 11 = 8 \implies \text{DV}_1 = 11 - 8 = 3
   $$

2. **Cálculo de** $\text{DV}_2$ **(incluindo `3` no final):**


   $$
   S_2 = (1\cdot 6) + (2\cdot 5) + (17\cdot 4) + (18\cdot 3) + (19\cdot 2) + (3\cdot 9) + (4\cdot 8) + (5\cdot 7) + (0\cdot 6) + (1\cdot 5) + (20\cdot 4) + (21\cdot 3) + (3\cdot 2) = 424
   $$

   $$
   R_2 = 424 \bmod 11 = 6 \implies \text{DV}_2 = 11 - 6 = 5
   $$

* **Resultado Final:** **`12.ABC.345/01DE-35`**

## 6. Implementação de Referência (Python)

O código abaixo valida tanto CNPJs numéricos tradicionais quanto os novos CNPJs alfanuméricos:

```
import re

def validar_cnpj(cnpj: str) -> bool:
    # Remove pontuação e converte letras para maiúsculas
    cnpj = re.sub(r'[.\-/ ]', '', str(cnpj)).upper()

    # Deve ter 14 caracteres: 12 alfanuméricos [0-9A-Z] + 2 dígitos verificadores [0-9]
    if not re.fullmatch(r'[0-9A-Z]{12}[0-9]{2}', cnpj):
        return False

    # Rejeita sequências com todos os caracteres iguais (ex.: 00000000000000)
    if cnpj == cnpj[0] * 14:
        return False

    def calcular_dv(base: str, pesos: list[int]) -> int:
        soma = sum((ord(char) - 48) * peso for char, peso in zip(base, pesos))
        resto = soma % 11
        return 0 if resto < 2 else 11 - resto

    pesos_dv1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos_dv2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    dv1 = calcular_dv(cnpj[:12], pesos_dv1)
    dv2 = calcular_dv(cnpj[:12] + str(dv1), pesos_dv2)

    return cnpj[-2:] == f"{dv1}{dv2}"

# Exemplos de uso:
print(validar_cnpj("11.222.333/0001-81"))  # True (numérico)
print(validar_cnpj("12.ABC.345/01DE-35"))  # True (alfanumérico)

```

## 7. Aviso sobre Validação Oficial

A aprovação no cálculo do Módulo 11 garante apenas a **consistência matemática** dos dígitos verificadores. Ela **não confirma**:

* Se a empresa existe na base da Receita Federal.

* Se a situação cadastral está **ativa**, **baixada**, **inapta** ou **suspensa**.

* Se a razão social e os demais dados correspondem ao documento apresentado.

Para consulta cadastral oficial, utilize o portal de serviços da Receita Federal (Emissão de Comprovante de Inscrição e de Situação Cadastral).