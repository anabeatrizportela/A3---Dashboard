"""Valida todos os .json de um projeto PBIP contra o $schema que cada um declara."""
import json, os, sys, hashlib, urllib.request, pathlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "pylib"))
import jsonschema
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

CACHE = pathlib.Path(__file__).parent / "schemas" / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
PREFIX = "https://developer.microsoft.com/json-schemas/"
RAW = "https://raw.githubusercontent.com/microsoft/json-schemas/main/"


def baixar(uri: str):
    uri = uri.split("#")[0]
    arq = CACHE / (hashlib.sha1(uri.encode()).hexdigest() + ".json")
    if not arq.exists():
        url = uri.replace(PREFIX, RAW) if uri.startswith(PREFIX) else uri
        with urllib.request.urlopen(url) as r:
            arq.write_bytes(r.read())
    return json.loads(arq.read_text(encoding="utf-8"))


def retrieve(uri):
    return Resource.from_contents(baixar(uri), default_specification=DRAFT7)


registry = Registry(retrieve=retrieve)
raiz = pathlib.Path(sys.argv[1])
erros = 0
for f in sorted(raiz.rglob("*.json")):
    if ".pbi" in f.parts:
        continue
    doc = json.loads(f.read_text(encoding="utf-8"))
    sch = doc.get("$schema")
    if not sch:
        continue
    schema = baixar(sch)
    cls = jsonschema.validators.validator_for(schema)
    v = cls(schema, registry=registry)
    probs = sorted(v.iter_errors(doc), key=lambda e: list(e.path))
    if probs:
        erros += len(probs)
        print(f"FALHOU {f.relative_to(raiz)}")
        for e in probs[:8]:
            print("   ", "/".join(map(str, e.absolute_path)), "->", e.message[:300])
print("arquivos com erro:", erros == 0 and "nenhum" or erros)
