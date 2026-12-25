#!/usr/bin/env python3
"""
NOOSFERA v0.3.1 — Agente 3: Auditor Epistémico
LIMITACIÓN ESTRUCTURAL: Valida formato, esquema de 10 campos, mínimos de fuentes por etiqueta,
coherencia label <-> confidence, consistencia de firma humana y (opcionalmente) estado HTTP.
NO verifica la veracidad científica ni que el pasaje citado respalde la afirmación.
Licencia de código: MIT — Robert Muñoz │ AD&D 4D
"""

import argparse
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator

def verificar_urls(fuentes: list[dict]) -> list[str]:
    import httpx
    errores = []
    headers = {"User-Agent": "NOOSFERA-Epistemic-Auditor/0.3.1"}
    with httpx.Client(timeout=20.0, follow_redirects=True, headers=headers) as client:
        for f in fuentes:
            url = f["url_primaria"]
            try:
                r = client.head(url)
                if r.status_code >= 400:
                    r = client.get(url)
                if r.status_code >= 400:
                    errores.append(f"HTTP {r.status_code} en fuente '{f['id']}': {url}")
            except Exception as exc:
                errores.append(f"Error de red en fuente '{f['id']}' ({url}): {exc}")
    return errores

def validar_afirmacion(af: dict, fuentes_map: dict[str, str], contexto: str) -> list[str]:
    errores = []
    label = af["label"]
    conf = af["confidence"]
    sources = af["sources"]

    # 1. Coherencia fuente_id y URL exacta
    for s in sources:
        fid = s["fuente_id"]
        if fid not in fuentes_map:
            errores.append(f"[{contexto}] Fuente huérfana: '{fid}'")
        elif s["url"] != fuentes_map[fid]:
            errores.append(f"[{contexto}] URL divergente para '{fid}': '{s['url']}' != '{fuentes_map[fid]}'")

    # 2. Mínimos de fuentes según etiqueta operativa
    apoya_ids = {s["fuente_id"] for s in sources if s["relation"] == "apoya"}
    critica_ids = {s["fuente_id"] for s in sources if s["relation"] == "critica"}

    if label == "Consenso científico":
        if len(apoya_ids) < 2:
            errores.append(f"[{contexto}] 'Consenso científico' exige >= 2 fuentes independientes con relation='apoya'.")
        if conf == "baja":
            errores.append(f"[{contexto}] 'Consenso científico' no puede tener confidence='baja'.")

    elif label == "Hipótesis en debate":
        if len(apoya_ids) < 1 or len(critica_ids) < 1:
            errores.append(f"[{contexto}] 'Hipótesis en debate' exige >= 1 fuente 'apoya' y >= 1 fuente 'critica'.")

    elif label == "Especulación filosófica":
        if conf == "alta":
            errores.append(f"[{contexto}] 'Especulación filosófica' no puede tener confidence='alta'.")

    # 3. Coherencia de verificacion_humana
    vh = af["verificacion_humana"]
    if vh["verificado"] is True:
        if not vh.get("revisor") or not str(vh["revisor"]).strip():
            errores.append(f"[{contexto}] verificacion_humana.verificado=true exige 'revisor' no vacío.")
        if not vh.get("fecha_utc") or not str(vh["fecha_utc"]).strip():
            errores.append(f"[{contexto}] verificacion_humana.verificado=true exige 'fecha_utc' no vacío.")
        if not vh.get("localizacion_exacta") or not str(vh["localizacion_exacta"]).strip():
            errores.append(f"[{contexto}] verificacion_humana.verificado=true exige 'localizacion_exacta' no vacía.")

    return errores

def auditar(ruta_edicion: Path, ruta_esquema: Path, check_urls: bool = False, strict_urls: bool = False) -> int:
    edicion = json.loads(ruta_edicion.read_text(encoding="utf-8"))
    esquema = json.loads(ruta_esquema.read_text(encoding="utf-8"))

    validador = Draft202012Validator(esquema)
    errores = sorted(validador.iter_errors(edicion), key=lambda e: list(e.path))
    if errores:
        print("[✗] BLOQUEO DE FORMATO: El archivo no cumple el esquema v0.3.1.")
        for err in errores:
            print(f"    - {list(err.path)}: {err.message}")
        return 1

    fuentes_map = {f["id"]: f["url_primaria"] for f in edicion["fuentes_primarias"]}
    incidencias = []
    total_af = 0
    verificadas = 0

    for seccion in edicion["capas"]["tribuna_abierta"]:
        for af in seccion["afirmaciones"]:
            total_af += 1
            if af["verificacion_humana"]["verificado"]:
                verificadas += 1
            incidencias.extend(validar_afirmacion(af, fuentes_map, f"Tribuna/{seccion['seccion']}"))

    for bloque in edicion["capas"]["analisis_vanguardia"]:
        for af in bloque["afirmaciones"]:
            total_af += 1
            if af["verificacion_humana"]["verificado"]:
                verificadas += 1
            incidencias.extend(validar_afirmacion(af, fuentes_map, f"Vanguardia/{bloque['disciplina']}"))

    if edicion["estado"] == "verificado_publicable" and verificadas < total_af:
        incidencias.append(
            f"Estado 'verificado_publicable' bloqueado: solo {verificadas}/{total_af} afirmaciones tienen firma humana."
        )

    if incidencias:
        print("[✗] BLOQUEO EPISTÉMICO (Reglas v0.3.1):")
        for inc in incidencias:
            print(f"    - {inc}")
        return 1

    if check_urls:
        url_errors = verificar_urls(edicion["fuentes_primarias"])
        if url_errors:
            prefijo = "[✗] BLOQUEO HTTP (--strict)" if strict_urls else "[!] AVISO HTTP (no bloqueante)"
            print(prefijo)
            for uerr in url_errors:
                print(f"    - {uerr}")
            if strict_urls:
                return 1

    print(
        f"[✓] Formato válido. Contenido NO verificado automáticamente. "
        f"Afirmaciones con firma humana: {verificadas}/{total_af} ({len(fuentes_map)} fuentes registradas)."
    )
    return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-urls", action="store_true", help="Comprobar estado HTTP de URLs (informativo por defecto)")
    parser.add_argument("--strict", action="store_true", help="Hacer que los errores HTTP bloqueen el exit code")
    args = parser.parse_args()
    sys.exit(auditar(Path("public/data/edicion_00.json"), Path("schemas/edition.schema.json"), args.check_urls, args.strict))
