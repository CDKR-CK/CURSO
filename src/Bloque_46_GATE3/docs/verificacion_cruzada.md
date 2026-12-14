# Verificación cruzada del despliegue
Revisor: CK (autoverificación: no hubo un compañero disponible; se siguió el README con los verificadores automáticos)
Repositorio revisado: CURSO, carpeta src/Bloque_46_GATE3 (Gate 3)
Fecha: 2026-12-14
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - `python probar_en_frio.py` en un clon temporal con la carpeta confirmada: 5 de 5 pasos (108 archivos, instalación con requirements-dev.txt, 165 pruebas, arranque y consulta con [doc2]).
- VC-2 (configuración documentada): PASA - las 4 variables de `.env.example` (GEMINI_API_KEY como secreto; MODELO, GEMINI_MODELO y ENTORNO como configuración) están explicadas en la sección Configuración del README; `python verificar_readme.py` cumple README-2.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build --wait` dejó la API y la interfaz arriba en el primer intento.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró api e interfaz en healthy; /salud respondió "modelo_activo": "real" y la interfaz respondió con Gemini citando [doc2].
- VC-5 (comportamiento verificable): PASA - `python verificar_stack.py` cumplió 7 de 7 (15 de 15 casos) y `python verificar_ejecucion.py` 5 de 5 (14 de 14 escenarios, dos corridas iguales).
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py` cumplió 5 de 5 y `docker compose down` no dejó contenedores (STK-7).

## Hallazgos
- Hallazgo 1 (VC-1): la verificación no la hizo otra persona, así que no detecta lo que el autor da por sabido.
  Decisión: rechazado - no habrá un compañero que revise el proyecto; se acepta la autoverificación porque probar_en_frio.py sigue el README en un clon limpio, sin la ayuda del autor, y cumple 5 de 5.
