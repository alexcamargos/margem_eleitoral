# Procedência e auditoria dos dados

## Apuração

O resultado presidencial do segundo turno de 2026 foi conferido com o JSON
do TSE indicado no arquivo processado. O snapshot bruto é identificado pelo
SHA-256 da resposta. O campo `fonte_gerada_em` registra o horário informado
pelo TSE e `coletado_em` indica quando o projeto consultou a fonte.
A apuração aparece como concluída quando o TSE informa o estado final e
todas as seções estão totalizadas. Versões históricas anteriores podem
carecer do horário de coleta.

## Pesquisas

A origem editorial de cada percentual é o relatório do instituto ou a
divulgação da contratante. O projeto confere protocolo, instituto, datas e
amostra no PesqEle. Se houver diferença entre a amostra planejada e a realizada,
a decisão de curadoria registra as duas e informa qual foi usada.

O comando de coleta gera um inventário local com status pendente. A resposta
original, o endereço usado, o SHA-256 e o horário da consulta ficam em
`data/raw/2026/presidente/feed_snapshots/`. O inventário em
`data/interim/2026/presidente/` mantém os percentuais na base original e
preserva a série parcial do primeiro turno para conferência. A data declarada
pelo fornecedor é metadado da coleta. As análises são executadas sobre a edição
curada.

O manifesto local `data/interim/2026/presidente/revisao_2026.json` registra:

- `ano`, `conferido_em`, `responsavel` e a lista `pesquisas`.
- Para cada entrada, `situacao`. As aprovadas trazem `conferencia_registro`,
  `conferencia_publicacao`, `divergencia_registro` quando aplicável e
  `dados` no formato de `PesquisaEleitoralSchema`.
- Para aprovar um cenário de primeiro turno, a entrada deve declarar
  `cenario_completo` e incluir a composição correspondente.

Quando a publicação informa votos válidos, esses valores são preservados.
Caso divulgue apenas totais para os dois finalistas ou um cenário completo,
podem-se calcular os válidos sobre a soma das intenções nominais. Quando
a publicação informa apenas válidos, o campo `votos_totais` fica vazio.
Grupos de respostas combinados permanecem descritos no manifesto.

```powershell
uv run --locked margem curate --year 2026 --reviews data/interim/2026/presidente/revisao_2026.json
uv run --locked streamlit run main.py
```

O Parquet local resultante guarda a data de geração e o hash do manifesto.
O painel presidencial de 2026 lê esse Parquet e a apuração processada. Para a
comparação de véspera, entram pesquisas cujo campo terminou entre três dias
antes da eleição e a véspera e cuja divulgação ocorreu até a véspera, inclusive.
A previsão, a rejeição e os testes inferenciais de 2026 dependem de curadoria
adicional. Os ciclos históricos podem ser consultados no painel.
