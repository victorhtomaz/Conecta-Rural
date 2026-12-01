"""Gera site, OWL, RDF e evidências de execução SPARQL."""

import argparse
import json
import re
from datetime import date
from pathlib import Path
from shutil import copyfile
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from rdflib import BNode, Graph, Literal, Namespace, URIRef, __version__
from rdflib.namespace import DCTERMS, FOAF, OWL, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).resolve().parent
ORG = Namespace("http://www.w3.org/ns/org#")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
LICENSE = URIRef("https://creativecommons.org/licenses/by/4.0/")
PRODUCTIONS = {"Publicacao", "TrabalhoAcademico"}
ROLES = {"Docente": ("departamento", "Departamento"), "Discente": ("curso", "Curso")}
PROFILE_LISTS = {"areas": "Area", "disciplinas": "Disciplina", "projetos": "Projeto", "grupos": "GrupoPesquisa"}
ENTITY_TYPES = set(PROFILE_LISTS.values()) | PRODUCTIONS | {"Instituicao", "UnidadeAcademica", "Departamento", "Curso"}


def validar(catalogo):
    """Verifica chaves e referências antes de gerar os arquivos."""
    perfis, entidades = catalogo["perfis"], catalogo["entidades"]
    termos = catalogo.get("termosInstitucionais", {})
    if perfis.keys() & entidades.keys():
        raise ValueError("Um identificador aparece em perfis e entidades.")
    for chave in (*perfis, *entidades, *termos):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", chave) or chave in {
            "esquema-areas", "esquema-termos-institucionais", "catalogo", "turtle"
        }:
            raise ValueError(f"Identificador inválido ou reservado: {chave}")
    date.fromisoformat(catalogo["atualizacao"])
    fontes = catalogo.get("fontes", [])
    if not fontes or not all(isinstance(f, str) and f.strip() for f in fontes):
        raise ValueError("Campo fontes deve conter ao menos uma fonte textual válida.")
    for url in catalogo.get("fontesInstitucionais", []):
        partes_url = urlsplit(url)
        if not partes_url.hostname or partes_url.scheme != "https":
            raise ValueError(f"Fonte institucional deve usar HTTPS: {url}")
    for chave, termo in termos.items():
        if "termoPai" in termo and termo["termoPai"] not in termos:
            raise ValueError(f"Termo pai inválido em {chave}.")

    def conferir(referencia, tipo):
        if referencia not in entidades or entidades[referencia]["tipo"] != tipo:
            raise ValueError(f"Referência inválida: {referencia}. Esperado: {tipo}.")

    for chave, entidade in entidades.items():
        tipo = entidade["tipo"]
        if tipo not in ENTITY_TYPES:
            raise ValueError(f"Tipo desconhecido em {chave}: {tipo}")
        if "pesquisa" in entidade and (tipo != "Projeto" or type(entidade["pesquisa"]) is not bool):
            raise ValueError(f"Campo pesquisa inválido em {chave}.")
        if tipo == "UnidadeAcademica":
            conferir(entidade["superior"], "Instituicao")
        if tipo == "Departamento":
            conferir(entidade["superior"], "UnidadeAcademica")
        if tipo == "Curso":
            conferir(entidade["unidade"], "UnidadeAcademica")
        if tipo in PRODUCTIONS and (not entidade["autores"] or not set(entidade["autores"]) <= perfis.keys()):
            raise ValueError(f"Autoria ausente ou inválida em {chave}.")
        if "referencia" in entidade and (
            tipo != "Area" or not re.fullmatch(r"https://www\.wikidata\.org/entity/Q[1-9][0-9]*", entidade["referencia"])
        ):
            raise ValueError(f"Referência temática inválida em {chave}.")
        if "mesmoComo" in entidade and (
            tipo != "Instituicao" or not re.fullmatch(r"https://www\.wikidata\.org/entity/Q[1-9][0-9]*", entidade["mesmoComo"])
        ):
            raise ValueError(f"Referência de identidade inválida em {chave}.")

    for chave, perfil in perfis.items():
        if "termoVinculo" in perfil and perfil["termoVinculo"] not in termos:
            raise ValueError(f"Termo de vínculo inválido em {chave}.")
        for projeto, papel in perfil.get("papeisProjeto", {}).items():
            if projeto not in perfil.get("projetos", []) or papel not in termos:
                raise ValueError(f"Papel de projeto inválido em {chave}: {projeto}.")
        campo, tipo = ROLES[perfil["tipo"]]
        conferir(perfil["instituicao"], "Instituicao")
        conferir(perfil["unidade"], "UnidadeAcademica")
        conferir(perfil[campo], tipo)
        relacao = "superior" if campo == "departamento" else "unidade"
        if (entidades[perfil[campo]][relacao] != perfil["unidade"]
                or entidades[perfil["unidade"]]["superior"] != perfil["instituicao"]):
            raise ValueError(f"Vínculo institucional inconsistente em {chave}.")
        for campo, tipo in PROFILE_LISTS.items():
            for referencia in perfil.get(campo, []):
                conferir(referencia, tipo)
        for formacao in perfil.get("formacoes", []):
            conferir(formacao["instituicao"], "Instituicao")
        for link in perfil.get("links", []):
            if not urlsplit(link["url"]).hostname or urlsplit(link["url"]).scheme != "https":
                raise ValueError(f"Link de perfil deve usar HTTPS: {chave}")


