"""Gera o projeto Power BI (PBIP) da dashboard A3 a partir do modelo exportado em TMDL.

Script da GERACAO INICIAL do relatorio (24/11/2026). Ver README.md desta pasta.
A saida vai para ./saida/ e NAO toca em powerbi/relatorio/, que e a versao oficial.
"""
import json, re, shutil, uuid, pathlib, sys

SCRATCH = pathlib.Path(__file__).parent
REPO = SCRATCH.parents[1]
# Na geracao original o destino era REPO / "powerbi" / "relatorio" (apagado e recriado).
# Trocado para uma pasta local, para nunca sobrescrever as edicoes feitas no Power BI.
DESTINO = SCRATCH / "saida"
NOME = "A3-Dashboard"
TEMA_REPO = REPO / "powerbi" / "tema" / "tema-a3-criminalidade-rj.json"
BASE_THEMES = pathlib.Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes")
BASE_THEME = "Fluent2-CY26SU10"

SCH = "https://developer.microsoft.com/json-schemas/fabric/"
V_VISUAL, V_PAGE, V_REPORT = "2.5.0", "2.0.0", "3.1.0"
FATO = "seg_ocorrencia_mensal"


def escrever(caminho: pathlib.Path, conteudo):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(conteudo, (dict, list)):
        conteudo = json.dumps(conteudo, ensure_ascii=False, indent=2)
    caminho.write_text(conteudo, encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. MODELO SEMANTICO (TMDL exportado do Power BI aberto, com limpeza)
# ---------------------------------------------------------------------------
def gerar_modelo(raiz: pathlib.Path):
    origem = SCRATCH / "tmdl"
    destino = raiz / f"{NOME}.SemanticModel" / "definition"
    shutil.copytree(origem, destino)

    # tabela de datas automatica: some, a seg_periodo e a tabela de datas
    for f in (destino / "tables").glob("*.tmdl"):
        if f.name.startswith(("LocalDateTable_", "DateTableTemplate_")):
            f.unlink()

    def limpar(texto: str) -> str:
        texto = texto.replace("seg_dashboard seg_", "seg_")
        texto = re.sub(r"'(seg_[a-z_]+)'", r"\1", texto)  # nome sem espaco dispensa aspas
        return texto

    for f in destino.rglob("*.tmdl"):
        t = limpar(f.read_text(encoding="utf-8"))
        if f.name == "model.tmdl":
            t = re.sub(r"^ref table (LocalDateTable_|DateTableTemplate_).*\n", "", t, flags=re.M)
            t = t.replace("annotation __PBI_TimeIntelligenceEnabled = 1", "annotation __PBI_TimeIntelligenceEnabled = 0")
        if f.name == "relationships.tmdl":
            blocos = re.split(r"\n(?=relationship )", t)
            t = "\n".join(b for b in blocos if "LocalDateTable_" not in b)
        if "seg_periodo" in f.name:
            t = re.sub(r"\t\tvariation .*?(?=\n\t\tannotation)", "", t, flags=re.S)
        # chaves e codigos nao devem ser somados
        t = re.sub(r"(column (?:\w+_ID_\w+|\w+_NR_\w+|MUNI_CD_IBGE|MUNI_AA_POPULACAO)\n(?:\t\t.*\n)*?\t\tsummarizeBy: )sum",
                   r"\1none", t)
        nome = limpar(f.name)
        f.write_text(t, encoding="utf-8")
        if nome != f.name:
            f.rename(f.with_name(nome))

    sm = raiz / f"{NOME}.SemanticModel"
    escrever(sm / "definition.pbism", {
        "$schema": SCH + "item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}})
    escrever(sm / ".platform", {
        "$schema": SCH + "gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": NOME},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())}})


# ---------------------------------------------------------------------------
# 2. HELPERS DE VISUAL
# ---------------------------------------------------------------------------
def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}D"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def cor(hexa):
    return {"solid": {"color": lit(hexa)}}


def col(tabela, coluna):
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": coluna}}


def med(nome):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": FATO}}, "Property": nome}}


def proj(campo, nome_exib=None):
    alvo = campo.get("Column") or campo.get("Measure")
    ent = alvo["Expression"]["SourceRef"]["Entity"]
    p = {"field": campo, "queryRef": f"{ent}.{alvo['Property']}", "nativeQueryRef": alvo["Property"]}
    if nome_exib:
        p["displayName"] = nome_exib
    return p


