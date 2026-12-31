# Arquitetura do SamuelOCR

O aplicativo gera Markdown de documentos e imagens. O núcleo em Python
é compartilhado entre macOS e Windows.

| Área | Onde começar |
| --- | --- |
| Entrada e leitura | `core/engine.py`, `core/leitura.py`, `core/ocr_reading.py` |
| Qualidade e revisão | `core/quality.py`, `core/review.py` |
| Consolidação | `core/inteligente.py`, `core/cruzamento.py`, `core/vinculos.py` |
| Registro civil e datas | `core/registro_civil.py`, `core/validade.py` |
| Referências imobiliárias | `core/origem_imovel.py`, `core/cnm.py`, `core/imoveis.py` |
| CNH | `core/modelo_cnh.py`, `core/cnhcheck.py`, `core/resumo_cnh.py` |
| Identificadores | `core/cpfcheck.py`, `core/cnpjcheck.py`, `core/cnm.py` |
| Classificação, recortes veiculares, RENAVAM, VIN e placas | `core/veiculos.py`, `core/campos_veiculares.py`, `core/renavam.py`, `core/vin.py`, `core/placas.py` |
| Número do CRV, códigos de segurança e motor | `core/identificadores_veiculares.py` |
| Releitura de nomes e razões sociais com posição e confiança do OCR | `core/nomes_veiculares.py` |
| Papéis no formulário, veículos por perfil e coincidências de sobrenomes | `core/vinculos_veiculares.py` |
| Qualidade e comparação de recortes veiculares | `core/evidencia_veicular.py` |
| Capturas | `core/rede.py`, `core/tabelas.py`, `core/sobreposicao.py`, `core/cronologia.py` |
| Integrações | `macos/` para Finder e Vision, `windows/` e `explorer/` para Windows |
| Versão e pacotes | `core/versao.py`, `build.py`, `.github/workflows/build.yml` |

Ao comparar Vision e Tesseract, mantenha a origem das leituras. No consolidado,
separe os dados por pessoa ou entidade e destaque divergências sem repetir
toda a transcrição bruta. Consulte o [padrão](docs/Padrao-Markdown-Inteligente.md)
e os [guias de cálculo](docs/Calculos/README.md).
