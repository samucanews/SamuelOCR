# SamuelOCR — orientações para o Codex

Responda em português brasileiro. Trabalhe apenas no repositório SamuelOCR.
O caminho recomendado nos dois Macs é `~/Projetos/SamuelOCR`. Use caminhos
relativos à raiz do Git para que os comandos funcionem em outras máquinas.

## Ao iniciar

1. Confira `git status -sb`, `git log -1 --oneline` e `core/versao.py`.
2. Leia [CONTEXTO.md](CONTEXTO.md), [STATUS.md](STATUS.md) e [ARQUITETURA.md](ARQUITETURA.md).
3. Consulte o [planejamento](docs/Melhorias-Futuras.md) e preserve o trabalho local.

## Ao receber novas tarefas

Registre cada tarefa em [Melhorias futuras](docs/Melhorias-Futuras.md) com
identificador, estado e critério de conclusão. Atualize [STATUS.md](STATUS.md)
com a ordem recomendada e o próximo passo, inclusive quando a conversa for
só de planejamento. Reutilize os dois arquivos para evitar listas conflitantes.
Diferencie proposta, implementação, teste e publicação. Ao trocar de máquina,
informe o que ainda está apenas local e siga [Desenvolvimento](DESENVOLVIMENTO.md).

## Versionamento

Siga [VERSIONAMENTO.md](VERSIONAMENTO.md) ao preparar entregas. Defina a
versão apenas em [core/versao.py](core/versao.py). Mantenha os números das
tarefas separados da versão. Verifique os pacotes e os rodapés gerados.

## Ao implementar

- Mantenha o processamento local e a leitura genérica quando o tipo for incerto.
- Preserve originais, zeros iniciais e alternativas de leitura. Sinalize dúvidas.
- Separe confiança do OCR, cálculo dos dígitos e situação temporal. Um cálculo
  compatível não comprova autenticidade.
- Documente novos cálculos em [docs/Calculos](docs/Calculos/README.md) com
  fontes, limites, exemplos fictícios e testes.
- Compartilhe as regras entre Mac e Windows. Confira o Markdown individual
  e o [Inteligente](docs/Padrao-Markdown-Inteligente.md).
- Mantenha documentos de clientes, resultados reais e credenciais fora do Git.

## Instalação local

A instalação é manual pelo usuário. Entregue o comando para gerar e instalar o
pacote. Só atualize a instalação do Finder por pedido expresso. Diferencie a
versão instalada da versão testada no repositório.

## Ao concluir

Siga [DESENVOLVIMENTO.md](DESENVOLVIMENTO.md). Informe os testes executados,
limitações e o comando de atualização local. Atualize o estado e o histórico
quando houver mudanças relevantes. Publique somente mediante solicitação.