def texto(valor):
    return Literal(valor, lang="pt-BR")


def ano(valor):
    if type(valor) is not int or not 1000 <= valor <= 9999:
        raise ValueError(f"Ano inválido: {valor!r}")
    return Literal(str(valor), datatype=XSD.gYear)


def gerar_grafo(catalogo, base):
    graf = Graph()
    documento = URIRef(base + "ontologia/dados.ttl")
    ontologia = URIRef(base + "ontologia/ontologia.owl")
    ids = Namespace(str(documento) + "#")
    ex = Namespace(str(ontologia) + "#")
    for prefixo, ns in [("ex", ex), ("id", ids), ("org", ORG), ("dcat", DCAT), ("owl", OWL)]:
        graf.bind(prefixo, ns)

    conjunto, distribuicao = ids["catalogo"], ids["turtle"]
    graf.add((conjunto, RDF.type, DCAT.Dataset))
    graf.add((conjunto, DCTERMS.title, texto("Diretório acadêmico demonstrativo")))
    graf.add((conjunto, DCTERMS.description, texto("Perfis, vínculos e produções acadêmicas fictícios.")))
    graf.add((conjunto, DCTERMS.modified, Literal(catalogo["atualizacao"], datatype=XSD.date)))
    for fonte in catalogo["fontes"]:
        graf.add((conjunto, DCTERMS.source, texto(fonte)))
    for url in catalogo.get("fontesInstitucionais", []):
        graf.add((conjunto, RDFS.seeAlso, URIRef(url)))
    graf.add((conjunto, DCAT.distribution, distribuicao))
    graf.add((distribuicao, RDF.type, DCAT.Distribution))
    graf.add((distribuicao, DCAT.downloadURL, documento))
    graf.add((distribuicao, DCAT.mediaType, URIRef("https://www.iana.org/assignments/media-types/text/turtle")))
    graf.add((distribuicao, DCTERMS.license, LICENSE))
    graf.add((distribuicao, DCTERMS.conformsTo, ontologia))
    graf.add((ids["esquema-areas"], RDF.type, SKOS.ConceptScheme))
    graf.add((ids["esquema-areas"], SKOS.prefLabel, texto("Áreas do diretório acadêmico")))

    termos = catalogo.get("termosInstitucionais", {})
    if termos:
        esquema = ids["esquema-termos-institucionais"]
        graf.add((esquema, RDF.type, SKOS.ConceptScheme))
        graf.add((esquema, SKOS.prefLabel, texto("Termos institucionais do diretório")))
        for chave, termo in termos.items():
            conceito = ids[f"termo/{chave}"]
            graf.add((conceito, RDF.type, SKOS.Concept))
            graf.add((conceito, SKOS.inScheme, esquema))
            graf.add((conceito, SKOS.prefLabel, texto(termo["nome"])))
            for variante in termo.get("variantes", []):
                graf.add((conceito, SKOS.altLabel, texto(variante)))
            if "termoPai" in termo:
                pai = termo["termoPai"]
                graf.add((conceito, SKOS.broader, ids[f"termo/{pai}"]))
            else:
                graf.add((esquema, SKOS.hasTopConcept, conceito))

    for chave, entidade in catalogo["entidades"].items():
        sujeito = ids[chave]
        tipo = entidade["tipo"]
        graf.add((sujeito, RDF.type, ex[tipo]))
        if tipo == "Projeto" and entidade.get("pesquisa") is True:
            graf.add((sujeito, RDF.type, ex.ProjetoPesquisa))
        graf.add((sujeito, RDFS.label, texto(entidade["nome"])))
        if "descricao" in entidade:
            graf.add((sujeito, DCTERMS.description, texto(entidade["descricao"])))
        if "superior" in entidade:
            predicado_org = ORG.unitOf if tipo == "UnidadeAcademica" else ORG.subOrganizationOf
            graf.add((sujeito, predicado_org, ids[entidade["superior"]]))
        if "mesmoComo" in entidade:
            graf.add((sujeito, OWL.sameAs, URIRef(entidade["mesmoComo"])))
        if tipo == "Curso":
            graf.add((sujeito, ex.unidadeDoCurso, ids[entidade["unidade"]]))
        if tipo == "Area":
            graf.add((sujeito, RDF.type, SKOS.Concept))
            graf.add((sujeito, SKOS.prefLabel, texto(entidade["nome"])))
            graf.add((sujeito, SKOS.inScheme, ids["esquema-areas"]))
            graf.add((ids["esquema-areas"], SKOS.hasTopConcept, sujeito))
            if "referencia" in entidade:
                graf.add((sujeito, RDFS.seeAlso, URIRef(entidade["referencia"])))
        if tipo in PRODUCTIONS:
            graf.add((sujeito, DCTERMS.title, texto(entidade["nome"])))
            graf.add((sujeito, DCTERMS.issued, ano(entidade["ano"])))
            for autor in entidade["autores"]:
                graf.add((sujeito, ex.autor, ids[autor]))

    for chave, perfil in catalogo["perfis"].items():
        sujeito = ids[chave]
        docente = perfil["tipo"] == "Docente"
        pagina = URIRef(base + f"perfis/{chave}/")
        graf.add((sujeito, RDF.type, ex[perfil["tipo"]]))
        graf.add((sujeito, FOAF.name, texto(perfil["nome"])))
        graf.add((sujeito, DCTERMS.description, texto(perfil["descricao"])))
        graf.add((sujeito, FOAF.page, pagina))
        graf.add((pagina, RDF.type, FOAF.Document))
        graf.add((pagina, FOAF.primaryTopic, sujeito))
        for campo in ("instituicao", "unidade"):
            graf.add((sujeito, ex[campo], ids[perfil[campo]]))
        if docente:
            graf.add((sujeito, ex.departamento, ids[perfil["departamento"]]))
            graf.add((sujeito, ex.cargo, texto(perfil["cargo"])))
        else:
            graf.add((sujeito, ex.cursa, ids[perfil["curso"]]))
            graf.add((sujeito, ex.ingresso, ano(perfil["ingresso"])))
        predicados = {"areas": ex.area, "disciplinas": ex.leciona if docente else ex.estuda,
                      "projetos": ex.participaProjeto, "grupos": ex.participaGrupo}
        for campo, predicado in predicados.items():
            for referencia in perfil.get(campo, []):
                graf.add((sujeito, predicado, ids[referencia]))
        if "termoVinculo" in perfil:
            termo = perfil["termoVinculo"]
            graf.add((sujeito, ex.termoVinculo, ids[f"termo/{termo}"]))
        for projeto, papel in perfil.get("papeisProjeto", {}).items():
            participacao = ids[f"participacao/{chave}/{projeto}"]
            graf.add((sujeito, ex.possuiParticipacao, participacao))
            graf.add((participacao, RDF.type, ex.ParticipacaoProjeto))
            graf.add((participacao, ex.noProjeto, ids[projeto]))
            graf.add((participacao, ex.papelNoProjeto, ids[f"termo/{papel}"]))
        for formacao in perfil.get("formacoes", []):
            no = BNode()
            graf.add((sujeito, ex.formacao, no))
            graf.add((no, RDF.type, ex.Formacao))
            graf.add((no, RDFS.label, texto(formacao["titulo"])))
            graf.add((no, ex.instituicaoFormadora, ids[formacao["instituicao"]]))
            if "ano" in formacao:
                graf.add((no, ex.anoConclusao, ano(formacao["ano"])))
        for atividade in perfil.get("atividades", []):
            graf.add((sujeito, ex.atividade, texto(atividade)))
        for link in perfil.get("links", []):
            graf.add((sujeito, FOAF.page, URIRef(link["url"])))
    return graf


