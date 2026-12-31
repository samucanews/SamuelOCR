# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.16](VERSIONAMENTO.md) — etapas 4.7 e 4.7.1 implementadas e testadas no M1.** Finder ainda na Alpha 15. Instalação da Alpha 16 pelo usuário pendente. Sem publicação.

Passaram 110 testes unitários, `verify.py`, a conferência de sintaxe do instalador e a instalação temporária. Os dois ZIPs foram verificados. Faltam o OCR e o menu MSIX no Windows.

Cinco PDFs e duas fotos processados sem falhas, com originais e Markdown anteriores intactos. O consolidado separou sete proprietários indicados e uma empresa anterior. Seis nomes associados por CPF e um mantido para revisão por divergência no recorte. Três coincidências de sobrenomes com fontes separadas. Transferências, homônimos e CPF repetido em veículos distintos foram testados com casos fictícios.

Na regressão, conferir grafias nas fotos, motor encoberto por assinatura, alertas de potência e leituras preferenciais dos identificadores auxiliares. Testar também fragmentos sem cabeçalho e formulários de transferência.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.8 — Regressão da Rodada 4](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Conferir fotos, PDFs e documentos gerais no Mac e Windows. |
| 2 | [BH.1 a BH.8 — IPTU e ITBI](docs/Melhorias-Futuras.md#belo-horizonte--iptu-e-itbi) | Retomar pela cobertura de formatos. Avaliar os dados da PBH antes de decidir sobre a base local, o cálculo e as análises opcionais. |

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

**M1 — 4.1.0-alpha.15 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
