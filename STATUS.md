# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.4](VERSIONAMENTO.md) — etapa 2.2.** O Markdown individual compara a matrícula do cabeçalho tabular com o CNM. No lote, o relatório relaciona a escritura à ficha e indica quando a leitura do cabeçalho depende de uma alternativa de OCR. A etapa 2.1 da Alpha 3 continua coberta pelos testes.

No M1, o teste com dois PDFs e a reanálise dos Markdown anteriores localizaram o vínculo. Passaram 30 testes unitários e `verify.py`. A Alpha 4 foi instalada no Finder do M1 e conferida pelos rodapés. Faltam testar o OCR no Windows, compilar o MSIX e ampliar a cobertura para outras disposições de campos. Não houve publicação.

**Decisão pendente — [etapa 2.3](docs/Registro-Imobiliario-Historico.md).** Recomenda-se antecipar somente a separação entre matrícula atual e registro anterior. Motivo observado na Alpha 4 — o consolidado pode indicar zero divergências sem mostrar que há livros distintos com o mesmo número. A proposta foi documentada, sem implementação. Se adiada, retomar a etapa 4.1. As etapas 2.4 e 2.5 ficam para revisão futura.

| Ordem após a decisão | Tarefa | Como saber que terminou |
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
