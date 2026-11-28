# Heurísticas linguísticas para questões objetivas — experimento v1.0

Projeto experimental choices-only: 400 questões em português, 200 institucionais (157 POSCOMP, 43 ENADE) e 200 geradas (100 Gemini Auto, 100 Claude Sonnet 5.5, rótulos informados pelo pesquisador). O CSV congelado é verificado por SHA-256 e por cotas. A composição não é alterada por este código. Leia `dados/LEIA_ME_experimental_v1.0.md` para procedência, substituições e limitações. Os gabaritos artificiais não foram validados de forma independente por humanos; os institucionais têm diferentes níveis de documentação. Os resultados são condicionados a esses gabaritos.

## Como executar

A execução publicada no GitHub registra Windows 11, Python 3.12.5, NumPy 2.3.5 e Matplotlib 3.10.8. Uma execução anterior utilizou Linux e Python 3.13.5. Consulte o ambiente.json da execução correspondente. Na pasta do projeto, no terminal:

```sh
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python executar.py
```

`executar.py` executa testes, acurácia, benchmark e gráficos **sequencialmente**. Evite outras cargas durante o benchmark. O executor revisado grava por padrão em `execucoes/<timestamp UTC>/`, preservando `resultados/`. Também aceita `--saida caminho/novo` e recusa destinos não vazios. Os scripts individuais ainda usam `resultados/` por padrão; informe `--saida` para preservar resultados. Para executar separadamente: `python acuracia.py`, `python desempenho.py`, `python analisar.py`. Todos aceitam `--help`; acurácia e desempenho aceitam `--saida` e `--repeticoes`; acurácia também aceita `--bootstrap` e `--dataset` (o hash da versão congelada precisa coincidir). Se usar apenas o pacote público de código, obtenha o CSV autorizado separadamente e coloque-o em `dados/corpus_experimental_v1.0.csv`.

## Algoritmos

`heuristicas.py`: recebe somente sequência de textos de alternativas e RNG explícito. Tokenização Unicode, NFC + casefold, sequência alfanumérica, sem remoção de negação, sem stemming. Vocabulário exato: sempre, nunca, todos, nenhum. H0 sorteia; H1 maximiza tokens; H2 escolhe uniformemente opções sem absolutos (fallback todas); H3 maximiza comprimento entre opções sem absolutos (fallback todas); H4 maximiza `t_i/max(1,t_max) - 0.5*b_i`, com `b_i` indicador de termo absoluto. H5 elimina iterativamente o mínimo de H4, recalculando estatísticas com normalizador original fixo, até restar uma. Todos os empates são uniformes. O peso 0,5 foi definido antes da avaliação, sem treinamento.

H4 e H5 têm exatamente o mesmo conjunto de vencedores possíveis; eliminar uniformemente os empatados no mínimo até restar um torna o vencedor uniforme entre os máximos. A implementação de H5 é propositalmente ingênua: em k alternativas visita k + (2+3+...+k) alternativas para estatísticas, ou (k²+3k−2)/2; H1–H4 visitam k. H0 não tokeniza. H5 tem limite superior O(k(L+k)), quadrático em k com textos de comprimento fixo e linear em L com k fixo. H1–H4 O(L+k) sob custo usual de tokenização/hashing; H0 O(1) esperado no modelo usual de índices de tamanho de máquina (o sorteio usa rejeição). L é número de caracteres, k número de alternativas; para os experimentos de lote n é número de questões. As implementações criam strings normalizadas e objetos temporários de tokenização, logo o pico auxiliar não é necessariamente só O(k): há também memória temporária proporcional ao maior texto processado. As medições de memória são de alocações Python, não RSS.

## Protocolo

