# Corpus experimental v1.0 — congelamento operacional

400 itens; composição congelada antes de executar as heurísticas: 157 POSCOMP, 43 ENADE, 100 Gemini e 100 Claude. As 200 linhas institucionais preservam todos os campos da versão institucional v1.0. As seis substituições finais foram fornecidas pelo usuário com identificação de origem; nenhuma questão foi produzida ou reescrita pelo ChatGPT. Outros 394 itens preservam enunciados, alternativas e gabaritos originais. A ordem das alternativas foi preservada.

Geração inicial em 27/11/2026, uma interação por sistema, prompt v1.0. Gemini: Auto (modelo subjacente não identificado); Claude: Sonnet 5.5 (rótulo informado pelo usuário). As substituições envolveram interações adicionais, inclusive um envio equivocado de prompts ao Gemini relatado pelo usuário; não há logs completos nem confirmação independente das versões usadas nas substituições. Os campos de data e versão do CSV referem-se à geração inicial. O registro de substituições e os JSON finais preservam os itens recebidos.

Validação: IDs únicos, cinco alternativas distintas não vazias, letras de gabarito válidas, cotas temáticas iguais proporcionalmente, ausência de conjuntos de alternativas exatamente duplicados após normalização. Não foi feita revisão humana independente de todos os itens artificiais. Revisão técnica pontual das seis substituições, com ressalva para GEMINI_080 (convergência de caminhos não decorre apenas da simetria da métrica XOR); manter na análise principal e excluir em análise de sensibilidade. A ressalva institucional sobre gabaritos sem rótulo definitivo permanece; usar também o subconjunto de 166 explicitamente definitivos. Não aprofundamos a similaridade semântica por decisão do pesquisador. Não executar ajustes de pesos no corpus de teste.

SHA-256 do CSV: `b3859e72f7b060ca531a45a2dbdc95160f28e2b908bbefe260bf952479489fc9`

Nenhuma acurácia foi calculada nesta etapa. Antes de publicar textos institucionais integralmente, verificar as permissões de redistribuição. O congelamento é operacional, não certificação de correção de todos os gabaritos.
