# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.10](VERSIONAMENTO.md) — etapas 4.1.2, 4.2.1 e parte da 4.5 concluídas.** Alpha 10 instalada no M1 e confirmada nos seis rodapés. Sem publicação.

Passaram 72 testes unitários, `verify.py`, a conferência da sintaxe do instalador e a instalação temporária no M1. O processamento de quatro PDFs reconheceu três CRLV de padrão impresso e um CRLV-e, manteve os CPFs explícitos e as duas divergências de RENAVAM. Nenhum falso candidato a CPF ou alerta de rede ligado aos códigos de segurança no lote. Originais e Markdown anteriores preservados.

Na revisão pós-instalação, os quatro PDFs passaram nas três correções. Uma foto adicional de CRV ficou sem classificação e sem RENAVAM legível. O alerta do CPF corresponde a uma troca de algarismo pelo OCR. Reanálise estável em ordem inversa. Pendências anotadas em 4.1.3 e 4.6.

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

**M1 — 4.1.0-alpha.10 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
