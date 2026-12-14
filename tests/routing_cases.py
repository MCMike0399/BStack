"""Bilingual contrasts. Each split has separate domains and request phrasings."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RouteCase:
    request: str
    allowed: tuple[str, ...]


# Keep the context fixed while changing the requested deliverable.
DEVELOPMENT = (
    ("desktop updater", "actualizador de escritorio"),
    ("room size selector", "selector de tamaño de sala"),
    ("order editor", "editor de pedidos"),
    ("report exporter", "exportador de informes"),
    ("session scheduler", "programador de sesiones"),
    ("release checker", "verificador de versiones"),
)
HOLDOUT = (
    ("catalog importer", "importador de catálogos"),
    ("invoice renderer", "generador de facturas"),
    ("offline map cache", "caché de mapas sin conexión"),
    ("notification relay", "servicio de notificaciones"),
)

# English and Spanish are authored independently. A slash marks multiple defensible routes.
DIRECT = (
    ("handoff", "Pause work on the {x} and leave a checkpoint for tomorrow.",
     "Deja el trabajo del {x} listo para que otra sesión lo retome mañana."),
    ("investigation", "Why does the {x} process the same item twice? Just explain.",
     "¿Por qué el {x} procesa el mismo elemento dos veces? Solo quiero la explicación."),
    ("verification", "Does the {x} pass the retry check? Use the run log and give a verdict.",
     "Comprueba con el registro si el {x} pasó la prueba de reintento. Dame el veredicto."),
    ("review", "Inspect the proposed {x} patch for regressions. Findings only.",
     "Evalúa el parche propuesto del {x} y señala riesgos concretos. No edites nada."),
    ("bug-fix", "The {x} processes an item twice on retry. Explain why, fix it and verify.",
     "El {x} duplica elementos al reintentar. Diagnostica, corrige y verifica el arreglo."),
    ("feature", "Plan a new preview mode for the {x}. Leave the code alone.",
     "Agrega una vista previa al {x} y prueba el flujo."),
    ("migration", "Write a converter for existing {x} rows from v1 to v2.",
     "Crea un script para convertir los datos existentes del {x} al formato nuevo."),
    ("performance", "Why is the {x} slower on large inputs? Measure it without edits.",
     "Mide dónde pierde tiempo el {x} con entradas grandes, sin cambiarlo."),
    ("refactor", "Split the {x} parser into smaller functions. Preserve all behavior.",
     "Separa las funciones del {x} sin alterar su comportamiento."),
    ("prototype", "Compare two {x} interfaces with a throwaway mockup.",
     "Compara dos interfaces del {x} en una maqueta desechable."),
    ("guidance", "Write a skill teaching agents how to test the {x}.",
     "Escribe instrucciones en AGENTS.md para trabajar con el {x}."),
    ("recurring-mistake", "Contributors keep removing validation from the {x}. Prevent that class of change.",
     "Los agentes vuelven a eliminar validaciones del {x}. Evita que puedan repetirlo."),
    ("verification/investigation", "Look at the {x} log. Did recovery work? What happened?",
     "Mira el registro del {x}. ¿Funcionó la recuperación? ¿Qué pasó?"),
    ("review/verification", "Can the proposed {x} change ship? Check the attached patch and test results.",
     "¿Podemos publicar el cambio del {x}? Comprueba el parche y los resultados adjuntos."),
)
FOLLOW_UP = (
    ("handoff", "Continue the {x} fix using the previous session's notes. That's all I have.",
     "Retoma el arreglo del {x}. El único contexto está en las notas de la sesión anterior."),
    ("investigation", "We know the {x} failed. Trace the cause and stop there.",
     "Ya vimos que falló el {x}. Averigua la causa sin hacer cambios."),
    ("verification", "The {x} fix is in. Check the receipts against our acceptance criteria. Is it safe now?",
     "Ya aplicamos el arreglo del {x}. Decide si cumple los criterios con la evidencia disponible."),
    ("review", "Before we merge, report defects in this diff to the {x} guide.",
     "Antes de integrar, busca errores en este cambio de las instrucciones del {x}."),
    ("bug-fix", "Now implement the fix for that recurring crash in the {x}.",
     "Ahora sí, arregla el fallo recurrente del {x} en producción."),
    ("feature", "Leave the {x} alone this time. Add tests for the documented behavior only.",
     "Esta vez añade solo pruebas para el contrato actual del {x}."),
    ("migration", "Instead, outline the cutover for existing {x} data with old clients still online.",
     "Mejor diseña la transición de los registros del {x} mientras sigan activos los clientes antiguos."),
    ("performance", "Now reduce peak memory use in the {x} and quantify the difference.",
     "Ahora baja el consumo máximo de memoria del {x}. Compara con el original."),
    ("refactor", "Keep today's {x} behavior. Just simplify its internal structure.",
     "Conserva el resultado del {x} y simplifica únicamente su estructura interna."),
    ("prototype", "Try the alternative {x} flow outside the project so we can choose a design.",
     "Prueba el flujo alternativo del {x} fuera del proyecto para decidir el diseño."),
    ("guidance", "Now evaluate whether agents follow our {x} playbook in practice.",
     "Ahora evalúa si los agentes siguen en la práctica la guía del {x}."),
    ("recurring-mistake", "That is the second revert. Stop agents bypassing the {x} contract, even if it takes a new instruction.",
     "Ya revertimos dos cambios que omiten el contrato del {x}. Impide que los agentes vuelvan a hacerlo."),
    ("investigation/verification", "Still worried about the {x}. Does the trace tell us what actually ran?",
     "Sigo con dudas sobre el {x}. ¿La traza aclara qué llegó a ejecutarse?"),
    ("feature", "What would a preview for the {x} look like? Show me a design before we build it.",
     "¿Cómo sería una vista previa del {x}? Enséñame un diseño antes de implementarla."),
)


def cases(split):
    domains, prompts = {"dev": (DEVELOPMENT, DIRECT), "holdout": (HOLDOUT, FOLLOW_UP)}[split]
    return {
        f"{split}-{i:02}-{lang}-{j:02}": RouteCase(template.format(x=domain), tuple(routes.split("/")))
        for i, pair in enumerate(domains)
        for j, (routes, *translations) in enumerate(prompts)
        for lang, domain, template in zip(("en", "es"), pair, translations, strict=True)
    }
