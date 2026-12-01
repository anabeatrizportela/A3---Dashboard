# Geração inicial do relatório Power BI (.pbip)

> **Pasta de registro histórico.** Nada aqui é necessário para abrir, atualizar ou editar a dashboard.
> A versão oficial do relatório é `powerbi/relatorio/A3-Dashboard.pbip`, e toda alteração deve ser feita
> nela, pelo Power BI Desktop.

Esta pasta guarda as ferramentas usadas **uma única vez**, em 24/11/2026, para criar os arquivos do
projeto `powerbi/relatorio/` (commit `bc4fe3f`). Ela fica separada de `scripts/` de propósito: os scripts
de lá fazem parte do fluxo normal do banco, estes não.

## Como o relatório foi gerado

1. **Modelo no Power BI Desktop.** O banco `seg_dashboard` foi conectado ao Power BI Desktop, as 11 tabelas
   foram importadas e as medidas de `powerbi/dax/` foram criadas no modelo.
2. **Exportação do modelo.** O modelo aberto no Desktop foi exportado em formato TMDL para a pasta `tmdl/`.
3. **Geração do projeto.** `gerar_pbip.py` leu `tmdl/`, limpou o modelo (removeu as tabelas de data
   automáticas, encurtou os nomes `seg_dashboard seg_x` para `seg_x` e marcou chaves e códigos para não
   serem somados) e escreveu as 4 páginas com seus visuais (`page.json` / `visual.json`), conforme
   `docs/PLANO_DASHBOARD.md`, aplicando o tema de `powerbi/tema/`.
4. **Validação.** `validar.py` conferiu cada `.json` gerado contra o schema oficial da Microsoft que o
   próprio arquivo declara (`$schema`).
5. **Conferência dos números.** `atualizar.ps1` conectou no Power BI Desktop aberto, atualizou os dados
   e comparou os KPIs com os valores de referência de 2025 (BOs 965.208, letalidade 3.892 etc.).
6. **Abertura e salvamento.** O `.pbip` foi aberto no Power BI Desktop, atualizado e salvo. Daí em
   diante ele passou a ser a fonte oficial.

## Arquivos

| Arquivo | Para que serviu |
| --- | --- |
| `gerar_pbip.py` | Cria o projeto `.pbip` (modelo + 4 páginas + tema) a partir de `tmdl/` |
| `tmdl/` | Modelo exportado do Power BI Desktop, entrada do `gerar_pbip.py` (nomes originais, antes da limpeza) |
| `validar.py` | Valida os `.json` do projeto contra os schemas da Microsoft |
| `atualizar.ps1` | Atualiza e consulta os KPIs no Power BI Desktop aberto, para conferir os totais |

## Diferenças em relação à execução original

- **Destino:** originalmente, `gerar_pbip.py` **apagava e recriava** `powerbi/relatorio/`. Nesta cópia ele
  grava em `ferramentas/geracao-pbip/saida/` e não toca na versão oficial. Rodar o script não desfaz
  edições feitas no Power BI.
- **Caminho do repositório:** era fixo para uma máquina; agora é calculado a partir da pasta do script.

## Se alguém quiser rodar de novo

Não é necessário. Se for, por estudo ou para comparar:

```powershell
python ferramentas/geracao-pbip/gerar_pbip.py
```

- Requer Python 3 e o Power BI Desktop instalado em `C:\Program Files\Microsoft Power BI Desktop`, de onde
  o script copia o tema base `Fluent2-CY26SU10`.
- O resultado sai em `saida/`. Essa pasta é descartável e não deve ir para o Git.
- `validar.py` precisa de `pip install jsonschema referencing` e acesso à internet para baixar os schemas:
  `python ferramentas/geracao-pbip/validar.py ferramentas/geracao-pbip/saida`
- `atualizar.ps1` tem fixado o identificador da sessão do Power BI Desktop usada na época
  (`AnalysisServicesWorkspace_...`). Para usar de novo, troque pelo da sessão aberta no momento.

## Cuidado

Copiar o conteúdo de `saida/` por cima de `powerbi/relatorio/` **apaga** todas as alterações feitas no
Power BI depois de 24/11/2026. Nunca faça isso sem conferir antes o que mudou.
