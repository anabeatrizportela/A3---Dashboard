# Como rodar o projeto?

Passo a passo para rodar a dashboard num computador que ainda não tem nada instalado. Siga na ordem.

## O que instalar

| Programa | Versão | Onde baixar |
| --- | --- | --- |
| Git | 2.56 ou mais recente | https://git-scm.com/download/win |
| VS Code | 1.148 ou mais recente | https://code.visualstudio.com/ |
| XAMPP | **8.2.12** | https://sourceforge.net/projects/xampp/files/XAMPP%20Windows/8.2.12/ |
| Python | 3.12 ou mais recente | https://www.python.org/downloads/windows/ |
| MySQL Connector/NET | **8.0.28 (exatamente esta)** | https://downloads.mysql.com/archives/c-net/ |
| Power BI Desktop | 2.159 ou mais recente | Microsoft Store |

Precisa de Windows 10 ou 11, 64 bits.

## Passo a passo

> **Atenção:** se estiver lendo o PDF, copie os comandos do arquivo `COMO_RODAR.md` no VS Code. No PDF alguns comandos aparecem quebrados em duas linhas e dão erro ao colar.

### 1. Instalar os programas

Instale na ordem da tabela, com as opções padrão. Só preste atenção nestes pontos:

- **XAMPP:** deixe a pasta de instalação como `C:\xampp`.
- **Python:** na primeira tela, marque **"Add python.exe to PATH"**.
- **Connector/NET:** em *Product Version* escolha **8.0.28** e baixe o **MSI Installer**. Outra versão não funciona com o Power BI.

### 2. Baixar o projeto

Abra o VS Code, abra o terminal (**Ctrl + '**) e rode um comando de cada vez:

```powershell
cd $HOME\Documents
```

```powershell
git clone https://github.com/anabeatrizportela/A3---Dashboard.git
```

```powershell
code A3---Dashboard
```

Vai abrir uma janela nova do VS Code. **Use o terminal dessa janela nova daqui em diante.**

### 3. Ligar o MySQL

Abra o **XAMPP Control Panel** e clique em **Start** na linha **MySQL**. Tem que ficar verde.

### 4. Apagar o banco antigo

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root -e "DROP DATABASE IF EXISTS seg_dashboard;"
```

Se for a primeira vez, não tem nada para apagar e o comando só passa. Se já existia um banco, ele é apagado para começar do zero.

### 5. Criar o banco

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 -e "source sql/01_TABELAS.sql"
```

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 -e "source sql/02_CARGA.sql"
```

> **Atenção:** se aparecer `Table 'seg_regiao' already exists` ou `Duplicate entry`, o banco já existia. Volte no passo 4, rode o `DROP DATABASE` e refaça este passo.

### 6. Aplicar as correções

```powershell
Get-ChildItem sql/migrations/03_*.sql | Sort-Object Name | ForEach-Object { & "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/migrations/$($_.Name)" }
```

Vai aparecer `ATOMICO - mantido como N`. É normal.

### 7. Carregar a população

Precisa de internet.

```powershell
python -I scripts/gerar_populacao_ibge.py
```

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/seed/04_POPULACAO_IBGE.sql"
```

### 8. Conferir o banco

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_01_totais_2025.sql"
```

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_02_integridade_modelo.sql"
```

Na coluna `DS_RESULTADO` tudo tem que estar **OK**. Se aparecer **FALHOU**, volte no passo 4 e refaça.

### 9. Criar o usuário do Power BI

Só na primeira vez. Troque `SUA_SENHA` pela sua senha nas **três** partes do comando:

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root -e "CREATE USER 'powerbi'@'localhost' IDENTIFIED BY 'SUA_SENHA'; CREATE USER 'powerbi'@'127.0.0.1' IDENTIFIED BY 'SUA_SENHA'; CREATE USER 'powerbi'@'::1' IDENTIFIED BY 'SUA_SENHA'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'localhost'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'127.0.0.1'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'::1';"
```

> **Atenção:** se aparecer `Operation CREATE USER failed`, o usuário já existe. Pule este passo e use a senha que já tinha.

### 10. Abrir a dashboard

1. Na pasta do projeto, abra **`powerbi\relatorio\A3-Dashboard.pbip`**.
2. Clique em **Página Inicial → Atualizar**.
3. Quando pedir login, clique na aba **Banco de dados**, use o usuário `powerbi` e a senha do passo 9.
4. Se aparecer um aviso sobre criptografia, clique em **OK**.

### 11. Conferir os números

Sem nenhum filtro, a página 1 tem que mostrar:

| Indicador | Valor |
| --- | --- |
| Boletins de ocorrência | 965.208 |
| Letalidade violenta | 3.892 |
| Mortes por intervenção do Estado | 800 |
| Roubos | 98.459 |
| Furtos | 187.984 |
| Estelionato | 146.981 |

Se bater, está tudo funcionando.

## Se der erro

| Erro | O que fazer |
| --- | --- |
| `Table 'seg_regiao' already exists` ou `Duplicate entry` | O banco já existia. Rode o passo 4 e refaça a partir do passo 5 |
| `Can't connect to MySQL server` | Ligue o MySQL no XAMPP (passo 3) |
| `Failed to open file` | O terminal não está na pasta do projeto, ou o comando foi colado quebrado em duas linhas. Abra a pasta `A3---Dashboard` no VS Code e cole o comando inteiro numa linha só |
| Acentos estranhos (`NiterÃ³i`) | Rode o passo 4 e refaça a partir do passo 5, copiando os comandos inteiros |
| `python` não é reconhecido | Reinstale o Python marcando "Add python.exe to PATH" |
| `Valor 'None' solicitado não foi encontrado` (Power BI) | Connector/NET errado. Desinstale e instale o 8.0.28 |
| `Access denied for user 'powerbi'` | Senha errada. Confira a senha do passo 9 |
| Taxas e população em branco | Rode o passo 7 e clique em **Atualizar** no Power BI |

## No dia a dia

1. Ligue o MySQL no XAMPP.
2. Abra `powerbi\relatorio\A3-Dashboard.pbip`.

Para pegar as alterações do grupo, rode `git pull` no terminal do VS Code. Se vierem scripts novos em `sql/`, refaça a partir do passo 4.

## Para saber mais

- O que a dashboard mostra: `docs/PLANO_DASHBOARD.md`
- Tabelas e correções do modelo: `docs/MODELO_DE_DADOS.md`
- Medidas DAX e tema: `powerbi/README.md`
- Significado de cada coluna: `dados/PLANILHA EXPLICADA.xlsx`

Este guia também está em PDF, em `docs/COMO_RODAR.pdf`. Ao mudar este arquivo, gere o PDF de novo.
