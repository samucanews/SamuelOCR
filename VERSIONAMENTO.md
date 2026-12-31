# Versionamento do SamuelOCR

Usamos [Versionamento Semântico 2.0.0](https://semver.org/lang/pt-BR/) para identificar entregas. A compatibilidade inclui as ações do Finder e do Explorador, os comandos de conversão e a estrutura documentada do Markdown usada por integrações. A numeração das tarefas e rodadas é independente da versão.

## Como escolher o número

| Mudança em relação à versão estável | Exemplo | Próxima versão |
| --- | --- | --- |
| Correção compatível (patch) | Corrigir um alerta omitido ou preservar zeros na leitura | 4.1.0 → 4.1.1 |
| Funcionalidade compatível (minor) | Reconhecer outro documento ou oferecer exportação opcional | 4.1.0 → 4.2.0 |
| Mudança incompatível (major) | Remover uma ação ou quebrar o formato de integração | 4.1.0 → 5.0.0 |

Em uma entrega com várias mudanças, prevalece o maior impacto. Ao subir major ou minor, zere os componentes à direita. Documentação, testes isolados, planejamento e commits de trabalho dispensam mudança de versão.

## Pré-releases

Escolha a versão estável pretendida e incremente o contador a cada nova entrega para teste. Durante esse ciclo, correções e funcionalidades podem entrar na próxima pré-release do mesmo alvo.

1. **Alpha** — desenvolvimento ativo, por exemplo `4.1.0-alpha.3` e `4.1.0-alpha.4`.
2. **Beta** — escopo concluído e em validação de uso real, começando em `4.1.0-beta.1`.
3. **RC** — candidata à publicação, começando em `4.1.0-rc.1`.
4. **Estável** — sem sufixo, por exemplo `4.1.0`.

Reinicie o contador em 1 ao trocar de fase. A publicação de uma entrega já testada mantém sua versão e seu conteúdo. Se o pacote mudar depois de distribuído, prepare outra versão. Preserve as tags e os pacotes anteriores à migração de `4.1-alpha.2.6.30` para `4.1.0-alpha.3`.

## Fonte única

Edite apenas a constante `VERSION` em [core/versao.py](core/versao.py) para definir o número do aplicativo. O módulo deriva as demais identificações. Exemplo da primeira entrega no novo padrão:

| Uso | Identificação |
| --- | --- |
| Código | `4.1.0-alpha.3` |
| Título de release e instaladores | SamuelOCR 4.1.0 Alpha 3 |
| Rodapé Markdown | Gerado pelo SamuelOCR 4.1.0 Alpha 3 |
| Tag sugerida | `v4.1.0-alpha.3` |
| Pacotes | `SamuelOCR-4.1.0-alpha.3-macos.zip` e `SamuelOCR-4.1.0-alpha.3-windows.zip` |
| Extensão MSIX | `4.1.0.38` |

O MSIX usa quatro números. A revisão anterior era 37. Para preservar a ordem, somamos 35 ao contador Alpha, 20000 ao Beta e 40000 ao RC. A estável usa 65535. O projeto aceita contadores de 1 a 9999. Os caminhos legados de instalação permanecem fixos para preservar atalhos e atualizações.

## Antes de entregar

- Consulte a versão e a tag com `python3 -c 'from core.versao import APP_TITLE, TAG; print(APP_TITLE, TAG)'`.
- Atualize o [changelog](CHANGELOG.md), o [estado](STATUS.md) e o [planejamento](docs/Melhorias-Futuras.md). Diferencie teste local de publicação.
- Siga o [guia de desenvolvimento](DESENVOLVIMENTO.md). O build gera os títulos dos arquivos LEIA-ME. No Windows, `explorer\build.cmd` usa Python para gerar o manifesto em `explorer/stage/` antes do MSIX.
- Confira testes, rodapés, nomes dos ZIPs e instaladores. Crie tags e publique no GitHub somente quando solicitado.
