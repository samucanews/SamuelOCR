# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.14](VERSIONAMENTO.md) — etapa 4.5 implementada e testada no M1.** Alpha 14 instalada no M1 e confirmada nos oito rodapés. Sem publicação.

Passaram 95 testes unitários, `verify.py`, a conferência de sintaxe do instalador e a instalação temporária. Os dois ZIPs foram verificados. Falta testar o OCR e o menu MSIX no Windows.

Duas rodadas com cinco PDFs e duas fotos em instalação temporária. Sete relatórios individuais e um consolidado com rodapé da Alpha 14. A rodada final preservou as leituras esperadas de placas, RENAVAM e chassi. Originais e Markdown anteriores intactos.

Nos documentos digitais, um número do CRV estava legível e o outro mascarado. Os códigos de segurança ficaram na auditoria individual. Nos impressos, um motor ficou parcial. No CRV fotografado, o recorte recuperou o número com zero inicial. Conferir no original as alternativas de motor e de código de segurança. Retomar essas duas fotos na etapa 4.6.

Revisão após instalação da Alpha 14 — sete arquivos processados sem falhas. No CRV fotografado, três releituras por dois mecanismos coincidiram com o número impresso. As opções do código de segurança divergiram em um dígito e o motor teve três leituras. O consolidado preservou os alertas e omitiu os códigos completos. Manter a etapa 4.6 como próxima prioridade.

A revisão da Alpha 12 mostrou limites no reconhecimento sem título e na associação de nomes em perfis veiculares. As propostas 4.6.3 e 4.7.1 permanecem no planejamento.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.6 — Imagens difíceis e documentos parciais](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Testar fundos de segurança, campos sobrepostos, cortes, colunas e perspectiva. |
| 2 | 4.7 e 4.8 — Continuar a Rodada 4 | Seguir o checklist de cruzamento e regressão. |
| 3 | [BH.1 a BH.8 — IPTU e ITBI](docs/Melhorias-Futuras.md#belo-horizonte--iptu-e-itbi) | Retomar pela cobertura de formatos. Avaliar os dados da PBH antes de decidir sobre a base local, o cálculo e as análises opcionais. |

Consulte os [testes aleatórios](docs/Testes-Aleatorios/) ao iniciar e antes de concluir cada versão. A coleta de novos casos preserva a ordem acima.

## Ao trocar de Mac

- Antes de sair, atualizar este arquivo e o [checklist](docs/Melhorias-Futuras.md). Registrar o que mudou, testes, limitações e o próximo passo.
- Um commit local fica no Mac de origem. Para levar o trabalho ao outro Mac, enviar ao GitHub quando autorizado ou transferir um [bundle pelo AirDrop](DESENVOLVIMENTO.md#m1--primeira-cópia).
- No destino, conferir `git status -sb` e `git log -1 --oneline`. Com a main limpa e os commits já enviados, executar `git pull --ff-only origin main`. Conferir o commit recebido e reler este arquivo.

## Última entrega e ambiente

Em 30/12/2026, a Rodada 3 terminou com a pré-release
[v4.1-alpha.2.6.30](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.30)
no commit `73729e6`. Os testes do GitHub Actions passaram em macOS e Windows.

### Ambiente local

O Mac mini já usa `~/Projetos/SamuelOCR`. Consulte [as decisões do projeto](CONTEXTO.md).

**M1 — 4.1.0-alpha.14 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