def C(tabela, coluna, nome=None):
    return proj(col(tabela, coluna), nome)


def M(nome, exib=None):
    return proj(med(nome), exib)


def titulo(texto, subt=None):
    o = {"title": [{"properties": {"show": lit(True), "text": lit(texto)}}]}
    if subt:
        o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(subt)}}]
    return o


def filtro_medida_igual(nome_filtro, medida, valor):
    return {"name": nome_filtro, "field": med(medida), "type": "Advanced",
            "filter": {"Version": 2,
                       "From": [{"Name": "o", "Entity": FATO, "Type": 0}],
                       "Where": [{"Condition": {"Comparison": {
                           "ComparisonKind": 0,
                           "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "o"}}, "Property": medida}},
                           "Right": {"Literal": {"Value": f"{valor}L"}}}}}]}}


def filtro_coluna_in(nome_filtro, tabela, coluna, valores):
    return {"name": nome_filtro, "field": col(tabela, coluna), "type": "Categorical",
            "filter": {"Version": 2,
                       "From": [{"Name": "t", "Entity": tabela, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": coluna}}],
                           "Values": [[{"Literal": {"Value": "'" + v + "'"}}] for v in valores]}}}]}}


class Pagina:
    def __init__(self, nome, exibicao):
        self.nome, self.exibicao, self.visuais, self.z = nome, exibicao, [], 0

    def add(self, nome, tipo, x, y, w, h, query=None, objects=None, container=None,
            sort=None, filtros=None, extra=None):
        self.z += 1000
        visual = {"visualType": tipo}
        if query:
            q = {"queryState": {papel: {"projections": ps} for papel, ps in query.items()}}
            if sort:
                q["sortDefinition"] = {"sort": [{"field": c, "direction": d} for c, d in sort], "isDefaultSort": False}
            visual["query"] = q
        if objects:
            visual["objects"] = objects
        if container:
            visual["visualContainerObjects"] = container
        if extra:
            visual.update(extra)
        v = {"$schema": SCH + f"item/report/definition/visualContainer/{V_VISUAL}/schema.json",
             "name": nome,
             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
             "visual": visual}
        if filtros:
            v["filterConfig"] = {"filters": filtros}
        self.visuais.append(v)

    # ---- blocos repetidos ------------------------------------------------
    def texto(self, nome, x, y, w, h, linhas):
        paragrafos = [{"textRuns": [{"value": t, "textStyle": estilo}]} for t, estilo in linhas]
        self.add(nome, "textbox", x, y, w, h,
                 objects={"general": [{"properties": {"paragraphs": paragrafos}}]})

    def cartao(self, nome, x, y, w, h, medida, rotulo):
        self.add(nome, "card", x, y, w, h,
                 query={"Values": [M(medida, rotulo)]},
                 objects={"categoryLabels": [{"properties": {"show": lit(True)}}]},
                 container={"title": [{"properties": {"show": lit(False)}}]})

    def segmentador(self, nome, x, y, w, h, tabela, coluna, rotulo, grupo):
        self.add(nome, "slicer", x, y, w, h,
                 query={"Values": [C(tabela, coluna, rotulo)]},
                 objects={"data": [{"properties": {"mode": lit("Dropdown")}}]},
                 container={"title": [{"properties": {"show": lit(False)}}]},
                 extra={"syncGroup": {"groupName": grupo, "fieldChanges": True, "filterChanges": True}})


AZUL, CINZA, TEXTO = "#1F4E79", "#52606D", "#1F2933"


