# Plan Piloto de Validación (6 Semanas · Presupuesto 0 € en APIs)

## Regla de presupuesto y alcance
- **Coste financiero del piloto:** **0 €** (GitHub + Cloudflare Pages en capa gratuita; el Agente 2 de OpenRouter **no se ejecuta** durante el piloto).
- **Coste real a medir:** Horas humanas de verificación de pasajes y edición. No se asume una duración irreal (como 15 minutos): cada tarjeta registra los minutos reales invertidos.
- **Sin Agentes 5 ni 6:** Para 10 contactos y 3 métricas bastan la hoja privada (`templates/piloto_privado_PLANTILLA.md` copiada en `private/`) y una revisión semanal de 10 minutos.

## Calendario realista (inicio: 2.ª semana de enero de 2027)
- **Semana 1:** Verificar manualmente las 9 afirmaciones de `edicion_00.json` abriendo las fuentes primarias, anotando página/sección y cronometrando las horas reales.
- **Semana 2:** Aplicar correcciones, cambiar `estado` a `verificado_publicable` (solo cuando 9/9 estén firmadas) y congelar/publicar la edición Nº 0 en Cloudflare Pages.
- **Semanas 3–4:** Contactar de forma personal y sobria a 10 periodistas que cubren IA en español (gestión 100 % privada cumpliendo RGPD).
- **Semanas 5–6:** Recoger feedback, registrar y corregir cualquier error señalado desde fuera y evaluar el dictamen Go/No-Go.

## Criterios cuantitativos Go/No-Go (fijados antes de publicar)
Para pasar a fase de búsqueda de financiación (priorizando monográfico patrocinado con contrato de independencia editorial):
1. **Usos o citas independientes:** >= 3 periodistas, medios o investigadores **independientes** citan, enlazan o utilizan el expediente.
2. **Demanda institucional verificable:** >= 1 **solicitud formal por escrito** (email institucional o carta) de una universidad, cátedra o medio proponiendo colaboración o patrocinio.
3. **Ciclo de corrección real:** >= 1 persona ajena al proyecto detecta un error o mejora, se corrige públicamente en Git y esa persona confirma o vuelve a interactuar.

Si al cierre de la Semana 6 no se alcanza el umbral acordado, NOOSFERA se archiva limpiamente como método abierto reproducible sin haber comprometido dinero propio.