- Acurácia principal: para cada questão, p=1/r se a resposta indicada estiver entre r candidatos empatados; senão p=0. H0=20% exatamente. Média dessas probabilidades, sem simulação desnecessária. IC percentil por bootstrap de itens (5000 reamostragens); contrastes IA menos institucional estratificados por disciplina. Intervalos descrevem a incerteza sob reamostragem do corpus, não corrigem viés de seleção nem dependência de itens gerados em uma única interação.
- 30 repetições com escolha efetiva de cada heurística em ordem original e em ordem embaralhada (gabarito remapeado), com sementes registradas. Confirma invariância das probabilidades exatas para todas as permutações testadas. As realizações aleatórias podem diferir.
- Sensibilidade: 166 institucionais com gabarito explicitamente definitivo; IA sem GEMINI_080; Gemini sem GEMINI_080. Os grupos pequenos por disciplina são descritivos.
- Desempenho: 3 eixos, 6 tamanhos/eixo, 6 métodos e 12 repetições/configuração/método = 1296 registros. k=4,8,16,32,64,128 com 16 tokens/alternativa, uma questão; L cresce com 8,16,32,64,128,256 tokens/alternativa, 5 alternativas, uma questão; lote=1,2,4,8,16,32 questões, 5 alternativas e 16 tokens/alternativa. As alternativas são cargas sintéticas (palavras de vocabulário fixo), não novas questões experimentais. L efetivo em caracteres registrado em cada repetição. Mesmas entradas por configuração e repetição para todos os métodos. Ordem dos testes aleatorizada, aquecimento, bloco adaptativo (~2 ms), perf_counter_ns, mediana e IQR. Geração, I/O, criação RNG e instrumentação fora da cronometragem; GC desabilitado apenas durante a medição de tempo. Pico tracemalloc e contagem de varreduras/caracteres/tokens em execuções separadas. A contagem é uma métrica de operações observáveis, não contagem completa de instruções.
- Ajustes de curvas às medianas em ns: constante, a+bn, a+b n log2(n), a+b n², coeficientes não negativos, RMSE e R², inclinação log-log e razões entre tempos sucessivos. Para eixo L, x = média real de caracteres. Ajustes descritivos em seis pontos, não prova de complexidade; o ambiente virtualizado e o interpretador afetam tempos. A constante H0 tem R²=0 por construção frente à variabilidade, não significa crescimento com n.

## Arquivos

- `dados.py`, `heuristicas.py`, `acuracia.py`, `gerar_instancias.py`, `desempenho.py`, `analisar.py`, `comum.py`, `executar.py`: pipeline.
- `tests/`: 12 testes unitários e de integração (incluindo o teste do executor revisado).
- `resultados/acuracia_itens.csv`: 2400 pares questão/método e candidatos, sem textos.
- `resultados/acuracia_resumo.csv`: geral, origem, fonte, disciplina, origem×disciplina e sensibilidade; acurácias e IC em fração [0,1], ganho em pontos percentuais.
- `resultados/contrastes_origem.csv`: diferença IA menos institucional em pontos percentuais, IC 95% estratificado.
- `resultados/acuracia_repeticoes.csv`: escolhas efetivas agregadas por grupo, sementes e modo.
- `resultados/desempenho_bruto.csv`, `desempenho_resumo.csv`: medições e resumos, ns e bytes.
- `resultados/ajustes_curvas.csv`, `razoes_tempos.csv`: ajustes e razões; `ambiente.json`, `acuracia_config.json`: metadados.
- `resultados/figuras/`: PNG e SVG; acurácia com IC, tempo, ajustes, memória e operações.

## Publicação e limitações

O código está publicado no GitHub. Antes de publicar textos institucionais, verifique direitos de redistribuição. Uma versão separada apenas com código e resultados não contém os textos integrais das questões, mas exige acesso autorizado ao corpus para repetir acurácia. Não há validação humana independente de todos os itens artificiais, nem garantia de equivalência de dificuldade entre fontes. Gemini Auto não identifica a versão subjacente. Os itens não são amostra aleatória representativa de todo exame ou modelo; diferenças são do corpus estudado. Não altere as regras ou os pesos a partir destes resultados sem definir outro conjunto de teste.
