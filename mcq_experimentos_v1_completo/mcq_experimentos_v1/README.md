# Análise comparativa de heurísticas de resolução de questões objetivas

Projeto de Análise e Projeto de Algoritmos — CESUPA. José Valdez, Jorge Lobato e Lucas Mesquita.

O estudo avalia seis heurísticas (H0–H5) que recebem apenas as alternativas de questões de múltipla escolha, sem acesso ao enunciado ou ao gabarito. O corpus congelado tem 400 itens: 157 POSCOMP, 43 ENADE, 100 Gemini Auto e 100 Claude Sonnet 5.5 (rótulo informado na geração).

## Execução

```bash
cd mcq_experimentos_v1_completo/mcq_experimentos_v1
python -m venv .venv
```

Ative o ambiente virtual (`.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux/macOS) e execute:

```bash
python -m pip install -r requirements.txt
python executar.py
```

A execução roda os testes, a avaliação de acurácia, o benchmark e a geração de gráficos. O executor revisado grava em `execucoes/<timestamp UTC>/` por padrão, sem sobrescrever `resultados/`. Para indicar um destino, use `python executar.py --saida execucoes/minha_execucao`.

- [Documentação detalhada](mcq_experimentos_v1_completo/mcq_experimentos_v1/README.md)
- [Metadados do corpus](mcq_experimentos_v1_completo/mcq_experimentos_v1/dados/LEIA_ME_experimental_v1.0.md)
- [Resultados de acurácia](mcq_experimentos_v1_completo/mcq_experimentos_v1/resultados/acuracia_resumo.csv)
- [Medições de desempenho](mcq_experimentos_v1_completo/mcq_experimentos_v1/resultados/desempenho_bruto.csv)
- [Ajustes de curvas](mcq_experimentos_v1_completo/mcq_experimentos_v1/resultados/ajustes_curvas.csv)
- [Ambiente da execução](mcq_experimentos_v1_completo/mcq_experimentos_v1/resultados/ambiente.json)

## Resultados e limites

A acurácia esperada de H1 (maior comprimento) foi 24,79% no corpus institucional e 77,625% no corpus artificial. H4 e H5 têm a mesma distribuição de vencedores quando os escores são fixos; H5 ingênua tem custo quadrático em k para textos de tamanho fixo. As conclusões se restringem ao corpus estudado e aos gabaritos registrados. Não houve validação humana independente de todos os itens de IA. Gemini Auto não identifica o modelo subjacente.

A execução registrada no GitHub usa Windows 11 e Python 3.12.5; o arquivo `ambiente.json` é a fonte de verdade para os tempos publicados. Uma execução inicial em Linux utilizou Python 3.13.5. Não misture resultados temporais de ambientes distintos.

Os textos institucionais pertencem às respectivas fontes; acesso público às provas não implica autorização para redistribuir seus textos integralmente. Os autores devem verificar as permissões antes de manter o corpus em repositório público. Caso necessário, distribuir apenas identificadores e gabaritos, código e resultados, com procedimento de obtenção autorizada.
