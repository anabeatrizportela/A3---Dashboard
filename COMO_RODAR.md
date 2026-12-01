# Como rodar o projeto?

Passo a passo para quem vai abrir a dashboard pela primeira vez, num computador que ainda não tem banco de dados, VS Code nem Power BI instalados.

Ao final você vai ter o banco `seg_dashboard` rodando no XAMPP, com os dados de 2025, e a dashboard aberta no Power BI lendo esse banco.

Na primeira vez leva entre 40 minutos e 1 hora, contando os downloads.

## Sumário

1. [Programas e versões](#1-programas-e-versões)
2. [Instalar o Git](#2-instalar-o-git)
3. [Instalar o VS Code](#3-instalar-o-vs-code)
4. [Instalar o XAMPP](#4-instalar-o-xampp)
5. [Instalar o Python](#5-instalar-o-python)
6. [Instalar o driver MySQL Connector/NET 8.0.28](#6-instalar-o-driver-mysql-connectornet-8028)
7. [Instalar o Power BI Desktop](#7-instalar-o-power-bi-desktop)
8. [Baixar o projeto](#8-baixar-o-projeto)
9. [Ligar o MySQL](#9-ligar-o-mysql)
10. [Criar o banco e carregar os dados](#10-criar-o-banco-e-carregar-os-dados)
11. [Conferir o banco](#11-conferir-o-banco)
12. [Criar o usuário do Power BI](#12-criar-o-usuário-do-power-bi)
13. [Abrir a dashboard](#13-abrir-a-dashboard)
14. [Conferir os números](#14-conferir-os-números)
15. [Uso no dia a dia](#15-uso-no-dia-a-dia)
16. [Problemas comuns](#16-problemas-comuns)

---

## 1. Programas e versões

| Programa | Versão usada no projeto | Obrigatório | Para que serve |
| --- | --- | --- | --- |
| Windows | 10 ou 11, 64 bits | Sim | Sistema operacional. O Power BI Desktop só existe para Windows |
| Git | 2.56 ou mais recente | Sim | Baixar o projeto do GitHub e receber as atualizações |
| Visual Studio Code | 1.148 ou mais recente | Sim | Abrir a pasta do projeto e rodar os comandos no terminal |
| XAMPP | **8.2.12** (vem com MariaDB 10.4.32) | Sim | Banco de dados MySQL/MariaDB local |
| Python | 3.12 ou mais recente | Sim | Gerar a população dos municípios a partir do IBGE |
| MySQL Connector/NET | **8.0.28, exatamente esta** | Sim | Driver que deixa o Power BI ler o MySQL |
| Power BI Desktop | 2.159 (outubro/2026) ou mais recente | Sim | Abrir a dashboard |

A única versão que **não pode** ser outra é a do Connector/NET. A partir da 8.0.29 o driver não aceita mais conexão sem criptografia, que é o caso do MySQL do XAMPP, e o Power BI mostra o erro *"Valor 'None' solicitado não foi encontrado"*.

O XAMPP 8.2.12 é a versão em que os scripts foram testados. Uma versão mais nova provavelmente funciona, mas se der problema volte para a 8.2.12.

### Onde baixar

| Programa | Endereço |
| --- | --- |
| Git | https://git-scm.com/download/win |
| VS Code | https://code.visualstudio.com/ |
| XAMPP 8.2.12 | https://sourceforge.net/projects/xampp/files/XAMPP%20Windows/8.2.12/ |
| Python | https://www.python.org/downloads/windows/ |
| Connector/NET 8.0.28 | https://downloads.mysql.com/archives/c-net/ |
| Power BI Desktop | Microsoft Store (procure "Power BI Desktop") ou https://www.microsoft.com/pt-br/download/details.aspx?id=58494 |

---

## 2. Instalar o Git

1. Baixe o instalador **64-bit Git for Windows Setup**.
2. Execute e vá clicando em **Next** mantendo as opções padrão até **Install**.
3. Para conferir, abra o menu Iniciar, procure **PowerShell**, abra e digite:

```powershell
git --version
```

Deve aparecer algo como `git version 2.56.0.windows.1`.

---

## 3. Instalar o VS Code

1. Baixe o instalador para Windows (**User Installer, x64**).
2. Na tela **Selecionar Tarefas Adicionais**, marque:
    - Adicionar a ação "Abrir com Code" ao menu de contexto de arquivo
    - Adicionar a ação "Abrir com Code" ao menu de contexto de diretório
    - Adicionar ao PATH
3. Conclua a instalação.

O terminal do VS Code abre no **PowerShell** por padrão no Windows. Todos os comandos deste guia são para o PowerShell.

---

## 4. Instalar o XAMPP

1. Baixe o arquivo `xampp-windows-x64-8.2.12-0-VS16-installer.exe` no link do SourceForge.
2. Execute. Se aparecer um aviso sobre o Controle de Conta de Usuário (UAC), clique em **OK**. Ele só avisa para não instalar dentro de `C:\Program Files`.
3. Na tela de componentes, deixe marcados pelo menos **MySQL** e **phpMyAdmin**. O **Apache** também, se quiser usar o phpMyAdmin no navegador.
4. Mantenha a pasta de instalação **`C:\xampp`**. Os comandos deste guia usam esse caminho.
5. Conclua e abra o **XAMPP Control Panel**.

O XAMPP vem com o usuário `root` **sem senha**, e os comandos deste guia contam com isso. Se você colocou senha no `root`, acrescente `-p` depois de `-u root` em todos os comandos (ele vai pedir a senha).

---

## 5. Instalar o Python

1. Baixe o instalador **Windows installer (64-bit)** da versão 3.12 ou mais recente.
2. Na primeira tela do instalador, **marque a caixa "Add python.exe to PATH"** antes de clicar em **Install Now**. Sem isso o comando `python` não funciona no terminal.
3. Para conferir, abra um PowerShell **novo** e digite:

```powershell
python --version
```

Deve aparecer `Python 3.12.x` ou mais recente. O script do projeto só usa a biblioteca padrão do Python, então não precisa instalar nenhum pacote.

---

## 6. Instalar o driver MySQL Connector/NET 8.0.28

O Power BI não conversa com o MySQL sozinho. Ele precisa deste driver.

1. Se já existir outra versão instalada, desinstale antes: **Configurações → Aplicativos → Aplicativos instalados**, procure **MySQL Connector NET** e clique em **Desinstalar**.
2. Abra https://downloads.mysql.com/archives/c-net/
3. Em **Product Version**, escolha **8.0.28**. Em **Operating System**, deixe **Microsoft Windows**.
4. Clique em **Download** na linha **Windows (x86, 32-bit), MSI Installer**. Apesar do nome, é esse mesmo que serve para Windows 64 bits.
5. Execute o `mysql-connector-net-8.0.28.msi` e instale com a opção **Typical**.

Para conferir, veja se existe a pasta `C:\Program Files (x86)\MySQL\MySQL Connector Net 8.0.28`. Se a pasta tiver outro número, a versão errada ainda está instalada.

---

## 7. Instalar o Power BI Desktop

1. Instale pela **Microsoft Store** (procure "Power BI Desktop") ou pelo link da Microsoft.
2. Abra uma vez para conferir que funciona e feche. Se o driver do passo 6 foi instalado com o Power BI aberto, ele só reconhece depois de fechar e abrir de novo.

---

## 8. Baixar o projeto

1. Abra o VS Code.
2. Abra o terminal: menu **Terminal → Novo Terminal** (ou **Ctrl + '**).
3. Rode, um de cada vez:

```powershell
cd $HOME\Documents
```

```powershell
git clone https://github.com/anabeatrizportela/A3---Dashboard.git
```

Se o Git pedir login, entre com a sua conta do GitHub que tem acesso ao repositório.

4. Abra a pasta baixada no VS Code:

```powershell
code A3---Dashboard
```

5. Na janela nova do VS Code, abra o terminal de novo (**Ctrl + '**). Ele já abre dentro da pasta do projeto. **Todos os comandos a partir daqui precisam ser rodados nesse terminal**, porque os caminhos `sql/...` são relativos à pasta do projeto.

Para conferir que está na pasta certa:

```powershell
Get-Location
```

O caminho tem que terminar em `A3---Dashboard`.

---

## 9. Ligar o MySQL

1. Abra o **XAMPP Control Panel**.
2. Na linha **MySQL**, clique em **Start**. O nome fica com fundo verde e aparece a porta **3306**.
3. Se o Windows perguntar sobre o firewall, permita em **redes privadas**.

O MySQL precisa estar ligado sempre que você for rodar os scripts ou atualizar a dashboard. Depois de reiniciar o computador, ligue de novo.

---

## 10. Criar o banco e carregar os dados

Rode os comandos abaixo **na ordem**, um de cada vez, no terminal do VS Code. Se um comando não mostrar nada, deu certo.

**10.1 Criar o banco e as 11 tabelas**

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 -e "source sql/01_TABELAS.sql"
```

**10.2 Carregar os dados de 2025** (85.986 linhas)

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 -e "source sql/02_CARGA.sql"
```

**10.3 Aplicar as correções do modelo**

São 4 scripts em `sql/migrations/`. Eles marcam os tipos de ocorrência que são totais de outros tipos, o município-sede de cada delegacia, a data de cada mês e criam as colunas de população. Este comando roda os 4 na ordem:

```powershell
Get-ChildItem sql/migrations/03_*.sql | Sort-Object Name | ForEach-Object { & "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/migrations/$($_.Name)" }
```

Vai aparecer uma tabelinha com `ATOMICO - mantido como N`. É normal: o primeiro script confere se `apreensao_drogas` é um total de outros tipos e decide que não é.

**10.4 Gerar a população dos municípios**

O arquivo com a população não fica no repositório, ele é gerado a partir da API do IBGE (Censo 2022). Precisa de internet.

```powershell
python -I scripts/gerar_populacao_ibge.py
```

Deve terminar com `92 municipios lidos` e `Seed escrito em sql\seed\04_POPULACAO_IBGE.sql`.

**10.5 Carregar a população no banco**

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/seed/04_POPULACAO_IBGE.sql"
```

O `--default-character-set=utf8mb4` em todos os comandos é o que garante que os acentos fiquem certos (Niterói, São Gonçalo, 5ª DP).

---

## 11. Conferir o banco

O projeto tem dois scripts de conferência. Cada teste devolve **OK** ou **FALHOU** na coluna `DS_RESULTADO`.

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_01_totais_2025.sql"
```

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root --default-character-set=utf8mb4 seg_dashboard -e "source sql/qa/qa_02_integridade_modelo.sql"
```

Todos os testes têm que dar **OK**. Duas consultas do segundo script devolvem uma lista em vez de OK (as delegacias que atendem mais de um município e os tipos marcados como total); elas são só informativas.

Se aparecer algum **FALHOU**, não siga em frente: a dashboard vai mostrar número errado. Apague o banco (ver [Começar de novo](#começar-de-novo)) e refaça o passo 10.

---

## 12. Criar o usuário do Power BI

O Power BI costuma recusar conexão com senha vazia, e não é uma boa ideia ele usar o `root`. Por isso o projeto usa um usuário que **só consegue ler** o banco.

Troque `SUA_SENHA` pela senha que você quiser, **nas três partes do comando**, e rode:

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root -e "CREATE USER 'powerbi'@'localhost' IDENTIFIED BY 'SUA_SENHA'; CREATE USER 'powerbi'@'127.0.0.1' IDENTIFIED BY 'SUA_SENHA'; CREATE USER 'powerbi'@'::1' IDENTIFIED BY 'SUA_SENHA'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'localhost'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'127.0.0.1'; GRANT SELECT ON seg_dashboard.* TO 'powerbi'@'::1';"
```

O usuário é criado três vezes porque, dependendo do computador, o Power BI chega no MySQL como `localhost`, `127.0.0.1` ou `::1`.

Anote a senha. Ela vai ser pedida no próximo passo.

Se aparecer `Operation CREATE USER failed`, o usuário já existe. Use a senha que foi criada antes.

---

## 13. Abrir a dashboard

1. Confira que o MySQL está ligado no XAMPP.
2. No Explorador de Arquivos, entre na pasta do projeto e dê dois cliques em **`powerbi\relatorio\A3-Dashboard.pbip`**.
3. A dashboard abre **sem dados**. Isso é normal: os dados não ficam no repositório, eles vêm do seu banco.
4. Clique em **Página Inicial → Atualizar**.
5. Quando pedir credenciais:
    - clique na aba **Banco de dados**, à esquerda (não use "Windows");
    - **Nome de usuário:** `powerbi`;
    - **Senha:** a do passo 12;
    - clique em **Conectar**.
6. Se aparecer um aviso de que não foi possível conectar usando criptografia, clique em **OK**. O banco está no seu próprio computador, então não tem problema.
7. Espere terminar de carregar.

A dashboard tem 4 páginas, nas abas de baixo: **1. Visão geral**, **2. Território**, **3. Tipos de crime** e **4. Letalidade e polícia**.

---

## 14. Conferir os números

Sem nenhum filtro selecionado, a dashboard tem que mostrar:

| Onde | Indicador | Valor |
| --- | --- | --- |
| Página 1, cartões | Boletins de ocorrência | 965.208 |
| Página 1, cartões | Letalidade violenta | 3.892 |
| Página 1, cartões | Mortes por intervenção do Estado | 800 |
| Página 1, cartões | Roubos | 98.459 |
| Página 1, cartões | Furtos | 187.984 |
| Página 1, cartões | Estelionato | 146.981 |
| Página 1, gráfico "Ocorrências por categoria" | Letalidade violenta e Furtos | 3.892 e 187.984 (iguais aos cartões) |
| Página 1, "Letalidade violenta por região" | Soma das 4 barras | 3.892 |
| Página 3, cartões | Estupro e Feminicídio | 5.867 e 105 |
| Página 4, cartões | CVLI | 3.092 |

Se algum número estiver diferente, veja a seção 16.

---

## 15. Uso no dia a dia

**Antes de abrir a dashboard**

1. Ligue o MySQL no XAMPP.
2. Abra `powerbi\relatorio\A3-Dashboard.pbip`.
3. Os dados da última atualização já aparecem. Só precisa clicar em **Atualizar** se o banco mudou.

**Para pegar as alterações do grupo**

No terminal do VS Code, dentro da pasta do projeto:

```powershell
git pull
```

Se a atualização trouxer arquivos novos em `sql/migrations/`, rode esses scripts no banco antes de abrir a dashboard. Na dúvida, comece de novo (abaixo).

**Ao alterar a dashboard**

Salve no Power BI com **Ctrl + S**. Ele grava a dashboard em arquivos de texto dentro de `powerbi/relatorio/`, e são esses arquivos que vão para o Git. A pasta `.pbi` que o Power BI cria lá dentro é local e não vai para o repositório.

### Começar de novo

Para apagar o banco e refazer tudo (por exemplo, depois de um erro no meio da carga):

```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root -e "DROP DATABASE IF EXISTS seg_dashboard;"
```

Depois refaça os passos 10 e 11. O usuário `powerbi` não é apagado junto com o banco, então o passo 12 não precisa ser repetido.

---

## 16. Problemas comuns

| O que aparece | Por quê | Como resolver |
| --- | --- | --- |
| `Can't connect to MySQL server on 'localhost'` | MySQL desligado | Ligue o MySQL no XAMPP (passo 9) |
| MySQL não liga no XAMPP, porta 3306 ocupada | Outro MySQL instalado no computador | Pare o outro serviço em **Serviços do Windows** (`services.msc`) ou mude a porta no XAMPP (**Config → my.ini**) |
| `Failed to open file 'sql\01_TABELAS.sql', error: 2` | O terminal não está na pasta do projeto | Abra a pasta `A3---Dashboard` no VS Code e use o terminal dele (passo 8) |
| `Table 'SEG_...' already exists` | O banco já tinha sido criado | Apague o banco ([Começar de novo](#começar-de-novo)) e refaça o passo 10 |
| `Duplicate entry` no `02_CARGA.sql` | A carga já tinha sido feita | Mesma solução: apague o banco e refaça o passo 10 |
| Acentos estranhos (`NiterÃ³i`) | Script rodado sem `--default-character-set=utf8mb4` | Apague o banco e refaça o passo 10 copiando os comandos inteiros |
| `python` abre a Microsoft Store ou não é reconhecido | Python instalado sem "Add python.exe to PATH" | Reinstale o Python marcando a caixa. Se ainda abrir a Store, procure **"aliases de execução"** nas Configurações do Windows e desligue `python.exe` e `python3.exe` |
| Erro de conexão no `gerar_populacao_ibge.py` | Sem internet ou API do IBGE fora do ar | Tente de novo mais tarde. Sem esse passo, só as taxas por 100 mil ficam em branco |
| `Valor 'None' solicitado não foi encontrado` (Power BI) | Connector/NET 8.0.29 ou mais novo | Desinstale e instale o 8.0.28 (passo 6). Depois limpe as permissões (linha abaixo) |
| Power BI continua usando uma conexão antiga com erro | Credencial guardada da tentativa anterior | **Arquivo → Opções e configurações → Configurações da fonte de dados**, selecione `localhost:3306;seg_dashboard` e clique em **Limpar permissões** |
| Power BI não mostra "Banco de dados MySQL" ou pede para instalar componentes | Driver não instalado, ou Power BI aberto desde antes da instalação | Instale o Connector/NET 8.0.28 e reinicie o Power BI |
| `Access denied for user 'powerbi'` | Senha errada ou usuário não criado | Confira a senha. Se não lembrar, apague e crie de novo: rode `DROP USER` para os três (`'powerbi'@'localhost'`, `'powerbi'@'127.0.0.1'` e `'powerbi'@'::1'`) e refaça o passo 12 |
| Medida com erro de coluna não encontrada (`TIOC_FL_AGREGADO`, `CIMU_FL_SEDE`, `PERI_DT_REFERENCIA`) | As correções do passo 10.3 não foram aplicadas | Rode o passo 10.3 e atualize a dashboard |
| Taxas por 100 mil e população em branco | População não carregada | Rode os passos 10.4 e 10.5 e atualize a dashboard |
| Letalidade mostra 7.803, ou Furtos 376.530 | Algum visual somando o total junto com as partes | Veja `docs/MODELO_DE_DADOS.md`, armadilha 1 |
| CVLI mostra 2.987 | Fórmula antiga, sem feminicídio | O certo é 3.092. Use a medida `CVLI` do projeto |

---

## Para saber mais

| Assunto | Arquivo |
| --- | --- |
| O que a dashboard mostra e por quê | `docs/PLANO_DASHBOARD.md` |
| Tabelas, relacionamentos e as correções do modelo | `docs/MODELO_DE_DADOS.md` |
| Ordem dos scripts e o que cada teste confere | `sql/RUNBOOK.md` |
| Medidas DAX, tema e como montar a dashboard do zero no Power BI | `powerbi/README.md` |
| Significado de cada coluna | `dados/PLANILHA EXPLICADA.xlsx`, aba INDICE |

Este guia também está em PDF, em `docs/COMO_RODAR.pdf`. Se mudar alguma coisa aqui, gere o PDF de novo para os dois ficarem iguais.
