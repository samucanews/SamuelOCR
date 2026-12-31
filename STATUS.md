# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.8](VERSIONAMENTO.md) — correção do instalador para macOS.** A Alpha 7 deixou de copiar o módulo veicular, impedindo o Finder de carregar o conversor. A Alpha 8 verifica os módulos e testa a cópia instalada. Instalação manual confirmada pelo rodapé de uma nova conversão no M1. Próximo passo — 4.2, RENAVAM. Sem publicação.

Reproduzido o erro da Alpha 7 em uma pasta temporária. Na mesma pasta, a atualização passou no teste do instalador com imagem, PDF e Markdown Inteligente. Passaram 58 testes unitários e `verify.py`. A etapa 4.1 foi testada com cinco modelos fictícios e um orçamento de oficina. Na Alpha 8, o individual e a reanálise pelo Inteligente reconheceram um CRLV real de padrão impresso. A transcrição misturou colunas do CRLV e do DPVAT. Faltam os demais modelos reais, OCR no Windows e menu MSIX.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.2 — RENAVAM](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Conferir fontes, formatos históricos, zeros iniciais e exemplos de teste antes de ativar o cálculo. |
| 2 | 4.3 a 4.8 — Continuar a Rodada 4 | Seguir o checklist de chassi, placas, identificadores auxiliares, imagens difíceis, cruzamento e regressão. |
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

**M1 — 4.1.0-alpha.8 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