def gerar_jsonld(chave, perfil, entidades, termos, producoes, base):
    docente = perfil["tipo"] == "Docente"
    dados_uri = base + "ontologia/dados.ttl#"
    contexto = {
        "ex": base + "ontologia/ontologia.owl#",
        "id": dados_uri,
        "foaf": str(FOAF),
        "dcterms": str(DCTERMS),
        "rdfs": str(RDFS),
        "skos": str(SKOS),
        "xsd": str(XSD),
        "@language": "pt-BR",
    }
    paginas = [{"@id": base + f"perfis/{chave}/"}] + [{"@id": link["url"]} for link in perfil.get("links", [])]
    doc = {
        "@context": contexto,
        "@id": f"id:{chave}",
        "@type": f"ex:{perfil['tipo']}",
        "foaf:name": perfil["nome"],
        "dcterms:description": perfil["descricao"],
        "foaf:page": paginas[0] if len(paginas) == 1 else paginas,
        "ex:instituicao": {"@id": f"id:{perfil['instituicao']}"},
        "ex:unidade": {"@id": f"id:{perfil['unidade']}"},
    }
    if docente:
        doc["ex:departamento"] = {"@id": f"id:{perfil['departamento']}"}
        doc["ex:cargo"] = perfil["cargo"]
    else:
        doc["ex:cursa"] = {"@id": f"id:{perfil['curso']}"}
        doc["ex:ingresso"] = {"@value": str(perfil["ingresso"]), "@type": "xsd:gYear"}
    if "termoVinculo" in perfil:
        termo = perfil["termoVinculo"]
        doc["ex:termoVinculo"] = {"@id": f"id:termo/{termo}", "skos:prefLabel": termos[termo]["nome"]}
    for campo, pred in [("areas", "ex:area"), ("disciplinas", "ex:leciona" if docente else "ex:estuda"),
                        ("projetos", "ex:participaProjeto"), ("grupos", "ex:participaGrupo")]:
        refs = perfil.get(campo, [])
        if refs:
            doc[pred] = [{"@id": f"id:{ref}", "rdfs:label": entidades[ref]["nome"]} for ref in refs]
    papeis = perfil.get("papeisProjeto", {})
    if papeis:
        doc["ex:possuiParticipacao"] = [
            {
                "@id": f"id:participacao/{chave}/{projeto}",
                "@type": "ex:ParticipacaoProjeto",
                "ex:noProjeto": {"@id": f"id:{projeto}"},
                "ex:papelNoProjeto": {"@id": f"id:termo/{papel}", "skos:prefLabel": termos[papel]["nome"]},
            }
            for projeto, papel in papeis.items()
        ]
    if perfil.get("formacoes"):
        doc["ex:formacao"] = [
            {
                "@type": "ex:Formacao",
                "rdfs:label": f["titulo"],
                "ex:instituicaoFormadora": {"@id": f"id:{f['instituicao']}"},
                **({"ex:anoConclusao": {"@value": str(f["ano"]), "@type": "xsd:gYear"}} if "ano" in f else {}),
            }
            for f in perfil["formacoes"]
        ]
    if perfil.get("atividades"):
        doc["ex:atividade"] = perfil["atividades"]
    if producoes:
        doc["@reverse"] = {
            "ex:autor": [
                {
                    "@id": f"id:{item['chave']}",
                    "@type": f"ex:{item['tipo']}",
                    "dcterms:title": item["nome"],
                    "dcterms:issued": {"@value": str(item["ano"]), "@type": "xsd:gYear"},
                }
                for item in producoes
            ]
        }
    return json.dumps(doc, ensure_ascii=False, indent=2).replace("</", "<\\/")


