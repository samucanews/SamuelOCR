# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.17](VERSIONAMENTO.md) — etapa 4.8 implementada e testada no M1.** Alpha 16 confirmada nos oito rodapés. Instalação manual da Alpha 17 pendente. Commit local, sem publicação.

Passaram 116 testes unitários, `verify.py`, a conferência de sintaxe do instalador e a instalação temporária. Os dois ZIPs foram verificados. A regressão incluiu documentos gerais e lotes mistos.

Duas rodadas com cinco PDFs e duas fotos, sem falhas. Conferidos os sete individuais e o consolidado. Duas grafias alternativas recuperadas, um vínculo parcial com CPF preferencial, seis perfis e três coincidências de sobrenomes preservados. Permanecem duas divergências de RENAVAM e 14 pendências, incluindo as duas grafias e um motor parcialmente encoberto. Originais e Markdown anteriores intactos.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.8 — Conferência pós-instalação](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Conferir os rodapés, grafias, vínculos e alertas no Finder. Repetir a regressão 4.8-W ao acessar Windows. |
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

**M1 — 4.1.0-alpha.16 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