def cabecalho(p: Pagina, subtitulo):
    p.texto("titulo", 24, 8, 760, 64, [
        ("Criminalidade no Estado do Rio de Janeiro — 2025",
         {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": AZUL}),
        (subtitulo, {"fontFamily": "Segoe UI", "fontSize": "11pt", "color": CINZA}),
    ])
    filtros = [
        ("segMes", "seg_periodo", "PERI_NM_MES", "Mês", "mes"),
        ("segRegiao", "seg_regiao", "REGI_NM_REGIAO", "Região", "regiao"),
        ("segRisp", "seg_risp", "RISP_NM_RISP", "RISP", "risp"),
        ("segCategoria", "seg_categoria_ocorrencia", "CAOC_NM_CATEGORIA", "Categoria", "categoria"),
    ]
    x = 800
    for nome, t, c, rot, grupo in filtros:
        p.segmentador(nome, x, 12, 112, 56, t, c, rot, grupo)
        x += 116


def rodape(p: Pagina):
    p.texto("fonte", 24, 694, 1232, 22, [
        ("Fonte: ISP-RJ, base de evolução mensal por CISP (jan–dez 2025). População: IBGE, Censo 2022. "
         "Totais por município e região contam cada delegacia só no seu município-sede.",
         {"fontFamily": "Segoe UI", "fontSize": "8pt", "color": "#7B8794"})])


# ---------------------------------------------------------------------------
# 3. PAGINAS (conforme docs/PLANO_DASHBOARD.md)
# ---------------------------------------------------------------------------
def pagina_visao_geral():
    p = Pagina("visaoGeral", "1. Visão geral")
    cabecalho(p, "Como foi 2025? Os seis indicadores do ano e onde eles se concentram")
    kpis = [("Total de BOs", "Boletins de ocorrência"),
            ("Letalidade violenta", "Letalidade violenta"),
            ("Mortes por intervencao do Estado", "Mortes por intervenção do Estado"),
            ("Roubos", "Roubos"), ("Furtos", "Furtos"), ("Estelionato", "Estelionato")]
    for i, (m, rot) in enumerate(kpis):
        p.cartao(f"kpi{i}", 24 + i * 207, 84, 197, 104, m, rot)

    p.add("linhaLetalidade", "lineChart", 24, 200, 610, 236,
          query={"Category": [C("seg_periodo", "PERI_NM_MES", "Mês")],
                 "Y": [M("Letalidade violenta", "Letalidade violenta")]},
          sort=[(col("seg_periodo", "PERI_NM_MES"), "Ascending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Letalidade violenta por mês", "Mortes por homicídio, latrocínio, lesão seguida de morte, feminicídio e intervenção do Estado"))

    p.add("barrasRegiao", "clusteredBarChart", 646, 200, 610, 236,
          query={"Category": [C("seg_regiao", "REGI_NM_REGIAO", "Região")],
                 "Y": [M("Letalidade violenta (por sede)", "Letalidade violenta")]},
          sort=[(med("Letalidade violenta (por sede)"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Letalidade violenta por região", "Cada delegacia conta no seu município-sede"))

    p.add("barrasCategoria", "clusteredBarChart", 24, 448, 610, 240,
          query={"Category": [C("seg_categoria_ocorrencia", "CAOC_NM_CATEGORIA", "Categoria")],
                 "Y": [M("Ocorrencias", "Ocorrências")]},
          sort=[(med("Ocorrencias"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Ocorrências por categoria"))

    p.add("top10Delegacias", "clusteredBarChart", 646, 448, 610, 240,
          query={"Category": [C("seg_cisp", "CISP_NM_CISP", "Delegacia")],
                 "Y": [M("Letalidade violenta", "Letalidade violenta")]},
          sort=[(med("Letalidade violenta"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}],
                   "dataPoint": [{"properties": {"fill": cor("#C0392B")}}]},
          container=titulo("Top 10 delegacias em letalidade violenta"),
          filtros=[filtro_medida_igual("filtroTop10", "Esta no top 10 (letalidade)", 1)])
    rodape(p)
    return p


def pagina_territorio():
    p = Pagina("territorio", "2. Território")
    cabecalho(p, "Onde acontece? Indicadores por município, região e área policial")

    p.add("tabelaMunicipios", "tableEx", 24, 84, 610, 604,
          query={"Values": [C("seg_municipio", "MUNI_NM_MUNICIPIO", "Município"),
                            M("Populacao (por sede)", "População"),
                            M("Letalidade violenta (por sede)", "Letalidade"),
                            M("Taxa de letalidade violenta (100 mil)", "Letalidade / 100 mil"),
                            M("Roubos (por sede)", "Roubos"),
                            M("Taxa de roubos (100 mil)", "Roubos / 100 mil")]},
          sort=[(med("Taxa de letalidade violenta (100 mil)"), "Descending")],
          container=titulo("Municípios", "Taxas por 100 mil habitantes, ordenadas pela letalidade"))

    p.add("matrizRisp", "pivotTable", 646, 84, 610, 360,
          query={"Rows": [C("seg_risp", "RISP_NM_RISP", "RISP"),
                          C("seg_aisp", "AISP_NM_AISP", "AISP"),
                          C("seg_cisp", "CISP_NM_CISP", "Delegacia")],
                 "Values": [M("Letalidade violenta", "Letalidade"),
                            M("Roubos", "Roubos"), M("Furtos", "Furtos"),
                            M("Total de BOs", "BOs")]},
          container=titulo("Áreas policiais: RISP → AISP → delegacia", "Clique no + para abrir cada nível"))

    p.add("barrasTaxaRegiao", "clusteredBarChart", 646, 456, 610, 232,
          query={"Category": [C("seg_regiao", "REGI_NM_REGIAO", "Região")],
                 "Y": [M("Taxa de letalidade violenta (100 mil)", "Letalidade / 100 mil")]},
          sort=[(med("Taxa de letalidade violenta (100 mil)"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Taxa de letalidade violenta por região", "Por 100 mil habitantes"))
    rodape(p)
    return p


def pagina_tipos():
    p = Pagina("tiposCrime", "3. Tipos de crime")
    cabecalho(p, "O que acontece? Os tipos de crime mais registrados e sua evolução")

    p.add("barrasTipos", "clusteredBarChart", 24, 84, 500, 604,
          query={"Category": [C("seg_tipo_ocorrencia", "TIOC_NM_TIPO_OCORRENCIA", "Tipo")],
                 "Y": [M("Ocorrencias", "Ocorrências")]},
          sort=[(med("Ocorrencias"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Ocorrências por tipo de crime", "Sem os tipos que são totais de outros tipos"))

    p.add("linhaPatrimonio", "lineChart", 536, 84, 720, 300,
          query={"Category": [C("seg_periodo", "PERI_NM_MES", "Mês")],
                 "Y": [M("Roubos", "Roubos"), M("Furtos", "Furtos"), M("Estelionato", "Estelionato")]},
          sort=[(col("seg_periodo", "PERI_NM_MES"), "Ascending")],
          container=titulo("Roubos, furtos e estelionato por mês"))

    mulher = [("Estupro", "Estupro"), ("Feminicidio", "Feminicídio"),
              ("Tentativa de feminicidio", "Tentativa de feminicídio")]
    p.texto("tituloMulher", 536, 396, 720, 30, [
        ("Crimes contra a mulher", {"fontFamily": "Segoe UI Semibold", "fontSize": "12pt", "color": AZUL})])
    for i, (m, rot) in enumerate(mulher):
        p.cartao(f"kpiMulher{i}", 536 + i * 244, 430, 232, 100, m, rot)

    p.add("rosquinhaCategoria", "donutChart", 536, 542, 720, 146,
          query={"Category": [C("seg_categoria_ocorrencia", "CAOC_NM_CATEGORIA", "Categoria")],
                 "Y": [M("Ocorrencias", "Ocorrências")]},
          container=titulo("Participação de cada categoria"))
    rodape(p)
    return p


def pagina_letalidade():
    p = Pagina("letalidadePolicia", "4. Letalidade e polícia")
    cabecalho(p, "Quem morre e o que a polícia faz? Composição da letalidade e produção policial")

    kpis = [("Letalidade violenta", "Letalidade violenta"), ("CVLI", "CVLI"),
            ("Mortes por intervencao do Estado", "Mortes por intervenção do Estado"),
            ("% Letalidade por intervencao", "% da letalidade causada pelo Estado")]
    for i, (m, rot) in enumerate(kpis):
        p.cartao(f"kpiLetal{i}", 24 + i * 311, 84, 301, 100, m, rot)

    p.add("composicaoLetalidade", "clusteredBarChart", 24, 196, 610, 240,
          query={"Category": [C("seg_tipo_ocorrencia", "TIOC_NM_TIPO_OCORRENCIA", "Tipo")],
                 "Y": [M("Ocorrencias", "Mortes")]},
          sort=[(med("Ocorrencias"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}]},
          container=titulo("Composição da letalidade violenta", "Os cinco tipos que somam o indicador oficial"),
          filtros=[filtro_coluna_in("filtroTiposLetalidade", "seg_tipo_ocorrencia", "TIOC_CD_TIPO_OCORRENCIA",
                                    ["hom_doloso", "hom_por_interv_policial", "latrocinio",
                                     "lesao_corp_morte", "feminicidio"])])

    p.add("mdipRisp", "clusteredBarChart", 646, 196, 610, 240,
          query={"Category": [C("seg_risp", "RISP_NM_RISP", "RISP")],
                 "Y": [M("Mortes por intervencao do Estado", "Mortes por intervenção do Estado")]},
          sort=[(med("Mortes por intervencao do Estado"), "Descending")],
          objects={"labels": [{"properties": {"show": lit(True)}}],
                   "dataPoint": [{"properties": {"fill": cor("#C0392B")}}]},
          container=titulo("Mortes por intervenção do Estado por RISP"))

    p.add("atividadePolicial", "clusteredColumnChart", 24, 448, 1232, 240,
          query={"Category": [C("seg_periodo", "PERI_NM_MES", "Mês")],
                 "Y": [M("Prisoes em flagrante", "Prisões em flagrante"),
                       M("Mandados de prisao cumpridos", "Mandados de prisão cumpridos"),
                       M("Veiculos recuperados", "Veículos recuperados")]},
          sort=[(col("seg_periodo", "PERI_NM_MES"), "Ascending")],
          container=titulo("Atividade policial por mês"))
    rodape(p)
    return p


# ---------------------------------------------------------------------------
# 4. RELATORIO
# ---------------------------------------------------------------------------
def gerar_relatorio(raiz: pathlib.Path):
    rep = raiz / f"{NOME}.Report"
    d = rep / "definition"
    escrever(rep / "definition.pbir", {
        "$schema": SCH + "item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}}})
    escrever(rep / ".platform", {
        "$schema": SCH + "gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": NOME},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())}})
    escrever(d / "version.json", {
        "$schema": SCH + "item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})

    tema_nome = TEMA_REPO.name
    versao_tema = {"visual": V_VISUAL, "page": V_PAGE, "report": V_REPORT}
    escrever(d / "report.json", {
        "$schema": SCH + f"item/report/definition/report/{V_REPORT}/schema.json",
        "themeCollection": {
            "baseTheme": {"name": BASE_THEME, "reportVersionAtImport": versao_tema, "type": "SharedResources"},
            "customTheme": {"name": tema_nome, "reportVersionAtImport": versao_tema, "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": BASE_THEME, "path": f"BaseThemes/{BASE_THEME}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": tema_nome, "path": tema_nome, "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})
    shutil.copy(BASE_THEMES / f"{BASE_THEME}.json",
                (rep / "StaticResources" / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
                or rep / "StaticResources" / "SharedResources" / "BaseThemes" / f"{BASE_THEME}.json")
    (rep / "StaticResources" / "RegisteredResources").mkdir(parents=True, exist_ok=True)
    shutil.copy(TEMA_REPO, rep / "StaticResources" / "RegisteredResources" / tema_nome)

    paginas = [pagina_visao_geral(), pagina_territorio(), pagina_tipos(), pagina_letalidade()]
    escrever(d / "pages" / "pages.json", {
        "$schema": SCH + "item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.nome for p in paginas], "activePageName": paginas[0].nome})
    for p in paginas:
        escrever(d / "pages" / p.nome / "page.json", {
            "$schema": SCH + f"item/report/definition/page/{V_PAGE}/schema.json",
            "name": p.nome, "displayName": p.exibicao, "displayOption": "FitToPage",
            "height": 720, "width": 1280})
        for v in p.visuais:
            escrever(d / "pages" / p.nome / "visuals" / v["name"] / "visual.json", v)
    return sum(len(p.visuais) for p in paginas)


def main():
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir(parents=True)
    gerar_modelo(DESTINO)
    n = gerar_relatorio(DESTINO)
    escrever(DESTINO / f"{NOME}.pbip", {
        "$schema": SCH + "pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOME}.Report"}}],
        "settings": {"enableAutoRecovery": True}})
    print(f"projeto gerado em {DESTINO} com {n} visuais")


if __name__ == "__main__":
    main()
