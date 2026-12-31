# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.5](VERSIONAMENTO.md) — [etapa 2.3](docs/Registro-Imobiliario-Historico.md) implementada.** O consolidado separa matrícula atual, registro anterior e referências de escrituras de diferentes naturezas. Mostra candidatos, ressalvas e fontes.

Passaram 41 testes unitários, `verify.py` e a verificação de sintaxe do instalador. No M1, o OCR das duas fotos e dos dois PDFs preservou os originais, identificou a colisão entre livros e sinalizou a numeração do IPTU e o ofício anterior incerto. A reanálise dos quatro Markdown também passou em ordem inversa. O lote anterior de dois PDFs manteve a associação direta. Falta validar o OCR e o menu MSIX em Windows.

O pacote da Alpha 5 está pronto para instalação manual. A Alpha 4 segue instalada no Finder. Sem publicação. Próxima etapa sugerida — 4.1, classificação de documentos veiculares. As etapas 2.4 e 2.5 permanecem no planejamento.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.1 — Reconhecer documentos de veículos](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Identificar CRV, CRLV em papel, CRLV-e, ATPV-e e recibos. Manter leitura geral em casos ambíguos, inclusive em texto que só menciona uma placa. Conferir individuais e lote. |
| 2 | 4.2 a 4.8 — Continuar a Rodada 4 | Seguir o checklist de RENAVAM, chassi, placas, identificadores auxiliares, imagens difíceis, cruzamento e regressão. |
| 3 | [BH.1 a BH.8 — IPTU e ITBI](docs/Melhorias-Futuras.md#belo-horizonte--iptu-e-itbi) | Retomar pela cobertura de formatos. Avaliar os dados da PBH antes de decidir sobre a base local, o cálculo e as análises opcionais. |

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

**M1 — 4.1.0-alpha.4 instalada.** As três ações estão registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