def gerar_html(catalogo, pasta, base):
    env = Environment(loader=FileSystemLoader(SOURCE / "templates"), undefined=StrictUndefined,
                      autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)
    entidades, perfis = catalogo["entidades"], catalogo["perfis"]
    termos = catalogo.get("termosInstitucionais", {})
    (pasta / "index.html").write_text(env.get_template("index.html").render(
        base=base, perfis=perfis, entidades=entidades, raiz="./"), encoding="utf-8")
    template = env.get_template("perfil.html")
    for chave, perfil in perfis.items():
        destino = pasta / "perfis" / chave
        destino.mkdir(parents=True, exist_ok=True)
        producoes = sorted(
            ({"chave": k, **e} for k, e in entidades.items() if chave in e.get("autores", [])),
            key=lambda e: (-e["ano"], e["nome"]),
        )
        uri = base + f"ontologia/dados.ttl#{chave}"
        iniciais = perfil["nome"].split()
        jsonld = gerar_jsonld(chave, perfil, entidades, termos, producoes, base)
        (destino / "index.html").write_text(template.render(
            base=base, raiz="../../", chave=chave, perfil=perfil, entidades=entidades, perfis=perfis,
            termos=termos, producoes=producoes, uri=uri, jsonld=jsonld,
            iniciais=iniciais[0][0] + iniciais[-1][0]), encoding="utf-8")

    template = env.get_template("dados.html")
    (pasta / "ontologia" / "index.html").write_text(template.render(
        raiz="../", catalogo=catalogo, licenca=str(LICENSE)), encoding="utf-8")


