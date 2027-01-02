# SamuelOCR — orientações para o Codex

Responda em português brasileiro. Trabalhe apenas no repositório SamuelOCR.
O caminho recomendado nos dois Macs é `~/Projetos/SamuelOCR`. Use caminhos
relativos à raiz do Git para que os comandos funcionem em outras máquinas.

## Ao iniciar

1. Confira `git status -sb`, `git log -1 --oneline` e `core/versao.py`.
2. Leia [CONTEXTO.md](CONTEXTO.md), [STATUS.md](STATUS.md) e [ARQUITETURA.md](ARQUITETURA.md).
3. Consulte o [planejamento](docs/Melhorias-Futuras.md) e preserve o trabalho local.

## Git e GitHub em todas as conversas

O usuário executa pessoalmente os comandos de envio e verificação no GitHub.
Somente quando solicitado, forneça comandos prontos para zsh, com os caminhos
específicos da etapa, revisão do diff, commit, push e conferência do commit
remoto e do GitHub Actions. Separe a revisão do envio. Se o usuário pedir
para mandar ao Git, entregue os comandos para ele executar.

Não execute add, commit, push, criação de tag, release nem consultas ou
reexecuções no GitHub por iniciativa própria. Só execute a operação que o
usuário delegar explicitamente naquela ocasião. A autorização não vale para
outras atualizações. Continue as verificações locais de leitura e os testes.
Informe o que ficou local e não declare envio ou sucesso remoto sem confirmação.

## Ao receber novas tarefas

Para testes aleatórios, siga a seção abaixo. Para as demais tarefas,
registre cada uma em [Melhorias futuras](docs/Melhorias-Futuras.md) com
identificador, estado e critério de conclusão. Atualize [STATUS.md](STATUS.md)
com a ordem recomendada e o próximo passo, inclusive quando a conversa for
só de planejamento. Reutilize os dois arquivos para evitar listas conflitantes.
Diferencie proposta, implementação, teste e publicação. Ao trocar de máquina,
informe o que ainda está apenas local e siga [Desenvolvimento](DESENVOLVIMENTO.md).

## Conversas simultâneas

- Antes de editar, releia os arquivos envolvidos e confira `git status -sb`,
  `git diff` e `git diff --cached` nos caminhos relevantes. Faça alterações
  pontuais. Se algo mudou, releia e adapte a edição à versão atual.
- Confira as diferenças novamente ao concluir. Preserve o trabalho alheio,
  inclusive alterações ainda sem commit. Não restaure arquivos inteiros nem
  inclua mudanças de outra conversa em um commit.

## Testes aleatórios

- Na coleta, grave apenas uma ficha em [Testes aleatórios](docs/Testes-Aleatorios/).
  Não altere código, versão, histórico, planejamento ou STATUS.md nessa etapa.
  A ficha substitui as atualizações gerais de início e conclusão da tarefa.
- Consulte as fichas existentes. Crie o próximo `TA-NNN.md` em ordem numérica
  com criação exclusiva (Python `open(caminho, "x")`). Se o número já estiver
  ocupado, recalcule e tente novamente. Relacione casos semelhantes por link.
- Registre data, ambiente, versão do rodapé e versão testada, objetivo,
  método, resultado, limites e proposta com estado e critério de aceitação.
  Anonimize os relatos. Não guarde originais, transcrições ou saídas reais no Git.
- A conversa de desenvolvimento deve consultar a pasta ao iniciar e antes
  de concluir cada versão, inclusive se houver fichas ainda sem commit.
  Ao incorporar uma proposta, vincule a ficha à tarefa nova ou existente
  no planejamento e atualize o STATUS.md conforme a prioridade definida.
  Avise o usuário sobre regressões graves assim que identificadas.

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
