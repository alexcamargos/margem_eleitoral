"""Modal interativo de consulta metodológica e documentação técnica da aplicação.

Exibe um diálogo modal com duas abas temáticas:
1. Resumo Estratégico e Metodologia: voltado a tomadores de decisão e usuários não-técnicos;
2. Resumo Estatístico e Matemático: voltado a estatísticos, cientistas de dados e analistas eleitorais.
"""

import streamlit as st


def render_documentation_content() -> None:
    """Renderiza o conteúdo estruturado em duas abas do guia metodológico e estatístico.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    tabs = st.tabs(
        [
            "Visão Estratégica e Decisões de Projeto (Não-Técnico)",
            "Metodologia Estatística e Matemática (Avançado)",
        ]
    )

    with tabs[0]:
        st.markdown(
            r"""
            ### Propósito e missão do projeto
            O Margem Eleitoral reúne pesquisas e resultados para acompanhar tendências e comparar
            estimativas com a apuração. Diferenças entre pesquisa e urna não identificam suas causas
            nem comprovam ou descartam fraude. Pesquisa é uma estimativa do período de campo;
            opiniões podem mudar antes da eleição.

            ### Quais pesquisas entram?
            Os filtros de ano, cargo, turno e local definem a base disponível. O agregador usa as
            pesquisas elegíveis na campanha. O confronto de véspera seleciona aquelas com fim de
            campo entre três dias antes e o próprio dia da eleição, inclusive. O filtro usa datas,
            não uma contagem exata de 72 horas, e pode incluir várias pesquisas do mesmo instituto.

            ### Votos válidos
            Para comparar com a apuração em votos válidos, a conversão normaliza os candidatos
            informados após excluir brancos, nulos e indecisos. Se A tem 40%, B 35% e os demais
            candidatos informados 5%, A passa a 50% (40 ÷ 80 × 100). A distribuição proporcional
            da parcela excluída é uma hipótese; candidatos ausentes podem distorcer o resultado.

            ### Como navegar pela aplicação
            O guia **Como funcionam as pesquisas?** na barra lateral apresenta a amostragem e um
            simulador. As seis abas da eleição mostram:

            1. **Agregador dinâmico:** trajetória ponderada, pesquisas e faixas de incerteza.
            2. **Rejeição:** taxas declaradas e teto teórico de 100% menos rejeição, que pode mudar.
            3. **Forest plot e véspera:** intervalos de confiança e cobertura do resultado oficial.
            4. **Desempenho e auditoria:** erro ponderado, métricas e comparação com simulações.
            5. **Veredito científico:** testes e decomposição descritiva sujeitos às suas hipóteses.
            6. **Modelo preditivo e previsão:** cenários simulados, backtest e sensibilidade.

            ### Limites de interpretação
            A faixa do acaso é uma referência calculada sob um modelo simplificado, não identifica
            a causa de um desvio. Cobertura, não resposta e mudanças de opinião podem influenciar
            a comparação. O backtest seleciona pesquisas pela data de fim de campo, sem verificar
            a data de divulgação. A tabela de sensibilidade usa um feed ou valores fixos de
            contingência e não necessariamente recalcula variantes para a disputa selecionada.
            """
        )

    with tabs[1]:
        st.markdown(
            """
            ### Fundamentação Estatística e Modelagem Matemática

            Esta aba apresenta o memorial formal dos algoritmos, equações e testes de hipótese implementados
            no motor analítico (`src/analytics/` e `src/transformations/`).

            ---

            ### 1. Conversão Canônica para Votos Válidos
            A conversão remove a massa de não-válidos e normaliza os candidatos informados.
            Após a normalização, o resultado equivale a $100p_i/\\sum_j p_j$:
            """
        )
        st.latex(
            r"\hat{p}_{v,i} = \frac{\hat{p}_i}{1 - \frac{\hat{p}_{\text{branco\_nulo}} + \hat{p}_{\text{indeciso}}}{100}}"
        )
        st.markdown(
            """
            Para evitar anomalias decorrentes de arredondamentos divulgados pelos institutos, aplica-se a
            normalização sobre os candidatos informados; o arredondamento individual pode deixar a soma ligeiramente diferente de 100%:
            """
        )
        st.latex(
            r"\hat{p}_{v,i}^{\text{norm}} = 100 \times \frac{\hat{p}_{v,i}}{\sum_{j=1}^{C} \hat{p}_{v,j}}"
        )

        st.markdown(
            r"""
            ---

            ### 2. Efeito de Delineamento (deff de Kish, 1965)
            O cálculo usa um efeito de delineamento assumido para ajustar a variância amostral teórica.
            As funções usam 1,3 por padrão; a simulação da auditoria usa 1,35:
            """
        )
        st.latex(
            r"\text{Var}(\hat{p}) = deff \times \frac{\hat{p}(1 - \hat{p})}{n}, \quad deff \ge 1"
        )
        st.latex(r"SE(\hat{p}) = \sqrt{\text{Var}(\hat{p})}")
        st.markdown(
            """
            O intervalo de confiança bilateral de 95% adotado no Forest Plot e nos testes de cobertura é:
            """
        )
        st.latex(
            r"IC_{95\%} = \left[ \hat{p} - 1{,}96 \times SE(\hat{p}), \quad \hat{p} + 1{,}96 \times SE(\hat{p}) \right]"
        )

        st.markdown(
            r"""
            ---

            ### 3. Métricas de acurácia e viés
            As orientações da [WAPOR](https://wapor.org/) e da [AAPOR](https://aapor.org/)
            são referências para boas práticas e transparência. As métricas abaixo são
            atribuídas às obras de Mosteller e de Martin, Traugott e Mockabee.
            * **Mosteller 3 ($M_3$):** Erro absoluto pontual do candidato líder:
            """
        )
        st.latex(r"M_3 = |\hat{p}_{\text{líder}} - P_{\text{líder}}|")
        st.markdown(
            r"""
            * **Mosteller 5 ($M_5$):** Erro absoluto na margem de vitória ($1º \times 2º$ colocado):
            """
        )
        st.latex(r"M_5 = |(\hat{p}_1 - \hat{p}_2) - (P_1 - P_2)|")
        st.markdown(
            r"""
            * **Log-Odds Ratio de Viés (Métrica A de Martin, Traugott & Mockabee, 2005):**
              Métrica simétrica que mede a diferença direcional na razão de chances:
            """
        )
        st.latex(r"A = \ln \left( \frac{\hat{p}_1 / \hat{p}_2}{P_1 / P_2} \right)")

        st.markdown(
            r"""
            ---

            ### 4. Formulação Estrutural do Erro Ponderado (EP)
            Métrica multivariada e politicamente sensível que avalia a eleição como um todo:
            """
        )
        st.latex(r"EP = (1 - a) \times D + a \times F + 0{,}5 \times X")
        st.markdown(
            r"""
            Onde:
            * **$D$ (Disputa Decisiva):** Desvio nas margens críticas ($1º \times 2º$ e $2º \times 3º$) com pesos que decaem exponencialmente pela competitividade real:
              $$w_{1\to 2} = \exp\left(-\frac{\max(0, P_1 - P_2)}{15}\right)$$
            * **$F$ (Eleitorado Fora do Lugar):** Distância de Variação Total ($L_1$) / Índice de Dissimilaridade de Duncan, com peso adaptativo $a = 0{,}50 + 0{,}25 \exp(-|P_1 - 50|/5)$:
              $$F = \frac{1}{2} \left[ \sum_{c} |\hat{p}_c - P_c| + \left| (100 - \sum \hat{p}_c) - (100 - \sum P_c) \right| \right]$$
            * **$X$ (Lado Errado):** Penalização suave atenuada por saturação assintótica para inversão de liderança, inversão da vaga no 2º turno ou inversão da maioria de 50%.

            ---

            ### 5. Distribuição Nula sob H0 e Faixa do Acaso (Monte Carlo)
            Simulação de 10.000 amostras multinomiais $\mathbf{K} \sim \text{Multinomial}(n_{\text{eff}}, \mathbf{P}_{\text{oficial}})$
            com tamanho efetivo $n_{\text{eff}} = \max(100, \operatorname{round}(n/deff))$.
            Na auditoria, $n$ é a mediana das amostras de véspera e $deff=1{,}35$.
            Da distribuição empírica nula de $EP$ são extraídos:
            * **$P_{25}$:** Limiar da faixa *Abaixo do Típico*;
            * **Mediana $A_{50}$:** Erro típico sob puro sorteio estocástico;
            * **$P_{75}$:** Limiar superior da faixa *Erro Típico*;
            * **$P_{90}$:** **Faixa do Acaso**. Limite superior dentro do qual 9 em cada 10 amostras puramente aleatórias se situam.

            ---

            ### 6. Agregador Temporal Contínuo e Incerteza Composta
            Ponderação dinâmica diária com decaimento exponencial de meia-vida de 14 dias:
            """
        )
        st.latex(
            r"W_i(t) = \exp\left(-\frac{\ln 2}{14}(t - t_{\text{fim\_campo}})\right) \times w_{\text{qualidade}}(i) \times \sqrt{n_i}"
        )
        st.markdown(
            """
            A incerteza composta integra a variância empírica entre os institutos e a variância amostral efetiva acumulada:
            """
        )
        st.latex(
            r"SE_{\text{total}}(t) = \sqrt{\max\left(0{,}25; \; \text{Var}_{\text{between}}(t) + \text{Var}_{\text{sampling}}(t)\right)}"
        )

        st.markdown(
            r"""
            ---

            ### 7. Decomposição do Total Survey Error (Groves et al., 2004)
            """
        )
        st.latex(
            r"MSE = \text{Bias}^2 + \text{Var}_{\text{Empírica}}"
        )
        st.markdown(
            r"""
            O movimento entre médias de pré-véspera e véspera é informado separadamente;
            o resíduo estrutural é o excesso de dispersão e não identifica uma causa.

            * **Teste t de uma amostra e Teste de Wilcoxon:** Verificam se a média e a mediana dos resíduos $(\hat{p}_{v,i} - P_{\text{TSE}})$ diferem de zero ($H_0: \mu = 0$).
            * **ANOVA de Efeitos Fixos (Tipo II):** Avalia se o resíduo concentra significância estatística em institutos específicos ou no vetor metodológico (Presencial vs. CATI).

            ---

            ### 8. Modelo Preditivo Estado-Espaço Hierárquico Calibrado (Ato 6)
            Combina pesquisas **Nacionais**, **Estaduais** e **Regionais** com pesos geográficos configurados ($\omega_{\text{SE}}=0{,}426, \omega_{\text{NE}}=0{,}271, \omega_{\text{S}}=0{,}147, \omega_{\text{N}}=0{,}086, \omega_{\text{CO}}=0{,}070$), correção de House Effects e calibração pós-1º Turno:
            """
        )
        st.latex(
            r"w_{\text{audit}, i} = \exp\left(-\lambda \cdot \text{EP}_{\text{T1}, i}\right), \quad \tilde{y}_{k, c} = y_{k, c}^{(\text{nac})} - \alpha_{\text{shrink}} \cdot \hat{\delta}_{i(k), c}"
        )
        st.latex(
            r"P(\text{Vitória}_A) = \frac{1}{N_{\text{sim}}} \sum_{s=1}^{N_{\text{sim}}} \mathbb{I}\left(\tilde{P}_A^{(s)} > \max_{B \neq A} \tilde{P}_B^{(s)}\right)"
        )
        st.markdown(
            r"""
            ---

            ### 9. Termômetro da Rejeição e Teto Eleitoral Teórico (Ato 2)
            O teto eleitoral teórico de cada concorrente no 2º Turno é formulado por:
            """
        )
        st.latex(r"\text{Teto}_i = 100\% - \text{Rejeição}_i")
        st.markdown(
            r"""
            Diferenças de até 1,0 p.p. são classificadas como empate pelo limiar operacional, sem teste inferencial específico.

            ---

            ### 10. Análise de sensibilidade metodológica
            O painel apresenta P e as variantes S0 a S11 a partir de um feed específico ou de
            valores fixos de contingência. Esses valores não são necessariamente recalculados
            para a eleição selecionada; a tabela e as regras estão descritas na documentação
            `docs/03_metodologia_e_formulacoes_estatisticas.md`.
            """
        )


if hasattr(st, "dialog"):

    @st.dialog("Documentação e Metodologia do Projeto", width="large")
    def render_documentation_modal() -> None:
        """Renderiza a janela modal interativa de consulta metodológica e estatística.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        render_documentation_content()

else:

    def render_documentation_modal() -> None:
        """Renderiza a janela modal interativa de consulta metodológica e estatística.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        render_documentation_content()
