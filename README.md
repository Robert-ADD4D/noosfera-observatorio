# NOOSFERA v0.3.1 — Paquete Unificado Piloto Nº 0

Observatorio en español de verificación afirmación por afirmación sobre lo que las IAs dicen de sí mismas, con expedientes reproducibles y correcciones públicas.

- **Código:** Licencia **MIT** (`LICENSE-CODE`) — Robert Muñoz │ AD&D 4D
- **Contenidos y datos propios:** Licencia **CC BY 4.0** (`LICENSE-CONTENT-DATA`) — Robert Muñoz │ AD&D 4D *(excluye obras y resúmenes de terceros citados)*

## Esquema v0.3.1 — Los 10 campos obligatorios por afirmación
| # | Campo | Tipo | Propósito |
| :--- | :--- | :--- | :--- |
| 1 | `claim` | `string` | Afirmación verificable |
| 2 | `label` | `enum` (5) | Etiqueta epistémica operativa |
| 3 | `evidence` | `string` | Síntesis de respaldo empírico o técnico |
| 4 | `sources` | `array` | Lista de `{fuente_id, url, relation: apoya|critica}` |
| 5 | `confidence` | `enum` | `alta`, `media` o `baja` (con reglas frente a `label`) |
| 6 | `falsification_test` | `string` | Qué observación refutaría la afirmación |
| 7 | `counterargument` | `string` | Objeción principal más sólida |
| 8 | `limits` | `string` | Restricciones de muestra, versión o alcance |
| 9 | `model_inference_note` | `string` | Separación explícita entre evidencia externa e inferencia del modelo |
| 10 | `verificacion_humana` | `object` | `{verificado, revisor, fecha_utc, localizacion_exacta, nota_pasaje, minutos_empleados}` |

## Arranque rápido (Semana 1 del Piloto · 0 € en APIs)
1. Revisa `docs/TARJETA_01_PILOTO.md` y confirma en el PDF de Butlin et al. (2023/2025) los pasajes localizados.
2. Ejecuta `python agents/4_verificador_bibliografico.py` para generar localmente `private/tarjetas_verificacion.md` (ruta en `.gitignore`).
3. Copia `templates/piloto_privado_PLANTILLA.md` a `private/piloto_seguimiento.md` para gestionar los 10 contactos de prensa y las 3 métricas Go/No-Go cumpliendo el RGPD.
4. Valida antes de cada commit:
   ```bash
   python -m unittest discover -s tests -v
   python agents/3_auditor_epistemico.py
   ```
5. En GitHub, fija las *Actions* externas a su SHA de commit exacto antes de activar protección de rama en `main`.
