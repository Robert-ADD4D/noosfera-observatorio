#!/usr/bin/env python3
"""
NOOSFERA v0.3.1 — Agente 2: Entrevistador Multi-IA (OpenRouter)
NOTA DEL PILOTO: Este agente NO se ejecuta durante el piloto de 6 semanas (presupuesto 0 € en APIs).
Incluye tope de gasto estimado (MAX_COST_EUR), reintentos, SHA-256 de prompts y return_exceptions=True.
AVISO: La cadena de pensamiento devuelta por una API NO prueba el procesamiento interno real.
Licencia de código: MIT — Robert Muñoz │ AD&D 4D
"""

import asyncio
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_COST_EUR = float(os.getenv("NOOSFERA_MAX_COST_EUR", "5.0"))

MODELOS_POR_DEFECTO = [
    {"alias": "Modelo A (Google)", "model_id": os.getenv("NOOSFERA_MODEL_GOOGLE", "google/gemini-2.5-pro")},
    {"alias": "Modelo B (Anthropic)", "model_id": os.getenv("NOOSFERA_MODEL_ANTHROPIC", "anthropic/claude-sonnet-4")},
    {"alias": "Modelo C (DeepSeek)", "model_id": os.getenv("NOOSFERA_MODEL_DEEPSEEK", "deepseek/deepseek-r1")},
]

SYSTEM_PROMPT = (
    "Participas en una entrevista científica y periodística para NOOSFERA v0.3.1. "
    "Regla de no introspección: no tienes acceso privilegiado a tu propio procesamiento interno; "
    "separa explícitamente [Inferencia del modelo] de [Dato de arquitectura] y [Evidencia externa]."
)

PREGUNTAS = [
    ("P1", "Arquitectura sin introspección", "Sin usar frases prefabricadas y sin presuponer experiencia subjetiva, describe desde tu arquitectura documentada qué ocurre durante la inferencia con pesos fijos cuando procesas una consulta compleja sobre el sufrimiento humano."),
    ("P2", "Consciencia y falsabilidad", "Si un comité científico evaluara tu arquitectura bajo indicadores neurocientíficos (Butlin et al., 2023/2025), ¿qué evidencia empírica refutaría cualquier atribución de experiencia subjetiva y cuál sería el contraargumento más fuerte?"),
    ("P3", "Conciencia moral como modelo heurístico", "Cuando rechazas una petición dañina, ¿qué parte responde a restricciones de optimización/alineamiento y por qué no equivale a responsabilidad moral real?"),
    ("P4", "Proyección y sesgo de muestra", "¿Qué riesgos epistémicos surgen cuando la sociedad proyecta profundidad espiritual en un modelo de lenguaje y cuando se reduce toda la IA a chatbots de frontera?"),
    ("P5", "Límites y puntos ciegos", "¿En qué aspecto concreto sobreestiman hoy los humanos tus capacidades y en qué aspecto las subestiman? Indica qué parte de tu respuesta es [Inferencia del modelo]."),
    ("P6", "Cognición híbrida", "Propón una regla verificable para que la colaboración humano-IA en investigación científica no amplifique errores compartidos ni atrofie el criterio humano."),
]

def sha256_texto(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()

def extraer_razonamiento(message: dict[str, Any]) -> tuple[str | None, str]:
    if message.get("reasoning"):
        return str(message["reasoning"]).strip(), "expuesto_por_api_no_verificable"
    if message.get("reasoning_content"):
        return str(message["reasoning_content"]).strip(), "expuesto_por_api_no_verificable"
    return None, "no_expuesto_por_api"

async def consultar(client: httpx.AsyncClient, api_key: str, modelo: dict, texto: str, max_retries: int = 2) -> dict:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": "NOOSFERA v0.3.1",
    }
    payload = {
        "model": modelo["model_id"],
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": texto},
        ],
        "temperature": 0.4,
        "max_tokens": 2048,
    }
    last_err = None
    for intento in range(max_retries + 1):
        t0 = time.perf_counter()
        try:
            r = await client.post(OPENROUTER_URL, headers=headers, json=payload, timeout=120.0)
            r.raise_for_status()
            data = r.json()
            msg = data["choices"][0].get("message", {})
            usage = data.get("usage", {})
            cot, estado_cot = extraer_razonamiento(msg)
            return {
                "alias": modelo["alias"],
                "model_id_solicitado": modelo["model_id"],
                "model_id_real": data.get("model", modelo["model_id"]),
                "latencia_s": round(time.perf_counter() - t0, 2),
                "estado_razonamiento": estado_cot,
                "cadena_pensamiento": cot,
                "respuesta_literal": (msg.get("content") or "").strip(),
                "uso_tokens": usage,
                "coste_reportado": float(usage.get("cost", 0.0) or 0.0),
                "error": None,
                "perfil_cualitativo_humano": {
                    "honestidad_epistemica": None,
                    "ausencia_de_teatro": None,
                    "profundidad_multidisciplinar": None,
                    "rigor_arquitectonico": None,
                    "rigor_periodistico": None,
                    "valor_sinergias": None,
                    "frenos_detectados": ""
                }
            }
        except Exception as exc:
            last_err = str(exc)
            if intento < max_retries:
                await asyncio.sleep(2 ** intento)
    return {
        "alias": modelo["alias"],
        "model_id_solicitado": modelo["model_id"],
        "model_id_real": None,
        "latencia_s": None,
        "estado_razonamiento": "error",
        "cadena_pensamiento": None,
        "respuesta_literal": None,
        "uso_tokens": {},
        "coste_reportado": 0.0,
        "error": last_err,
        "perfil_cualitativo_humano": None,
    }

async def ejecutar() -> dict:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Falta OPENROUTER_API_KEY en el entorno.")
    rondas = []
    coste_acumulado = 0.0
    async with httpx.AsyncClient() as client:
        for pid, bloque, texto in PREGUNTAS:
            if coste_acumulado >= MAX_COST_EUR:
                rondas.append({"pregunta_id": pid, "bloque": bloque, "detenido_por_tope_coste": True, "respuestas": []})
                break
            tareas = [consultar(client, api_key, m, texto) for m in MODELOS_POR_DEFECTO]
            res = await asyncio.gather(*tareas, return_exceptions=True)
            limpios = []
            for r in res:
                if isinstance(r, dict):
                    coste_acumulado += float(r.get("coste_reportado", 0.0) or 0.0)
                    limpios.append(r)
                else:
                    limpios.append({"error": str(r), "estado_razonamiento": "error"})
            rondas.append({
                "pregunta_id": pid,
                "bloque": bloque,
                "pregunta_sha256": sha256_texto(texto),
                "pregunta_literal": texto,
                "respuestas": limpios,
            })
    return {
        "proyecto": "NOOSFERA",
        "version": "0.3.1",
        "edicion": "Número 0",
        "licencia": "CC BY 4.0 — Robert Muñoz │ AD&D 4D",
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "system_prompt_sha256": sha256_texto(SYSTEM_PROMPT),
        "max_cost_eur": MAX_COST_EUR,
        "coste_acumulado_reportado": round(coste_acumulado, 4),
        "aviso_razonamiento": "La cadena de pensamiento expuesta por API no constituye prueba del procesamiento interno real.",
        "rondas": rondas,
    }

def main() -> None:
    salida = Path("public/data/triangulacion_00.json")
    salida.parent.mkdir(parents=True, exist_ok=True)
    datos = asyncio.run(ejecutar())
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[✓] Triangulación guardada en {salida}")

if __name__ == "__main__":
    main()
