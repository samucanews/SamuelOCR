# Histórico do SamuelOCR

Resumo das rodadas recentes. Consulte `git log --oneline` para o histórico completo.

## Ainda não publicado — 4.1.0-alpha.6

- O Markdown Inteligente sinaliza uma diferença de um algarismo entre dois CPFs associados ao mesmo nome completo em documentos distintos. Mostra a posição, as fontes e o resultado de cada cálculo. Mantém as leituras originais e pede conferência de possíveis homônimos.
- O Markdown individual e o consolidado identificam o município emissor em cabeçalhos de prefeitura, inclusive quando há uma sigla da guia entre linhas. O endereço do contribuinte fica separado. O cálculo do DV municipal continua pendente.

## Ainda não publicado — 4.1.0-alpha.5

- O Markdown individual distingue livro e folha de notas, matrícula atual e registro anterior. Indica quando a informação veio de uma leitura alternativa e separa a data do ato da possível emissão da certidão em formatos reconhecidos.
- O Markdown Inteligente compara a referência citada em escrituras de diferentes naturezas com o quadro de registro anterior. Números iguais em livros diferentes permanecem separados. O relatório cita as páginas e pede revisão de ofícios incertos, candidatos concorrentes e diferenças na numeração da guia de IPTU.

## Ainda não publicado — 4.1.0-alpha.4

- O SamuelOCR compara o campo de matrícula de fichas tabulares com o CNM e informa quando o número depende de uma leitura alternativa.
- O Markdown Inteligente relaciona a ficha à escritura pelo número de matrícula, registro de imóveis e município. Mostra as duas fontes e pede conferência quando há mais de um CNM candidato.

## Ainda não publicado — 4.1.0-alpha.3

- O Markdown Inteligente mostra e conta o conflito entre o CNM e a matrícula ou o livro do cabeçalho na mesma página. O aviso cita a fonte e os valores divergentes. O Markdown individual também sinaliza o conflito no início.
- Os pacotes, os instaladores e os rodapés seguem o [novo padrão de versão](VERSIONAMENTO.md). O consolidado continua reconhecendo documentos com o rodapé anterior.

## 4.1-alpha.2.6.30 — 30/12/2026

- O Markdown Inteligente relaciona pessoas e organiza a cronologia de certidões.
- A análise distingue averbações, normaliza cartórios e sinaliza datas divergentes
  entre nome e conteúdo do arquivo, preservando o original.

## 4.1-alpha.2.6.25

- Reconhecimento de dados técnicos em capturas e reconstrução de tabelas.
- Detecção de sobreposições, cronologia de eventos e redução de alertas.

## 4.1-alpha.2.6.19

- Comparação de leituras por campo e linha e sinalização de divergências de OCR.
