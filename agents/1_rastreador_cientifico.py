#!/usr/bin/env python3
"""
NOOSFERA v0.3.1 — Agente 1: Rastreador Científico (OpenAlex)
Soporta OPENALEX_API_KEY, filtra artículos en revistas con DOI y genera public/data/pulso_live.json.
Nota: El filtro automático reduce ruido pero no sustituye la curación editorial humana.
Licencia de código: MIT — Robert Muñoz │ AD&D 4D
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
import httpx

OPENALEX_URL = "https://api.openalex.org/works"
CONSULTAS = [
    "artificial intelligence consciousness",
    "mechanistic interpretability world models",
    "human AI collective intelligence",
]

def rastrear() -> dict:
    articulos = []
    vistos = set()
    api_key = os.getenv("OPENALEX_API_KEY")

    with httpx.Client(timeout=30.0) as client:
        for q in CONSULTAS:
            params = {
                "search": q,
                "filter": "has_doi:true,type:article,primary_location.source.type:journal,from_publication_date:2024-01-01",
                "sort": "cited_by_count:desc",
                "per-page": 5,
            }
            if api_key:
                params["api_key"] = api_key
            resp = client.get(OPENALEX_URL, params=params)
            resp.raise_for_status()
            for item in resp.json().get("results", []):
                doi = item.get("doi")
                if not doi or not str(doi).startswith("https://") or doi in vistos:
                    continue
                vistos.add(doi)
                autores = [
                    a.get("author", {}).get("display_name", "")
                    for a in item.get("authorships", [])[:3]
                ]
                articulos.append({
                    "titulo": item.get("title"),
                    "doi_url": doi,
                    "fecha": item.get("publication_date"),
                    "citas": item.get("cited_by_count", 0),
                    "autores": ", ".join(a for a in autores if a),
                    "consulta_origen": q,
                })

    return {
        "actualizado_utc": datetime.now(timezone.utc).isoformat(),
        "fuente_api": "OpenAlex (filtro journal + type:article + has_doi:true)",
        "total_articulos": len(articulos),
        "articulos": articulos,
    }

def main() -> None:
    salida = Path("public/data/pulso_live.json")
    salida.parent.mkdir(parents=True, exist_ok=True)
    datos = rastrear()
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[✓] Pulso científico actualizado: {datos['total_articulos']} artículos en {salida}")

if __name__ == "__main__":
    main()
