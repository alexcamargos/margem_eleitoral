# Margem Eleitoral: Auditoria e Storytelling Científico de Pesquisas Eleitorais

[![Python Version](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![Package Manager](https://img.shields.io/badge/package%20manager-uv-blueviolet.svg)](https://docs.astral.sh/uv/)
[![Tests](https://img.shields.io/badge/tests-pytest-blue.svg)](https://pytest.org/)
[![Code Style](https://img.shields.io/badge/code%20style-ruff-black.svg)](https://docs.astral.sh/ruff/)
[![Referências](https://img.shields.io/badge/referências-WAPOR%20%7C%20AAPOR-orange.svg)](docs/06_referencias_bibliograficas_e_normas.md)

Aplicação analítica interativa de **Data Storytelling** em Python projetada para auditar tecnicamente as pesquisas de intenção de voto registradas no Tribunal Superior Eleitoral (TSE). Desenvolvida sob uma arquitetura modular extensível a múltiplos anos (2018, 2022 e 2026) e múltiplos cargos eletivos (Presidente, Governador e Senador), com suporte estrutural de expansão contínua para outros anos e pleitos futuros.

O projeto combina testes estatísticos, decomposição descritiva do *Total Survey Error*, cobertura de intervalos e modelos de tendências. A [WAPOR](https://wapor.org/) (*World Association for Public Opinion Research*) e a [AAPOR](https://aapor.org/) (*American Association for Public Opinion Research*) são referências para boas práticas e transparência na pesquisa de opinião. Diferenças entre pesquisa e apuração não identificam suas causas nem comprovam ou descartam fraude.

---

## Visão Geral e Propósito

Nas democracias contemporâneas, divergências entre levantamentos amostrais e a apuração oficial das urnas eletrônicas são frequentemente instrumentalizadas para questionar a lisura do processo eleitoral. 

O projeto **Margem Eleitoral** substitui o debate passional por **evidências matemáticas auditáveis**. A plataforma integra dois pilares visuais e analíticos de referência internacional (inspirados no jornalismo de dados de FiveThirtyEight e Plano Político):

1. **Agregador Dinâmico Contínuo:** Modelo temporal com decaimento exponencial (meia-vida de 14 dias), ponderação por qualidade metodológica e raiz da amostra ($\sqrt{n_i}$), estimando uma média das pesquisas divulgadas por data.
2. **Painel de Auditoria e Desempenho de Institutos:** Plataforma de responsabilização que avalia a precisão de véspera, o viés partidário direcional (*house effects*) e o Erro Ponderado multivariado de cada instituto em relação à apuração oficial do TSE.

---

## Edição presidencial de 2026

A edição local usa pesquisas conferidas nos relatórios dos institutos ou
nas publicações dos contratantes. Mostra a série descritiva e compara os
levantamentos divulgados até a véspera com a apuração do TSE. A previsão e
o diagnóstico inferencial de 2026 dependem da conferência da série.

O comando `margem sync --feed-url` guarda a resposta bruta e gera o inventário
de descoberta. A edição só é gerada pelo comando `margem curate`, a partir
das decisões de conferência. Consulte o
[guia de procedência](docs/08_procedencia_e_auditoria.md) para reproduzir
a edição.

## Guia de pesquisas e os seis atos de análise

O guia **Como funcionam as pesquisas?** fica disponível na barra lateral, independentemente da eleição escolhida:

**O Princípio da Incerteza:**
   * Desmistificação intuitiva do dilema de amostragem ($n \approx 2{.}000$ entrevistados vs. população de $156$ milhões de eleitores);
   * Simulador interativo demonstrando a Lei dos Grandes Números e o Teorema Central do Limite (TCL).

A análise de cada eleição é organizada em seis atos:

1. **Ato 1: O Filme da Eleição (Agregador Dinâmico):**
   * Curva suavizada diária e pontos individuais na data de divulgação;
   * Marcos de campanha destacados sobre a série temporal e alternância entre votos totais e votos válidos.
2. **Ato 2: Quem é Menos Rejeitado? (Termômetro da Rejeição):**
   * Gráfico de halteres (*Dumbbell / Cleveland Dot Plot*) confrontando as taxas de rejeição declaradas instituto a instituto;
   * Cartões executivos de rejeição média e placar competitivo de vantagem de rejeição;
   * Monitoramento contínuo das pesquisas de 2º turno e formulação do teto eleitoral teórico ($`\text{Teto}_i = 100\% - \text{Rejeição}_i`$).
3. **Ato 3: A Prova dos Fatos (Pesquisas de Véspera vs. Urna):**
   * *Forest Plot* confrontando estimativas pontuais e intervalos de confiança de 95% (ajustados com $deff$) contra a linha vertical da apuração do TSE;
   * Taxa de Cobertura Empírica calculada em tempo real com teste binomial exato de calibração.
4. **Ato 4: Anatomia do Erro e Auditoria:**
   * Gráfico de barras segmentadas por faixas de acerto (*Abaixo do Típico* vs. *Erro Típico*) confrontado com a *Faixa do Acaso ($P_{90}$)* derivada via simulação de Monte Carlo sob a hipótese nula ($H_0$);
   * Tabela classificatória interativa com ordenação por Erro Ponderado (EP), erro absoluto do líder, $M_5$ e Log-Odds $A$;
   * Grid de *Small Multiples* exibindo a inclinação (*tilt*) de cada instituto frente ao consenso de pares contemporâneos em janelas de $\pm 7$ dias.
5. **Ato 5: O Veredito Científico:**
   * Diagnóstico inferencial formal: Teste $t$ de Student pareado e Teste de Wilcoxon sobre os resíduos;
   * Decomposição formal do *Total Survey Error* (Groves et al.) em variância teórica, excesso de dispersão, voto útil de última hora (*late swing*) e resíduo estrutural;
   * Interpretação dos testes e das possíveis fontes de diferença, sem atribuição causal automática.
6. **Ato 6: Modelo Preditivo & Previsão Eleitoral:**
   * Modelo de estado-espaço com pós-estratificação pelo Colégio Eleitoral do TSE e calibração empírica pós-1º Turno;
   * Simulação de Monte Carlo com caudas pesadas ($t$-Student, $\nu = 5$) para probabilidades de vitória e envelopes de 95%;
   * Backtest retroativo por fim de campo e divulgação, com métricas do recorte;
   * Sensibilidade recalculada e decomposição da estimativa do próprio modelo.

---

## Invariantes Metodológicas e Princípios Científicos

A metodologia combina escolhas implementadas no projeto com referências da literatura e orientações de transparência da WAPOR e da AAPOR. A lista a seguir descreve os cálculos adotados; não constitui uma certificação de conformidade com os códigos dessas associações:

1. **Regra de Conversão de Votos Válidos:**
   * Nunca compare intenções brutas (com brancos, nulos e indecisos) com a apuração da urna.
   * Toda pesquisa é convertida canonicamente antes de qualquer cálculo de erro:
     $$\hat{p}_{v,i} = 100\frac{\hat{p}_i}{\sum_j \hat{p}_j}$$
   * A normalização distribui proporcionalmente a parcela excluída entre os candidatos informados; candidatos ausentes podem afetar a comparação e o arredondamento pode deixar a soma diferente de 100%.
2. **Critério de véspera:**
   * Entram pesquisas com fim de campo entre três dias antes e o próprio dia da eleição, inclusive. O filtro usa datas, não horas, e pode incluir várias pesquisas do mesmo instituto. As anteriores integram a análise longitudinal.
3. **Efeito de Delineamento ($deff$ de Kish):**
   * O cálculo usa $deff$ assumido; a função de intervalos adota 1,3 por padrão e a simulação da auditoria usa 1,35:
     $$\text{Var}(\hat{p}) = deff \times \frac{\hat{p}(1 - \hat{p})}{n}$$
4. **Métricas de erro (Mosteller; Martin, Traugott e Mockabee):**
   * **Erro absoluto do líder:** Desvio absoluto do candidato líder: $|\hat{p}_{\text{líder}} - P_{\text{líder}}|$.
   * **Mosteller 5 ($M_5$):** Desvio da margem de vitória: $|(\hat{p}_1 - \hat{p}_2) - (P_1 - P_2)|$.
   * **Log-Odds de Viés ($A$):** $\ln \left( \frac{\hat{p}_1 / \hat{p}_2}{P_1 / P_2} \right)$ para testar assimetria direcional na razão de chances.
5. **Formulação Estrutural do Erro Ponderado (EP):**
   $$EP = (1 - a) \times D + a \times F + 0{,}5 \times X$$
   onde $D$ é o erro nas margens com decaimento exponencial por competitividade, $F$ é o Eleitorado Fora do Lugar (Distância de Variação Total $L_1$ / Índice de Duncan) e $X$ é a penalização suave de fronteiras eleitorais.
6. **Distribuição Nula via Simulação de Monte Carlo ($H_0$):**
   * Sorteios multinomiais sobre o resultado oficial com $n_{\text{eff}} = \max(100, \mathrm{round}(n/deff))$ ($10{.}000$ iterações) para estabelecer os percentis objetivos $P_{25}$, mediana $A_{50}$, $P_{75}$ e a **Faixa do Acaso ($P_{90}$)**.
7. **Gatekeeper Eleitoral e Blindagem Constitucional:**
   * Garantia formal de que no 2º Turno haja estritamente 2 candidatos ativos e que o somatório de votos totais, brancos/nulos e indecisos convirja para 100%.

---

## Arquitetura de Software e Tecnologias

A base de código é estruturada em camadas estritamente desacopladas:

```
margem_eleitoral/
├── config/
│   ├── settings.yaml            # Parâmetros de corte temporal, thresholds e metadados
│   └── taxonomy_mapping.yaml    # Harmonização de institutos, métodos e candidatos
├── data/
│   ├── raw/                     # Dados brutos por ano e cargo; fontes compartilhadas em compartilhado/
│   └── processed/               # Dados processados por ano e cargo, em Parquet e JSON
├── docs/                        # Documentação técnica e estatística modular
│   ├── 00_indice_geral.md       # Mapa de leitura e navegação
│   ├── 01_visao_geral_e_arquitetura.md
│   ├── 02_guia_estatistico_para_nao_estatisticos.md
│   ├── 03_metodologia_e_formulacoes_estatisticas.md
│   ├── 04_framework_tse_total_survey_error.md
│   ├── 05_jornada_data_storytelling_e_interface.md
│   ├── 06_referencias_bibliograficas_e_normas.md
│   └── 07_guia_de_desenvolvimento_e_reproducao.md
├── src/
│   ├── analytics/               # Computação estatística pura (sem UI)
│   │   ├── aggregator_model.py  # Média ponderada com decaimento t1/2 = 14 dias
│   │   ├── house_effects.py     # GLM, ANOVA de 2 fatores e tilt longitudinal
│   │   ├── hypothesis_tests.py  # Testes de Wilcoxon, t-Student, Binomial e TSE
│   │   ├── metrics.py           # Mosteller, Log-Odds, Erro Ponderado e Monte Carlo
│   │   ├── predictive_model.py  # Modelo estado-espaço hierárquico e calibração
│   │   ├── rejection_analysis.py # Modelagem de rejeição, teto eleitoral e dumbbell
│   │   └── sensitivity_analysis.py # Reexecução local em cenários alternativos
│   ├── ingestion/               # Coletores de dados e pipelines de ETL
│   │   ├── base.py              # Classe base abstrata para extração eleitoral
│   │   ├── data_loader.py       # Carregador com cache em sessão
│   │   ├── multi_office_collector.py # Coletor multi-ano e multi-cargo
│   │   ├── pesqele_collector.py # Ingestão e censo de registros do PesqEle
│   │   ├── pipeline.py          # Pipeline de transformação e persistência Parquet
│   │   ├── tse_results.py       # Extração oficial da apuração do TSE
│   │   └── web_poll_extractor.py # Extrator e sincronizador de pesquisas web
│   ├── presentation/            # Camada visual e storytelling
│   │   ├── app.py               # Ponto de entrada Streamlit (Dark Theme)
│   │   ├── components/          # Figuras Plotly, modais, Waterfall, Sensibilidade e cards executivos
│   │   └── story_acts/          # Guia de amostragem (act1) e seis atos de análise (act2 a act7)
│   ├── transformations/         # Validação de contratos e normalização
│   │   ├── gatekeeper.py        # Guardião de integridade e regras de 2º Turno
│   │   ├── normalizer.py        # Harmonização taxonômica de nomes e métodos (sem fonética)
│   │   ├── schemas.py           # Contratos estritos Pydantic v2
│   │   └── valid_votes.py       # Algoritmo de conversão para votos válidos
│   └── cli.py                   # Interface de linha de comando (CLI margem)
├── tests/                       # Suíte de testes automatizados (pytest)
├── main.py                      # Ponto de entrada unificado (UI Streamlit, Cloud e CLI)
├── pyproject.toml               # Configuração do projeto, scripts, dependências e linter ruff
├── requirements.txt             # Exportação congelada das dependências de produção
└── uv.lock                      # Trava determinística de dependências
```

Em `data/raw/{ano}/{cargo}/` e `data/processed/{ano}/{cargo}/`, os cargos são `presidente`, `governador` e `senador`. O arquivo nacional bruto de registros PesqEle, que reúne vários cargos, fica em `data/raw/{ano}/compartilhado/`; o censo processado atual é filtrado para presidente em 2022 e 2026. Os resultados oficiais (`resultado_oficial_*.json`) existem atualmente apenas para `presidente` (2018, 2022 e 2026), e os arquivos de rejeição (`rejeicao_*.json`) cobrem apenas `presidente` em 2022 e 2026; `governador` e `senador` possuem apenas os arquivos `pesquisas_*.parquet`. Os nomes dos arquivos preservam ano e turno para facilitar sua identificação fora da pasta.


---

## Como Executar

### 1. Pré-requisitos
* Python 3.12 ou superior
* Gerenciador de dependências [Astral uv](https://docs.astral.sh/uv/)

### 2. Instalação do Ambiente
```bash
uv sync --extra dev
```
*(No `pyproject.toml`, o extra `dev` instala `pytest`, `pytest-mock`, `pytest-cov` e `ruff`; o grupo `[dependency-groups] dev` declara adicionalmente `playwright`.)*

### 3. Execução da Aplicação Interativa
Disparo direto via script registrado:
```bash
uv run app
```

Ou alternativamente pelo ponto de entrada unificado:
```bash
uv run python main.py
# com flags do Streamlit ou ajuda unificada:
uv run python main.py app --server.port 8502
uv run python main.py --help
```
*(ou pelos comandos: `uv run streamlit run main.py` e `uv run streamlit run src/presentation/app.py`)*

### 4. Utilização da Interface de Linha de Comando (CLI `margem`)
O utilitário `margem` (também acionável via `uv run python main.py <subcomando>`) permite gerenciar e consultar dados eleitorais diretamente pelo terminal:

```bash
# Consultar status do ciclo eleitoral e pesquisas catalogadas
uv run margem status --year 2026 --turno 2

# Sincronizar pesquisas oficiais do 2º Turno junto ao TSE ou feed web
uv run margem sync --year 2026

# Conferir a presença dos protocolos no censo do PesqEle
uv run margem audit --year 2026

# Inserir nova pesquisa manualmente sob validação estrita do Gatekeeper
uv run margem add-poll --year 2026 --turno 2 --registro "BR-01115/2026" \
  --instituto "Datafolha" --dt-inicio "2026-10-21" --dt-fim "2026-10-23" \
  --dt-divulgacao "2026-10-24" --amostra 2000 --margem 2.0 \
  --voto "Lula=47.5" --voto "Flávio Bolsonaro=48.0" \
  --brancos-nulos 3.0 --indecisos 1.5

# Executar pipeline completo de ETL para geração de arquivos Parquet
uv run margem process --year 2026 --turno 2

# Executar e ajustar modelos agregador e preditivo via terminal (padrão CLI: --tau 7.0)
uv run margem predict --year 2026 --turno 2 --simulations 10000 --tau 14.0
```

Para raspagem e sincronização multi-cargo em lote (o subcomando `collect` aceita `--cargos` e `--anos` para registro em log e executa `run_full_sync()` para todos os cargos e ciclos configurados):
```bash
uv run margem collect --cargos presidente governador senador --anos 2026 2022 2018
# ou via ponto de entrada unificado:
uv run python main.py collect --cargos presidente governador senador --anos 2026 2022 2018
```

### 5. Execução dos Testes Automatizados e Cobertura
A suíte de testes unitários e de integração pode ser executada com cobertura:
```bash
uv run pytest --cov=src --cov-report=term-missing tests/
```

### 6. Verificação de Lint e Estilo de Código
```bash
uv run ruff check main.py src/ tests/
```

---

## Documentação Técnica de Suporte

A documentação detalhada foi modularizada na pasta [`docs/`](docs/00_indice_geral.md):

* [**Doc 00: Sumário e Mapa de Navegação**](docs/00_indice_geral.md) — Índice temático completo.
* [**Doc 01: Visão Geral e Arquitetura de Software**](docs/01_visao_geral_e_arquitetura.md) — Princípios de SoC, contratos Pydantic v2, Polars/Pandas, Gatekeeper e pipelines Parquet.
* [**Doc 02: Guia Estatístico para Não-Estatísticos**](docs/02_guia_estatistico_para_nao_estatisticos.md) — Explicações pedagógicas sem jargões: analogia do exame de sangue, margem de erro, votos válidos e $deff$.
* [**Doc 03: Metodologia e Formulações Estatísticas**](docs/03_metodologia_e_formulacoes_estatisticas.md) — Deduções matemáticas exaustivas em LaTeX: Erro Ponderado, Agregador, Rejeição e Modelo Preditivo.
* [**Doc 04: Framework de Total Survey Error (TSE)**](docs/04_framework_tse_total_survey_error.md) — Modelo de Groves et al. aplicado ao Brasil, abstenção diferencial e testes de hipótese e limites de interpretação.
* [**Doc 05: Jornada de Storytelling e Interface**](docs/05_jornada_data_storytelling_e_interface.md) — Roteiro do guia independente e dos 6 atos, componentes visuais em Plotly, dark mode e sincronização do 2º Turno.
* [**Doc 06: Referências Bibliográficas e Normas**](docs/06_referencias_bibliograficas_e_normas.md) — Normas WAPOR/AAPOR, legislação do TSE e bibliografia científica seminal (Mosteller, Kish, Groves, Gelman, Silver).
* [**Doc 07: Guia de Engenharia e Reprodução**](docs/07_guia_de_desenvolvimento_e_reproducao.md) — Manual prático de operação, testes, instruções de cobertura, linters e pipelines de dados.

---

## Referências Principais

* **Mosteller, F. et al. (1949).** *The Pre-Election Polls of 1948*. Social Science Research Council.
* **Kish, L. (1965).** *Survey Sampling*. John Wiley & Sons.
* **Groves, R. M. et al. (2004).** *Survey Methodology*. John Wiley & Sons.
* **Martin, E. A., Traugott, M. W., & Mockabee, S. T. (2005).** "A Review and Proposal for a New Measure of Poll Accuracy". *Public Opinion Quarterly*, 69(4), 542–569.
* **Biemer, P. P. (2010).** "Total Survey Error: Design, Implementation, and Evaluation". *Public Opinion Quarterly*, 74(5), 817–848.
* **Silver, N. (2012).** *The Signal and the Noise*. Penguin Press.
* **WAPOR / AAPOR.** Códigos de ética e boas práticas para pesquisa de opinião; versões e links na [bibliografia](docs/06_referencias_bibliograficas_e_normas.md).
