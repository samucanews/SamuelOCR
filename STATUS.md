# SamuelOCR — ponto de retomada

## Ordem recomendada

**Versão local [4.1.0-alpha.12](VERSIONAMENTO.md) — etapas 4.1.4 e 4.3 implementadas e testadas no M1.** Alpha 12 instalada no M1 e confirmada nos oito rodapés. Sem publicação.

Passaram 83 testes unitários, `verify.py`, a verificação de sintaxe do instalador e a instalação temporária. Os dois ZIPs foram conferidos. O lote gerou seis relatórios individuais e um consolidado com os novos rodapés. Quatro PDFs tiveram chassi e ano-modelo compatíveis na leitura principal. As duas fotos tiveram candidatos compatíveis somente nos recortes, incluindo o CRLV com sigla após o título. Conferir os dois chassis no original.

Foram mantidos os seis RENAVAM compatíveis, as duas divergências de RENAVAM e as pendências de CPF e RENAVAM do CRV. Os originais e os Markdown anteriores permaneceram intactos. Faltam validar o OCR no Windows e o menu MSIX.

Revisão após instalação — sete documentos classificados, incluindo dois CRLV-e. Sete chassis compatíveis com o ano-modelo, dois deles somente em recortes. O consolidado deixou seis perfis sem nome e o CPF divergente fora dos perfis. Em teste sintético, o mesmo CPF em dois CRLV-e gerou um perfil com duas fontes. Em simulação textual, retirar o título de um CRV impediu a conferência específica do VIN. Manter 4.4 como próxima etapa e incluir a divergência na placa atual da foto. Cortes e vínculos registrados em 4.6.3 e 4.7.1.

| Ordem | Tarefa | Como saber que terminou |
| --- | --- | --- |
| 1 | [4.4 — Placas antigas e Mercosul](docs/Melhorias-Futuras.md#rodada-4--documentos-e-identificadores-veiculares) | Separar placa atual, anterior e UF. Testar confusões entre letras e números. |
| 2 | 4.5 a 4.8 — Continuar a Rodada 4 | Seguir o checklist de identificadores auxiliares, imagens difíceis, cruzamento e regressão. |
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

**M1 — 4.1.0-alpha.12 instalada.** Na verificação anterior, com a Alpha 4, as três ações estavam registradas no macOS.
Os scripts instalados de conversão e Markdown Inteligente processaram um PNG
e um PDF fictícios. Os cinco Markdown novos receberam o rodapé da Alpha 4.
O teste não incluiu o clique no Finder nem a escrita na área de transferência.
O teste com rede bloqueada foi feito na versão anterior, 4.1-alpha.2.6.30.

A instalação é manual pelo usuário. Entregar o comando e só instalar mediante pedido expresso. Conferir a versão instalada pelos rodapés de uma nova conversão quando disponíveis. Ver [guia local](DESENVOLVIMENTO.md).
