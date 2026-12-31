# SamuelOCR — ponto de retomada

## Ordem recomendada

**Próxima tarefa sugerida — 2.1, alerta do CNM.** A decisão nesta sessão foi só organizar o planejamento. Nenhuma das etapas abaixo foi iniciada no código.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [2.1 — Corrigir o alerta do CNM](docs/Melhorias-Futuras.md#2-e-21--cruzamento-imobiliário) | O lote de três arquivos mostra um único conflito, com arquivo e página. O total bate com a lista e a leitura individual é preservada. |
| 2 | [4.1 — Reconhecer documentos de veículos](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Identificar CRV, CRLV em papel, CRLV-e, ATPV-e e recibos. Manter leitura geral em casos ambíguos, inclusive em texto que só menciona uma placa. Conferir individuais e lote. |
| 3 | 4.2 a 4.8 — Continuar a Rodada 4 | Seguir o checklist de RENAVAM, chassi, placas, identificadores auxiliares, imagens difíceis, cruzamento e regressão. |
| 4 | [BH.1 a BH.8 — IPTU e ITBI](docs/Melhorias-Futuras.md#belo-horizonte--iptu-e-itbi) | Retomar pela cobertura de formatos. Avaliar os dados da PBH antes de decidir sobre a base local, o cálculo e as análises opcionais. |

O CNM vem primeiro porque o resumo pode ocultar uma divergência que a leitura individual já identificou. O primeiro passo é automatizar o caso reproduzido com texto fictício. Comparar fichas em páginas distintas fica para outra etapa. A etapa 4.1 se limita à classificação de documentos.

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

O M1 recebeu a versão 4.1-alpha.2.6.30. Passaram os 18 testes unitários e
`verify.py`. Com a rede bloqueada para os processos de teste, Vision e
Tesseract leram a imagem fictícia. Os scripts das ações registradas geraram
os Markdown individuais e o consolidado de um PNG e um PDF, sem falhas.
A saída de cópia foi conferida em arquivo. A interação pelo menu do Finder
e a gravação na área de transferência ficaram sem teste. Ver [guia local](DESENVOLVIMENTO.md).
