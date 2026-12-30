# SamuelOCR — melhorias futuras

Itens para avaliar após a rodada 4.1-alpha.2.6.13. Só retomar com exemplos de uso ou falhas reproduzíveis. Usar amostras fictícias ou anonimizadas nos testes versionados.

## Automação e integrações

- [ ] Exportar JSON opcional com versão do esquema, valor, alternativas, marcadores e origem por arquivo, página e motor. Manter o Markdown como saída padrão.
- [ ] Definir um esquema comum para pessoas, entidades, identificadores, datas, evidências e alertas, com regras específicas para CNH, RG, CRLV, certidão e comprovante.
- [ ] Avaliar integrações com sistemas externos mediante escolha explícita do usuário.
- [ ] Avaliar preenchimento assistido de formulários com revisão antes do envio.

## Qualidade e cobertura

- [ ] Calibrar confiança por campo com amostras de referência. Medir separadamente reconhecimento, dígitos verificadores, vigência e restrições.
- [ ] Ampliar a identificação de espelho, RENACH e código de segurança por geração e posição, sem confundir com registro ou CPF.
- [ ] Incluir gerações antigas e novas conforme surgirem amostras. Testar fotos inclinadas, cópias monocromáticas e páginas com vários titulares.
- [ ] Comparar modelos de IA com o mesmo lote fictício e gabarito separado. Medir trocas de titular, inferências indevidas e dados ausentes.
- [ ] Avaliar acesso opcional às evidências detalhadas por campo, sem repetir tentativas completas do OCR no consolidado.

## Distribuição

- [ ] Avaliar pacotes independentes de Homebrew e da instalação manual do Python, incluindo atualização, licenças e assinatura.
