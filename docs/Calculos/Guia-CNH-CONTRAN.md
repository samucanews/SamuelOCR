# Guia Completo: Resolução CONTRAN nº 886/2021, Cálculo da CNH e Número do Espelho

Este documento reúne os links oficiais do Governo Federal, o detalhamento matemático completo do algoritmo de validação do **Número de Registro da CNH** (Módulo 11) e as orientações sobre o **Número do Espelho (Formulário)** e validação oficial.

---

## 1. Links Oficiais (Gov.br / Ministério dos Transportes / Senatran)

* **Texto integral da Resolução:** [Resolução CONTRAN nº 886/2021 (PDF Oficial)](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes/Resolucao8862021.pdf)
* **Página de consulta de todas as normas (para verificar atualizações):** [Resoluções do CONTRAN no Gov.br](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucoes)
* **Validação oficial de autenticidade da CNH:** [Serviço Validar CNH no Gov.br](https://www.gov.br/pt-br/servicos/validar-cnh)

---

## 2. O que a Resolução CONTRAN nº 886/2021 regulamenta

A Resolução nº 886/2021 estabelece as especificações, a produção e a expedição da Carteira Nacional de Habilitação (CNH), tanto no formato físico quanto no digital (CNH-e). Entre os principais pontos normativos estão:

1. **Padrão Gráfico e Campos Obrigatórios:**
   * Nome completo, filiação, data e local de nascimento.
   * Documento de identidade, CPF e órgão emissor.
   * Categoria de habilitação, data da 1ª habilitação, data de emissão e validade.
   * **Número de Registro:** identificador permanente do condutor (11 dígitos: 9 base + 2 verificadores).
   * **Número do Formulário (Espelho):** identificador variável do papel/documento impresso.
   * **Código de Segurança:** utilizado em conjunto com o CPF e o número de registro para validação nos sistemas oficiais.
2. **Itens de Segurança:**
   * Elementos gráficos de difícil reprodução (fundo numismático, microimpressões, tintas reagentes a UV).
   * **QR Code** no verso para leitura e conferência criptográfica por meio do aplicativo **Vio** (desenvolvido pelo Serpro/Senatran).
3. **Versão Digital (CNH-e):**
   * Disponibilizada exclusivamente pela Carteira Digital de Trânsito (CDT), com o mesmo valor jurídico da versão impressa.

> **Nota Importante:** O texto público da Resolução define o *formato* do número de registro (9 dígitos sequenciais + 2 dígitos verificadores), mas não publica explicitamente os pesos do algoritmo matemático. O cálculo abaixo é o algoritmo padrão utilizado pelos sistemas dos Detrans e amplamente documentado na engenharia de software brasileira.

---

## 3. Cálculo Matemático do Número de Registro da CNH

O Número de Registro é composto por **11 dígitos**:

$$d_1 d_2 d_3 d_4 d_5 d_6 d_7 d_8 d_9 - \text{DV}_1 \text{DV}_2$$

Onde $d_1, \dots, d_9$ são os 9 dígitos base e $\text{DV}_1, \text{DV}_2$ são os dígitos verificadores.

### Passo 1: Cálculo do 1º Dígito Verificador ($\text{DV}_1$)

Multiplica-se cada um dos 9 primeiros dígitos pelos pesos decrescentes de $9$ a $1$:

$$S_1 = \sum_{i=1}^{9} d_i \cdot (10 - i) = (d_1 \cdot 9) + (d_2 \cdot 8) + \dots + (d_9 \cdot 1)$$

Em seguida, obtém-se o resto da divisão por $11$:

$$R_1 = S_1 \bmod 11$$

**Regra de ajuste e desconto ($\Delta$):**
* Se $R_1 \ge 10$ (ou seja, $R_1 = 10$), então:
  $$\text{DV}_1 = 0 \quad \text{e} \quad \Delta = 2$$
* Caso contrário ($R_1 < 10$):
  $$\text{DV}_1 = R_1 \quad \text{e} \quad \Delta = 0$$

### Passo 2: Cálculo do 2º Dígito Verificador ($\text{DV}_2$)

Multiplica-se os mesmos 9 primeiros dígitos pelos pesos crescentes de $1$ a $9$:

$$S_2 = \sum_{i=1}^{9} d_i \cdot i = (d_1 \cdot 1) + (d_2 \cdot 2) + \dots + (d_9 \cdot 9)$$

Obtém-se o resto da divisão por $11$:

$$R_2 = S_2 \bmod 11$$

Aplica-se o desconto $\Delta$ obtido no Passo 1:

$$X = R_2 - \Delta$$

**Regra de ajuste final para $\text{DV}_2$:**
* Se $X < 0$, soma-se $11$: $X = X + 11$.
* Se $X \ge 10$, define-se $\text{DV}_2 = 0$.
* Caso contrário, $\text{DV}_2 = X$.

### Passo 3: Regras adicionais de validação (pré-filtro)
Antes de aplicar a fórmula em sistemas de validação, costuma-se rejeitar:
* Entradas que não contenham exatamente **11 dígitos numéricos**.
* Sequências com todos os dígitos iguais (ex.: `00000000000`, `11111111111`, ..., `99999999999`).

---

## 4. Exemplo Prático Completo

Vamos validar a base **`987654321`**:

1. **Cálculo de $S_1$:**
   $$(9\cdot 9) + (8\cdot 8) + (7\cdot 7) + (6\cdot 6) + (5\cdot 5) + (4\cdot 4) + (3\cdot 3) + (2\cdot 2) + (1\cdot 1)$$
   $$S_1 = 81 + 64 + 49 + 36 + 25 + 16 + 9 + 4 + 1 = 285$$
   $$R_1 = 285 \bmod 11 = 10$$
   Como $R_1 = 10$, temos **$\text{DV}_1 = 0$** e **$\Delta = 2$**.

2. **Cálculo de $S_2$:**
   $$(9\cdot 1) + (8\cdot 2) + (7\cdot 3) + (6\cdot 4) + (5\cdot 5) + (4\cdot 6) + (3\cdot 7) + (2\cdot 8) + (1\cdot 9)$$
   $$S_2 = 9 + 16 + 21 + 24 + 25 + 24 + 21 + 16 + 9 = 165$$
   $$R_2 = 165 \bmod 11 = 0$$
   Aplicando o desconto:
   $$X = 0 - 2 = -2$$
   Como $X < 0$, somamos $11$:
   $$X = -2 + 11 = 9$$
   Logo, **$\text{DV}_2 = 9$**.

3. **Resultado Final:**
   O número de registro completo e matematicamente válido é **`98765432109`**.

---

## 5. Número de Registro vs. Número do Espelho (Formulário)

| Característica | Número de Registro | Número do Espelho (Formulário) |
| :--- | :--- | :--- |
| **O que identifica** | O prontuário do condutor no sistema nacional (Renach/Senatran). | O documento físico (papel-moeda/formulário) impresso. |
| **Duração** | **Permanente** (nunca muda ao renovar ou pedir 2ª via). | **Variável** (muda a cada nova emissão, renovação ou 2ª via). |
| **Cálculo matemático** | Validado pelo algoritmo **Módulo 11** descrito na seção 3. | **Não utiliza** esse cálculo de dígitos verificadores. |
| **Finalidade** | Identificação única da habilitação do motorista. | Controle gráfico, rastreio do lote e segurança contra clonagem de formulário. |

---

## 6. Implementação de Referência (Python)

Você pode usar o código abaixo para testar e validar números de registro da CNH:

```python
def validar_cnh(cnh: str) -> bool:
    # Mantém apenas dígitos numéricos
    cnh = ''.join(filter(str.isdigit, str(cnh)))

    # Deve ter 11 dígitos e não pode ter todos os dígitos iguais
    if len(cnh) != 11 or cnh == cnh[0] * 11:
        return False

    # Passo 1: DV1 (pesos de 9 a 1)
    soma1 = sum(int(cnh[i]) * (9 - i) for i in range(9))
    resto1 = soma1 % 11
    desconto = 0
    if resto1 >= 10:
        dv1 = 0
        desconto = 2
    else:
        dv1 = resto1

    # Passo 2: DV2 (pesos de 1 a 9)
    soma2 = sum(int(cnh[i]) * (i + 1) for i in range(9))
    resto2 = soma2 % 11
    dv2 = resto2 - desconto
    if dv2 < 0:
        dv2 += 11
    if dv2 >= 10:
        dv2 = 0

    return cnh[-2:] == f"{dv1}{dv2}"

# Exemplo de uso:
print(validar_cnh("98765432109"))  # True
```

---

## 7. Aviso sobre Validação Oficial

A aprovação no cálculo do Módulo 11 garante apenas a **consistência matemática** do número informado. Ela **não verifica**:
* Se a CNH realmente existe na base do Senatran/Detran.
* Se o documento está válido, vencido, suspenso ou cassado.
* Se os dados do condutor (nome, CPF, foto) correspondem ao registro.

Para validação real e oficial, utilize sempre:
* O aplicativo **Vio** (leitura do QR Code da CNH física ou digital).
* O serviço oficial [Validar CNH no Gov.br](https://www.gov.br/pt-br/servicos/validar-cnh).