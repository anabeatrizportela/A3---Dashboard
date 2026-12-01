# A3 — Dashboard de Criminalidade no Estado do Rio de Janeiro (2025)

Relatório Power BI sobre as ocorrências registradas pelas 137 delegacias do Rio de Janeiro em 2025, a partir da base pública do ISP-RJ.

## Por onde começar

| Quero… | Vá para |
| --- | --- |
| **Rodar o projeto do zero no meu computador** | **[COMO_RODAR.md](COMO_RODAR.md)** |
| Entender o que a dashboard vai ser | [docs/PLANO_DASHBOARD.md](docs/PLANO_DASHBOARD.md) |
| Ver a ordem dos scripts SQL e o que cada teste confere | [sql/RUNBOOK.md](sql/RUNBOOK.md) |
| Entender o modelo e as correções | [docs/MODELO_DE_DADOS.md](docs/MODELO_DE_DADOS.md) |
| Montar o relatório no Power BI | [powerbi/README.md](powerbi/README.md) |
| Ver o significado de cada coluna | `dados/PLANILHA EXPLICADA.xlsx` |

## Estrutura

```
.
├── COMO_RODAR.md passo a passo para rodar o projeto do zero
├── dados/        planilha explicada (uma aba por tabela)
├── docs/         plano da dashboard, modelo de dados, pré-projeto, guia de instalação em PDF
├── ferramentas/  registro do script usado uma vez para gerar o .pbip (fora do uso normal)
├── powerbi/      dashboard (.pbip), medidas DAX (por camada) e tema visual JSON
├── scripts/      geração do seed de população a partir da API do IBGE
└── sql/
    ├── 01_TABELAS.sql       schema
    ├── 02_CARGA.sql         85.986 linhas de 2025
    ├── migrations/          correções do modelo, forward-only
    ├── qa/                  conferência dos totais e das invariantes
    └── RUNBOOK.md           ordem de execução
```

Cada camada depende só da anterior: `sql/` não sabe nada do Power BI, `powerbi/dax/` não escreve SQL, e as medidas de cada arquivo DAX só usam medidas dos arquivos de número menor.

O arquivo `.pbix` **não** é versionado: é binário, não dá diff e dois integrantes editando o mesmo arquivo geram conflito que o git não resolve. O que o repositório versiona é o que gera o `.pbix` — o modelo, as medidas e o tema.

## Caminho rápido

Para quem já tem XAMPP, Python, o Connector/NET 8.0.28 e o Power BI instalados. Se não tem, siga o [COMO_RODAR.md](COMO_RODAR.md).

No PowerShell (terminal do VS Code), dentro da pasta do projeto e com o MySQL ligado no XAMPP:

```powershell
$mysql = "C:\xampp\mysql\bin\mysql.exe"

# 1. banco
& $mysql -u root --default-character-set=utf8mb4 -e "source sql/01_TABELAS.sql"
& $mysql -u root --default-character-set=utf8mb4 -e "source sql/02_CARGA.sql"
Get-ChildItem sql/migrations/03_*.sql | Sort-Object Name | ForEach-Object { & $mysql -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/migrations/$($_.Name)" }

# 2. população (o arquivo não fica no repositório, é gerado pela API do IBGE)
python -I scripts/gerar_populacao_ibge.py
& $mysql -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/seed/04_POPULACAO_IBGE.sql"

# 3. conferência
& $mysql -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_01_totais_2025.sql"
& $mysql -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_02_integridade_modelo.sql"
```

Todo teste do passo 3 tem de devolver `OK`. Depois disso, abrir `powerbi/relatorio/A3-Dashboard.pbip` e clicar em **Atualizar** (detalhes em [COMO_RODAR.md](COMO_RODAR.md#13-abrir-a-dashboard)).

## Os números de referência de 2025

Se a dashboard mostrar outro valor para qualquer um destes com nenhum filtro ativo, há erro de medida:

| Indicador | 2025 |
| --- | --- |
| Boletins de ocorrência | 965.208 |
| Letalidade violenta | 3.892 |
| Mortes por intervenção do Estado | 800 |
| Roubos | 98.459 |
| Furtos | 187.984 |
| Estelionato | 146.981 |

As três armadilhas que produzem número errado — tipos que são totais de outros tipos, CVLI sem feminicídio e delegacia que atende mais de um município — estão explicadas e corrigidas em [docs/MODELO_DE_DADOS.md](docs/MODELO_DE_DADOS.md).

## Fonte

Instituto de Segurança Pública do Rio de Janeiro (ISP-RJ), base de evolução mensal por CISP, jan–dez de 2025 — <https://www.ispdados.rj.gov.br>. População dos municípios: IBGE, API de agregados.
