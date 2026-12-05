# Framework de Total Survey Error (TSE) e interpretação das pesquisas

O projeto **Margem Eleitoral** adota o paradigma científico do **Total Survey Error (TSE)** — *Erro Total de Pesquisa* — formalizado por Robert Groves et al. (2004) e Paul Biemer (2010), como referência para organizar fontes possíveis de erro. Os cálculos não identificam sozinhos as causas de divergências nem investigam a integridade da apuração.

---

## O Paradigma do Total Survey Error

No senso comum e no debate político desinformado, existe a falsa presunção de que a **margem de erro amostral** divulgada pelos institutos representaria o erro total máximo possível da pesquisa. Quando a apuração da urna difere da estimativa por um valor superior à margem teórica, setores insatisfeitos frequentemente concluem, sem respaldo técnico, que houve "manipulação" ou "fraude".

A ciência de amostragem moderna demonstra que o erro amostral estocástico é apenas **uma entre diversas fontes concorrentes de erro** em um levantamento empírico. O framework TSE divide o processo em duas dimensões fundamentais:

```
                          Total Survey Error (TSE)
                                     │
           ┌─────────────────────────┴─────────────────────────┐
           ▼                                                   ▼
┌─────────────────────────────────┐   ┌─────────────────────────────────┐
│     Erro de Representação       │   │       Erro de Medição           │
│    (Quem nós entrevistamos?)   │   │  (O que o eleitor nos disse?)   │
├─────────────────────────────────┤   ├─────────────────────────────────┤
│ • Erro Amostral Estocástico     │   │ • Erro de Instrumento (Perguntas)│
│ • Erro de Cobertura             │   │ • Efeito do Entrevistador       │
│ • Não-Resposta Diferencial      │   │ • Voto Envergonhado / Desejab.  │
│ • Abstenção Diferencial (Urna)  │   │ • Volatilidade / Decisão Tardia │
└─────────────────────────────────┘   └─────────────────────────────────┘
```

---

## Fontes de Incerteza no Contexto Eleitoral Brasileiro

Na interpretação de pesquisas eleitorais, as fontes a seguir são possibilidades a considerar; não são estimativas causais produzidas pelo sistema:

### 1. Erro Amostral Estocástico
Decorre da seleção de uma amostra de tamanho $n$ (tipicamente $2{.}000$ a $3{.}000$ eleitores) em vez do censo completo de $156$ milhões de eleitores.
* **Comportamento:** É simétrico, não-intencional e previsível pelas leis da probabilidade (Teorema Central do Limite).
* **Mitigação:** Incorporação do fator de delineamento ($deff \approx 1{,}35$) para compensar a amostragem conglomerada por setores censitários e cotas.

### 2. Erro de Cobertura
Ocorre quando o desenho da amostragem não atinge fatias específicas do eleitorado com a mesma probabilidade:
* **Pesquisas Telefônicas (CATI):** Dependem de posse de telefone celular ativo. Podem sub-representar populações de áreas rurais isoladas, eleitores de extrema vulnerabilidade social ou indivíduos que habitualmente não atendem chamadas de números desconhecidos.
* **Pesquisas Presenciais Domiciliares:** Podem enfrentar barreiras de acesso em condomínios fechados de alta renda ou em áreas urbanas de risco com restrições de segurança pública.

### 3. Erro de Não-Resposta Diferencial
Constitui o principal desafio metodológico contemporâneo da pesquisa de opinião pública mundial.
* Se a taxa de recusa em responder ao questionário fosse homogênea e aleatória em todo o país, a representatividade da amostra seria preservada.
* Contudo, quando a propensão a recusar a entrevista está **politicamente correlacionada** (por exemplo, eleitores desconfiados de instituições ou alinhados a discursos anti-sistema recusando participar da pesquisa em proporção maior que eleitores moderados), o instituto subestima involuntariamente esse segmento, a menos que utilize esquemas sofisticados de pós-estratificação.

### 4. Decisão de Última Hora e Voto Útil (Late Swing)
Pesquisas eleitorais não são urnas antecipadas. O eleitorado brasileiro toma decisões estratégicas cruciais na reta final:
* **Movimentação Pré-Véspera e Véspera ($T-3$ a $T-0$):** Parte do eleitorado pode decidir ou mudar de intenção após o campo da pesquisa.
* **Voto Útil:** Eleitores de terceira via ou candidaturas menores frequentemente migram seus votos de forma abrupta para o primeiro colocado para tentar liquidar a disputa no 1º turno, ou para o segundo colocado para forçar a realização do 2º turno.

### 5. Abstenção Diferencial no Comparecimento à Urna
No Brasil, o voto é formalmente obrigatório, mas a taxa de abstenção histórica gira em torno de **20% a 21%** no primeiro turno (cerca de $30$ a $32$ milhões de cidadãos ausentes).
* A intenção declarada em uma pesquisa pode diferir do comparecimento efetivo no dia da eleição.
* No dia da eleição, o comparecimento físico efetivo é influenciado por barreiras de transporte, condições climáticas, obrigações de trabalho e desengajamento político.
* Se eleitores com menor escolaridade ou residentes em periferias se abstiverem em taxa $5$ pontos percentuais superior à de eleitores de maior renda, o resultado apurado pelo TSE será diferente da intenção declarada dias antes, **sem que tenha havido qualquer erro de apuração nas urnas eletrônicas**.

---

## Decomposição Algorítmica do Total Survey Error

O módulo `src/analytics/hypothesis_tests.py` implementa a função `decompose_total_survey_error`, que operacionaliza a comparação descritiva do Erro Quadrático Médio ($MSE$) com base em Groves et al. (2004):

