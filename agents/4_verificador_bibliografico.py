#!/usr/bin/env python3
"""
NOOSFERA v0.3.1 — Agente 4: Asistente Bibliográfico y Generador de Tarjetas Locales
Comprueba identidad bibliográfica (título, revista, año) vía Crossref/PubMed/arXiv
SIN copiar resúmenes de terceros con derechos de autor al repositorio público.
Genera una hoja de trabajo local en private/tarjetas_verificacion.md (en .gitignore).
Licencia de código: MIT — Robert Muñoz │ AD&D 4D
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
import httpx

def check_crossref(client: httpx.Client, doi: str) -> str:
    try:
        r = client.get(f"https://api.crossref.org/works/{doi}", timeout=20.0)
        if r.status_code != 200:
            return f"Crossref HTTP {r.status_code}"
        msg = r.json().get("message", {})
        title = (msg.get("title") or ["Sin título"])[0]
        container = (msg.get("container-title") or ["Sin revista"])[0]
        return f"Crossref OK: {title} ({container})"
    except Exception as exc:
        return f"Crossref error: {exc}"

def check_pubmed_meta(client: httpx.Client, pmid: str) -> str:
    try:
        r = client.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
            params={"db": "pubmed", "id": pmid, "retmode": "json"},
            timeout=20.0,
        )
        if r.status_code != 200:
            return f"PubMed HTTP {r.status_code}"
        doc = r.json().get("result", {}).get(str(pmid), {})
        return f"PubMed OK: {doc.get('title', 'Sin título')} ({doc.get('fulljournalname', 's/r')}, {doc.get('pubdate', 's/f')})"
    except Exception as exc:
        return f"PubMed error: {exc}"

def main() -> None:
    edicion = json.loads(Path("public/data/edicion_00.json").read_text(encoding="utf-8"))
    fuentes = {f["id"]: f for f in edicion["fuentes_primarias"]}
    headers = {"User-Agent": "NOOSFERA-BiblioCheck/0.3.1 (mailto:direccion@add4d.org)"}

    biblio_status = {}
    with httpx.Client(headers=headers, follow_redirects=True) as client:
        for fid, f in fuentes.items():
            notas = []
            if f.get("doi"):
                notas.append(check_crossref(client, f["doi"]))
            if f.get("pmid"):
                notas.append(check_pubmed_meta(client, f["pmid"]))
            if not notas:
                notas.append(f"Enlace directo (sin DOI/PMID en registro): {f['url_primaria']}")
            biblio_status[fid] = " | ".join(notas)

    lineas = [
        "# Hoja Local de Verificación Humana — NOOSFERA Nº 0 (v0.3.1)",
        "",
        "> Archivo local (en `.gitignore`). Abre cada enlace primario, localiza el pasaje exacto en el PDF/HTML y cronometra los minutos reales antes de actualizar `public/data/edicion_00.json`.",
        "",
    ]

    idx = 0
    for capa_nombre, bloques in [
        ("Capa 1 · Tribuna Abierta", edicion["capas"]["tribuna_abierta"]),
        ("Capa 2 · Análisis de Vanguardia", edicion["capas"]["analisis_vanguardia"]),
    ]:
        for bloque in bloques:
            for af in bloque["afirmaciones"]:
                idx += 1
                vh = af["verificacion_humana"]
                lineas.append(f"## Tarjeta {idx} — {capa_nombre} [{af['label']} | confianza: {af['confidence']}]")
                lineas.append(f"- **Afirmación:** {af['claim']}")
                lineas.append(f"- **Estado humano:** {'VERIFICADO' if vh['verificado'] else 'PENDIENTE'}")
                if vh.get("localizacion_exacta"):
                    lineas.append(f"- **Localización preliminar:** {vh['localizacion_exacta']}")
                lineas.append("- **Fuentes a abrir y comprobar:**")
                for s in af["sources"]:
                    fid = s["fuente_id"]
                    lineas.append(f"  - `{fid}` ({s['relation']}): {s['url']} — *{biblio_status.get(fid, '')}*")
                lineas.append("- **Registro humano:** Revisor: `___` | Fecha UTC: `___` | Minutos: `___` | Página/Sección: `___`")
                lineas.append("")

    salida = Path("private/tarjetas_verificacion.md")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"[✓] Generadas {idx} tarjetas locales en {salida} (sin volcar abstracts de terceros).")

if __name__ == "__main__":
    main()
