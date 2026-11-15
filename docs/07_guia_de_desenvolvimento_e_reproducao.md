# Guia de Engenharia, Testes e Reprodução

Este guia prático fornece as instruções detalhadas para configurar o ambiente de desenvolvimento, executar a aplicação interativa, utilizar a CLI de terminal `margem`, rodar a suíte de testes automatizados com medição de cobertura, verificar padrões de código e executar pipelines de ingestão de dados.

---

## Requisitos de Sistema

* **Sistema Operacional:** Linux, macOS ou Windows 10/11 (x86_64 ou ARM64);
* **Interpretador Python:** Python 3.12 ou superior;
* **Gerenciador de Dependências:** [Astral uv](https://docs.astral.sh/uv/) (versão $\ge 0.1.0$).

> **Nota sobre o uv:** O Astral `uv` é o gerenciador de pacotes e resolvedor de dependências padrão deste projeto. Substitui com extrema velocidade o `pip`, `poetry` e `pipenv`. Não é necessário criar ambientes virtuais manualmente: o `uv` gerencia o diretório `.venv` de forma hermética.

---

## Instalação e Configuração do Ambiente

### 1. Clonar o Repositório
```bash
git clone https://github.com/alexcamargos/margem_eleitoral.git
cd margem_eleitoral
```

### 2. Instalar Dependências e Ferramentas de Desenvolvimento
O comando a seguir cria o ambiente virtual isolado em `.venv`, resolve todas as restrições do arquivo `pyproject.toml` e instala os pacotes de produção e de desenvolvimento (use `--group dev` ou `--all-groups` para incluir também o grupo `[dependency-groups] dev`, onde reside `playwright`):

```bash
uv sync --extra dev
```

---

## Como Executar a Aplicação Interativa
A aplicação foi configurada com um script de entrada nativo registrado no `pyproject.toml`, permitindo inicialização direta via terminal:

### Modo Primário Recomendado
```bash
uv run app
```

### Modos Alternativos Suportados
Você também pode disparar a aplicação pelo ponto de entrada unificado na raiz do projeto ou diretamente pelo Streamlit:
```bash
uv run python main.py
# ou com subcomando e flags do Streamlit:
uv run python main.py app --server.port 8502
```

Ou pelo comando verboso tradicional do Streamlit:
```bash
uv run streamlit run main.py
# ou: uv run streamlit run src/presentation/app.py
```

Após o disparo, a interface estará acessível no navegador padrão no endereço local:
`http://localhost:8501`

---

## Interface de Linha de Comando (CLI `margem`)

O utilitário CLI `margem` (`src/cli.py`, também acessível via `uv run python main.py <subcomando>`) oferece controle total sobre dados, auditoria, ingestão e ajuste de modelos diretamente pelo terminal:

### 1. Consultar Status do Ciclo Eleitoral
```bash
uv run margem status --year 2026 --turno 2
```
Exibe apuração oficial, total de pesquisas disponíveis, pesquisas de véspera, institutos monitorados e status da sincronização do 2º Turno.

### 2. Sincronizar Pesquisas Oficiais ou Feed Web
```bash
# Sincronização padrão (pesquisas do 2º turno de 2026)
uv run margem sync --year 2026

# Sincronização oficial junto ao censo/pacote do TSE por turno
uv run margem sync --year 2026 --official --turno 1 --force

# Sincronização via feed web aberto estruturado
uv run margem sync --year 2026 --feed-url "https://exemplo.com/feed_pesquisas.json"
```

### 3. Auditar Pesquisas contra o Censo Oficial do PesqEle
```bash
uv run margem audit --year 2026
```
Cruza os protocolos das pesquisas cadastradas com os registros formais do TSE e relata a taxa de conformidade cadastral e eventuais divergências.

### 4. Inserir Nova Pesquisa Manualmente (com Blindagem do Gatekeeper)
```bash
uv run margem add-poll --year 2026 --turno 2 \
  --registro "BR-01115/2026" \
  --instituto "Datafolha" \
  --dt-inicio "2026-10-21" --dt-fim "2026-10-23" --dt-divulgacao "2026-10-24" \
  --amostra 2000 --margem 2.0 --metodologia "PRESENCIAL_DOMICILIAR" --deff 1.35 \
  --voto "Lula=47.5" --voto "Flávio Bolsonaro=48.0" \
  --brancos-nulos 3.0 --indecisos 1.5 \
  --abrangencia "NACIONAL" --uf "BR" --regiao "BR"
```
Também aceita `--tier`, `--url-fonte` e `--url-tse`. Aplica validações e acrescenta uma linha ao CSV presidencial bruto existente. Os votos são gravados somente em colunas de candidatos já presentes no cabeçalho; confira nomes e arquivo antes e depois da operação. Em seguida, solicita a atualização do Parquet.

### 5. Executar o Pipeline de Processamento (ETL)
```bash
uv run margem process --year 2026 --turno 2
```
*(Ao executar `src/ingestion/pipeline.py` diretamente com `--year all`, o fluxo standalone processa atualmente os ciclos `[2026, 2022]` do diretório `presidente/`.)*

### 6. Executar e Ajustar Modelos Preditivos via Terminal
```bash
uv run margem predict --year 2026 --turno 2 --simulations 10000 --tau 14.0
```
Gera a projeção do agregador e do modelo preditivo (suporta também `--cutoff YYYY-MM-DD`). Na CLI, `--tau` tem padrão `7.0` e é aplicado tanto a `half_life_days` do agregador quanto a `tau_days` do modelo preditivo, sobrescrevendo o padrão `14.0` de `config/settings.yaml`. O corte usa a data de fim de campo e não verifica a data de divulgação; a disponibilidade histórica requer conferência adicional.

---

## Suíte de Testes Automatizados e Cobertura

O projeto adota uma rigorosa política de garantia de qualidade (QA) baseada em testes funcionais nativos do `pytest`, sem uso do módulo legado `unittest`.

### 1. Executar Todos os Testes
Para rodar a suíte completa:

```bash
uv run pytest tests/
```

### 2. Executar Testes com Relatório Detalhado de Cobertura
Para medir a cobertura linha a linha sobre todos os módulos de `src/`:

```bash
uv run pytest --cov=src --cov-report=term-missing tests/
```

### 3. Inventário dos Arquivos de Teste
* `tests/test_aggregator.py`: Decaimento exponencial, meias-vidas e bandas de credibilidade.
* `tests/test_app.py`: Inicialização do estado de sessão, seletores, montagem de abas e roteamento do entrypoint `main.py`.
* `tests/test_cli.py`: Subcomandos da CLI `margem` (`status`, `sync`, `add-poll`, `audit`, `process`, `predict`, `collect`).
* `tests/test_components.py`: Construção das figuras Plotly para Forest Plot, Small Multiples e barras segmentadas.
* `tests/test_data_loader.py`: Carregamento colunar Parquet, conversão de schemas e filtros de sessão.
* `tests/test_documentation_modal.py`: Renderização do modal metodológico com abas técnica e não-técnica.
* `tests/test_etl_pipeline.py`: Fluxo de ponta a ponta de extração, transformação e carga em disco.
* `tests/test_executive_story_cards.py`: Renderização dos Hero Cards com status competitivo e nowcasting.
* `tests/test_gatekeeper.py`: Portões de integridade eleitoral do 2º Turno (binariedade e partição 100%).
* `tests/test_house_effects.py`: Ajuste OLS/GLM, tabelas ANOVA de Tipo II e grid de tilt contemporâneo.
* `tests/test_hypothesis_tests.py`: Testes $t$ pareado, Wilcoxon, binomial de cobertura e Total Survey Error.
* `tests/test_metrics.py`: Conferência numérica de Mosteller $M_3$, $M_5$, Log-Odds $A$, Erro Ponderado $EP$ e Monte Carlo.
* `tests/test_multi_office_collector.py`: Coleta multi-ano (2018, 2022, 2026) e multi-cargo (Gov/Sen).
* `tests/test_normalizer.py`: Harmonização de institutos, remoção de acentos Unicode e taxonomia metodológica.
* `tests/test_phase_aggregation.py`: Agregação por fases de campanha e janelas temporais.
* `tests/test_polls_list_modal.py`: Modal de listagem e filtragem de pesquisas catalogadas.
* `tests/test_predictive_model.py`: Modelo estado-espaço hierárquico, Colégio Eleitoral e Monte Carlo ($t$-Student $\nu=5$).
* `tests/test_rejection_analysis.py`: Médias de rejeição, teto eleitoral e Cleveland Dot Plot.
* `tests/test_schemas.py`: Contratos Pydantic v2 de pesquisas, resultados oficiais e cronologia de campo.
* `tests/test_second_round_sync.py`: Sincronização de pesquisas de 2º Turno via feed/coletor e reatividade do carregador.
* `tests/test_sensitivity_analysis.py`: Avaliação comparativa das 13 variantes metodológicas ($S0$ a $S11$).
* `tests/test_story_acts.py`: Renderização segura e sem exceções do guia e dos seis atos da aplicação.
* `tests/test_tse_cross_validation.py`: Validação cruzada com o censo do PesqEle do TSE.
* `tests/test_valid_votes.py`: Conversão canônica para votos válidos e expurgo de não-válidos.
* `tests/test_waterfall_projection_card.py`: Construção do card de projeção Waterfall regional.
* `tests/test_web_poll_extractor.py`: Ingestão, validação e auditoria de pesquisas publicadas na web.

---

## Verificação de Lint e Padronização de Código

O projeto impõe conformidade estrita com o PEP 8 utilizando o [Ruff](https://docs.astral.sh/ruff/):

```bash
uv run ruff check main.py src/ tests/
```

Para formatar o código automaticamente:
```bash
uv run ruff format main.py src/ tests/
```

---

## Execução da Raspagem Multi-Cargo em Lote (`collect`)

Para sincronizar e expandir o banco de pesquisas para todos os cargos e ciclos suportados pelo `MultiOfficeCollector` (`run_full_sync()`):
```bash
uv run margem collect --cargos presidente governador senador --anos 2026 2022 2018
# ou via ponto de entrada unificado:
uv run python main.py collect --cargos presidente governador senador --anos 2026 2022 2018
```
*(No subcomando atual, `--cargos` e `--anos` registram o escopo solicitado no log, enquanto `run_full_sync()` executa a coleta completa configurada.)*

---

## Garantia de Reprodutibilidade Científica

Para facilitar a reprodução, registre também a versão do código, os dados de entrada, os filtros e os parâmetros:
* **Semente Aleatória Fixa:** O gerador de números pseudo-aleatórios do NumPy na simulação estocástica de Monte Carlo utiliza semente fixa determinística (`random_seed=42`);
* **Taxonomia Imutável:** Mapeamentos de institutos e métodos residem em arquivo de configuração estático versionado (`config/taxonomy_mapping.yaml`);
* **Trava de Dependências:** O arquivo `uv.lock` bloqueia os hashes exatos de cada dependência do ambiente, ajudando a controlar versões; resultados podem variar com dados, ambiente ou versões.