$$MSE = \frac{1}{K}\sum_i(\hat p_{v,i}-P_{\text{TSE}})^2$$

Onde:
1. **Viés Médio ($\text{Bias}$):** Diferença entre a média das estimativas de véspera dos institutos e a apuração da urna:
   $$\text{Bias} = \frac{1}{K} \sum_{i=1}^{K} \hat{p}_{v,i} - P_{\text{TSE}}$$
2. **Variância Amostral Teórica ($\text{Var}_{\text{Teórica}}$):** Variância puramente estocástica esperada pelo tamanho das amostras e pelo $deff$:
   $$\text{Var}_{\text{Teórica}} = \frac{1}{K} \sum_{i=1}^{K} \left( deff \times \frac{P_{\text{TSE}}(100 - P_{\text{TSE}})}{n_i} \right)$$
3. **Variância Empírica Observada ($\text{Var}_{\text{Empírica}}$):** Dispersão real observada entre os institutos de véspera:
   $$\text{Var}_{\text{Empírica}} = \frac{1}{K - 1} \sum_{i=1}^{K} \left( \hat{p}_{v,i} - \bar{p}_{\text{véspera}} \right)^2$$
4. **Excesso de Dispersão Não-Amostral ($\text{Var}_{\text{Não-Amostral}}$):**

   ```math
   \text{Var}_{\text{Não-Amostral}} = \max\left(0{,}0; \; \text{Var}_{\text{Empírica}} - \text{Var}_{\text{Teórica}}\right)
   ```
5. **Variância Atribuível a Movimentação Tardia (Late Swing):**
   Contrastando a série de pesquisas de véspera (datas de fim de campo nos três dias anteriores ou no próprio dia da eleição) com os levantamentos de pré-véspera ($T-7$ a $T-3$ ou rodada imediatamente anterior expandida até $14$ dias):
   $$\text{Var}_{\text{Late Swing}} = (\bar{p}_{\text{véspera}} - \bar{p}_{\text{pré-véspera}})^2$$
   *Nota Metodológica:* O sistema aplica busca dinâmica em dois estágios: janela padrão de até $7$ dias antes da véspera e, caso não haja levantamentos no período (cenário atípico de espaçamento amostral), expande dinamicamente para até $14$ dias para capturar a rodada anterior. Se mesmo com $14$ dias não houver dados, o indicador é reportado como **`N/D`** (Não Disponível), evitando atribuir espuriamente valor zero a uma ausência amostral.
6. **Variância Estrutural Residual:**
   $$\text{Var}_{\text{Estrutural}} = \text{Var}_{\text{Não-Amostral}}$$
   A diferença entre janelas é apresentada separadamente, em pontos percentuais. Ela também pode refletir mudanças nos institutos e cenários observados.

Esses indicadores são descritivos: a diferença entre médias pode refletir também mudanças na composição dos institutos. O cálculo não isola causalmente amostragem, voto útil, abstenção ou método; o termo de movimento tardio não é uma parcela adicional independente do MSE.

---

## Formulação dos testes de hipótese

O Ato 5 reúne testes sobre resíduos e cobertura e, quando os dados permitem, análise de
efeitos de instituto e modalidade. Cada teste tem hipótese própria; nenhum é um teste de
fraude. A interpretação também depende de possíveis correlações entre pesquisas.

### 1. Teste t de uma amostra sobre os resíduos
Testa se a média dos resíduos das pesquisas de véspera difere estatisticamente de zero:
$$\mu_{\text{resíduo}} = \mathbb{E}[\hat{p}_{v,i} - P_{\text{TSE}}] = 0$$
* **Estatística:** $t = \frac{\bar{d} - 0}{s_d / \sqrt{K}}$
* **Decisão:** Se $p\text{-valor} \ge 0{,}05$, **não se rejeita $H_0$**. Isso não comprova média zero nem descarta viés.

### 2. Teste de Postos Sinalizados de Wilcoxon
Alternativa não paramétrica ao teste $t$, com hipóteses próprias sobre as diferenças:
* **Hipótese:** Mediana dos resíduos $= 0$.
* **Decisão:** Se $p\text{-valor} \ge 0{,}05$, não se rejeita a hipótese nula; isso não demonstra simetria nem ausência de viés.

### 3. Teste Binomial Exato de Cobertura Nominal
Avalia se a taxa empírica de cobertura dos intervalos de 95% ajustados com $deff$ diverge da probabilidade teórica de 95%:
* **Hipótese:** $H_0: \theta = 0{,}95$ vs $H_1: \theta < 0{,}95$ (unilateral à esquerda via `scipy.stats.binomtest`).
* **Decisão:** Avalia se os intervalos de confiança dos institutos foram devidamente calibrados ou se sofreram subcobertura estatística.

### 4. Análise de Variância (ANOVA) para House Effects
Testa se os desvios observados concentram-se em institutos específicos ou em metodologias particulares (presencial vs telefônica):
* **Fórmula:** $\text{Resíduo} \sim \text{C(instituto)} + \text{C(metodologia)}$
* **Decisão:** Um resultado não significativo não demonstra ausência de efeito ou intenção; o modelo depende da quantidade e estrutura das observações.

---

## Síntese e limites de interpretação

Os indicadores ajudam a descrever resíduos, dispersão e cobertura sob hipóteses explícitas.
Eles não medem separadamente todas as fontes de erro, nem estabelecem se houve fraude ou
qual fenômeno causou uma divergência. A qualidade das conclusões depende da quantidade de
pesquisas, de sua comparabilidade e das informações disponíveis sobre cada levantamento.
