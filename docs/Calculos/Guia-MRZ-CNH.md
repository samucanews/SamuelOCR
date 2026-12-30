# Recuperação do registro pela MRZ • Alpha 2.3

Apenas para páginas classificadas como CNH internacional. A primeira linha, sem espaços, deve conter 30 caracteres. O perfil implementado segue o exemplo observado na CNH brasileira e a convenção TD1 de número estendido. Outros formatos exigem conferência manual.

| Posições | Conteúdo |
| --- | --- |
| 1 a 5 | `I<BRA` |
| 6 a 14 | Nove dígitos iniciais |
| 15 | `<` |
| 16 e 17 | Dois dígitos restantes |
| 18 | Dígito de controle da MRZ |
| 19 a 30 | Doze caracteres `<` |

Concatenar os dois blocos mantendo zeros à esquerda. Multiplicar os onze dígitos pelos pesos 7, 3 e 1 em ciclo. O resto da soma por 10 deve coincidir com a posição 18. O registro também precisa passar no módulo 11 do SamuelOCR.

Exemplo sintético de teste — `I<BRA987654321<090<<<<<<<<<<<<` resulta em `98765432109` e controle 0.

Sem campo impresso legível, indicar registro provável e pedir conferência. Em caso de divergência, manter as opções separadas. Não preencher dígitos ausentes. A recuperação aparece na conferência do Markdown individual e não vira identificação automática de pessoa. Não há verificação de autenticidade ou consulta externa.

## Referências

- [ICAO Doc 9303, parte 3, dígitos de controle](https://www.icao.int/sites/default/files/publications/DocSeries/9303_p3_cons_fr.pdf)
- [ICAO Doc 9303, parte 5, formato TD1](https://www.icao.int/publications/Documents/9303_p5_cons_en.pdf)
- [Governo de São Paulo, adoção da MRZ na CNH](https://www.bibliotecajuridica.sp.gov.br/novo-modelo-de-cnh-ja-pode-ser-solicitado-no-poupatempo/)
