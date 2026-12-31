# Histórico de alterações do SamuelOCR

As mudanças estão agrupadas por versão publicada, da mais recente para a mais antiga. Cada entrada reúne também as melhorias intermediárias incluídas no pacote.

[Baixar versões](https://github.com/samucanews/SamuelOCR/releases) · [Guia de uso](README.md)

## Ainda não publicado — 4.1.0-alpha.17

- Relê nomes e razões sociais com grafia incerta e mostra alternativas repetidas ao lado da leitura original.
- Separa vínculos documentais parciais de arquivos sem vínculo. Destaca o CPF alternativo preferencial pelo cálculo sem associá-lo automaticamente a uma pessoa.
- Avisa quando há grafias divergentes e quando uma placa com formato compatível acompanha uma leitura fora do padrão.

## Ainda não publicado — 4.1.0-alpha.16

- Distingue proprietário indicado, proprietário anterior, comprador e vendedor com referências à página e às linhas da transcrição.
- Reúne veículos por CPF ou CNPJ no Markdown Inteligente. Mantém nomes com CPF divergente no recorte para conferência e sinaliza identificadores veiculares repetidos ou incompatíveis.
- Mostra sobrenomes simples e compostos em comum entre arquivos, preservando os perfis separados.

## Ainda não publicado — 4.1.0-alpha.15

- Identifica possíveis fragmentos veiculares quando faltam os títulos e há campos suficientes na mesma página.
- Relê a linha inferior de números sobrepostos e testa filtros de cor e recortes menores em campos de motor atravessados por assinaturas ou carimbos.
- Ordena candidatos de placas e identificadores auxiliares pela qualidade do recorte, repetição e concordância entre mecanismos. Resume alternativas mais fracas e preserva a auditoria individual e os alertas.
- Avisa quando leituras da potência em CV divergem.

## Ainda não publicado — 4.1.0-alpha.14

- Separa número do CRV, códigos de segurança e motor por página nos dois relatórios. Indica campos mascarados, leituras parciais e divergências. Mantém os códigos completos na auditoria individual.
- Tenta reler os campos por recortes locais, inclusive em cabeçalhos sobrepostos de CRV em papel.
- Evita atribuir códigos de segurança ao RENAVAM ausente e confundir números de motor com CPF ou CNPJ.

## Ainda não publicado — 4.1.0-alpha.13

- Distingue placas antigas e Mercosul em formulários veiculares. Separa os campos atual e anterior e indica a UF quando legível.
- Relê regiões da imagem quando há dúvida. Os dois relatórios destacam coincidências e posições divergentes sem substituir a transcrição.

## Ainda não publicado — 4.1.0-alpha.12

- Reconhece a sigla do órgão e a UF após o título veicular quando os campos próximos confirmam o modelo.
- Confere o chassi e o ano-modelo nos dois relatórios. Calcula a posição 9 somente com referência explícita à regra americana.
- Tenta reler o chassi em recortes locais e preserva as leituras conflitantes para conferência.

## Ainda não publicado — 4.1.0-alpha.11

- Reconhece títulos veiculares precedidos por DENATRAN, SENATRAN ou DETRAN, inclusive com UF, quando os campos próximos sustentam a classificação.
- Os relatórios individual e consolidado indicam campos de CPF e RENAVAM sem leitura confiável. O aplicativo tenta reler os campos em recortes com contraste ajustado, preserva a transcrição e identifica os candidatos para conferência.

## Ainda não publicado — 4.1.0-alpha.10

- Reconhece o CRLV-e quando o OCR junta o título eletrônico a rótulos conhecidos da coluna vizinha.
- Evita sugerir como CPF as repetições de RENAVAM ou código de segurança identificados na mesma página. Mantém os CPFs explícitos e as leituras originais.
- Identifica rótulos de segurança veiculares e evita interpretar o código como domínio e porta de rede.

## Ainda não publicado — 4.1.0-alpha.9

- Os dois Markdown mostram a origem das leituras de RENAVAM, conferem o dígito dos formatos de 9 e 11 algarismos e apontam diferenças sem substituir o texto. O consolidado sinaliza coincidências matematicamente compatíveis.
- O detector de CPF desconsidera ocorrências reconhecidas como RENAVAM ou grupos de pagamento da guia junto ao documento veicular.

## Ainda não publicado — 4.1.0-alpha.8

- Corrige a ausência de `veiculos.py` na instalação da Alpha 7 para macOS, que impedia a conversão pelo Finder. O instalador copia e confere todos os módulos do pacote e executa os testes na pasta de destino.

## Ainda não publicado — 4.1.0-alpha.7

- O Markdown individual e o Inteligente indicam a página, o modelo provável e os rótulos encontrados em CRV e CRLV de padrão impresso, CRLV-e, ATPV-e e recibos de transferência. Casos ambíguos permanecem na leitura geral.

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

## [4.1-alpha.2.6.30](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.30) — 30/12/2026

### Certidões e vínculos entre pessoas

- **Vínculos documentados.** O Markdown Inteligente reúne vias do mesmo assento e apresenta os cônjuges, as fontes e as menções a averbações. Sem matrícula, sinaliza coincidências para revisão.
- **Histórico das vias.** O relatório distingue casamento, registro, emissão e averbação. Destaca a emissão confirmada mais recente e separa as vias sem data. Só compara a idade da certidão com um prazo quando ele é informado.
- **Identificação do cartório.** A comparação reconhece grafias como “primeiro” e “1º” e exige evidências adicionais para reunir serventias. Contatos e CNPJ identificados como pertencentes ao cartório ficam junto aos dados dele.
- **Datas no nome do arquivo.** O Markdown individual e o consolidado avisam quando a data do nome diverge da emissão identificada. O aviso preserva as duas datas e o nome original.

## [4.1-alpha.2.6.25](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1-alpha.2.6.25) — 30/12/2026

### Capturas de tela e tabelas

- O reconhecimento associa domínios, endereços de rede e horários às respectivas linhas, inclusive em capturas com fundo escuro.
- O consolidado organiza eventos em ordem cronológica, identifica sobreposições entre capturas e separa registros sem posição temporal segura.
- Avisos repetidos são agrupados por campo e linha. As alternativas e as fontes continuam disponíveis para conferência.

### Melhorias intermediárias incluídas no pacote

- **4.1-alpha.2.6.19** — comparação das leituras de OCR por campo e por linha, com indicação de confiança e divergências entre grafias semelhantes.
- **4.1-alpha.2.6.13** — revisão dos resumos de CNH, das observações e das datas de validade. O consolidado organiza perfis e mantém referências aos arquivos individuais para auditoria.
- **4.1-alpha.2** — leitura de PDFs e imagens dentro de ZIPs, com indicação de itens pendentes. O cruzamento passou a reunir dados complementares de pessoas, empresas, registros civis e imóveis.
- **Windows** — correção das quebras de linha no Markdown individual e no texto copiado.

## [4.1 Alpha 1](https://github.com/samucanews/SamuelOCR/releases/tag/v4.1.0-alpha.1) — 29/12/2026

- A ação **Criar Markdown Inteligente** chegou ao Finder e ao Explorador do Windows. Ela reúne a análise do lote em um relatório, indica coincidências e divergências entre documentos e preserva as conversões individuais.