def executar_consultas(grafo, pasta, base):
    consultas = pasta / "consultas"
    resultados = consultas / "resultados"
    resultados.mkdir(parents=True, exist_ok=True)
    print(f"RDFLib {__version__} | {len(grafo)} triplas de dados")
    for origem in sorted((ROOT / "consultas").glob("consulta*.rq")):
        consulta = f"BASE <{base}ontologia/>\n" + origem.read_text(encoding="utf-8")
        (consultas / origem.name).write_text(consulta, encoding="utf-8")
        resultado = grafo.query(consulta)
        resultado.serialize(destination=str(resultados / f"{origem.stem}.csv"), format="csv")
        print(f"{origem.name}: {len(resultado)} linhas")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://localhost:8000/", help="URL raiz do site, incluindo o subdiretório")
    parser.add_argument("--saida", type=Path, default=ROOT / "docs", help="Diretório de saída")
    args = parser.parse_args()
    partes = urlsplit(args.base)
    if partes.scheme not in {"http", "https"} or not partes.hostname or partes.query or partes.fragment:
        parser.error("--base deve ser uma URL HTTP(S) sem consulta ou fragmento")
    base = args.base.rstrip("/") + "/"

    catalogo = json.loads((ROOT / "exemplos/perfis/catalogo.json").read_text(encoding="utf-8"))
    validar(catalogo)
    pasta = args.saida
    rdf = pasta / "ontologia"
    rdf.mkdir(parents=True, exist_ok=True)
    esquema = Graph().parse(ROOT / "ontologia/modelo.ttl", format="turtle", publicID=base + "ontologia/")
    esquema.serialize(rdf / "ontologia.owl", format="xml")
    esquema.serialize(rdf / "ontologia.ttl", format="turtle")
    gerar_grafo(catalogo, base).serialize(rdf / "dados.ttl", format="turtle")
    grafo_publicado = Graph().parse(rdf / "dados.ttl", format="turtle")
    gerar_html(catalogo, pasta, base)
    executar_consultas(grafo_publicado, pasta, base)
    copyfile(SOURCE / "estilos.css", pasta / "estilos.css")
    (pasta / ".nojekyll").touch()


if __name__ == "__main__":
    main()
