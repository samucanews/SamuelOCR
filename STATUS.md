# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.11](VERSIONAMENTO.md) — etapas 4.1.3, 4.6.1 e 4.6.2 implementadas.** Alpha 11 instalada no M1 e confirmada nos sete rodapés. Sem publicação.

Passaram 77 testes unitários, `verify.py`, a conferência de sintaxe do instalador e a instalação temporária no M1. Três CRLV impressos e um eletrônico mantiveram a classificação e as duas divergências de RENAVAM. A foto de CRV foi reconhecida. Nos recortes, Apple Vision e Tesseract concordaram sobre as leituras de CPF e RENAVAM, ambas com dígitos compatíveis. O consolidado manteve duas pendências para conferir esses campos. Originais e Markdown anteriores preservados.

Na revisão pós-instalação, seis documentos apresentaram um RENAVAM compatível cada. O CRV fotografado manteve as duas leituras recuperadas para conferência. Um CRLV adicional ficou sem classificação quando o OCR colocou a sigla do órgão após o título. Separar a sigla em memória confirmou a causa. Proposta 4.1.4 registrada.

A releitura precisa de uma imagem e referências de posição. Não substitui a transcrição nem corrige automaticamente placa, chassi ou motor. A etapa 4.6 continua aberta para colunas, perspectiva e outros campos.

Próxima etapa — 4.3, chassi e VIN. A etapa 4.5 ainda inclui a separação do número do CRV e do motor. Faltam testes reais de outros modelos, OCR no Windows e menu MSIX.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.3 — Chassi e VIN](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Conferir estrutura e ano-modelo, documentar quando o dígito da posição 9 se aplica e preservar as leituras incertas. |
| 2 | 4.4 a 4.8 — Continuar a Rodada 4 | Seguir o checklist de placas, identificadores auxiliares, imagens difíceis, cruzamento e regressão. |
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

**M1 — 4.1.0-alpha.11 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
