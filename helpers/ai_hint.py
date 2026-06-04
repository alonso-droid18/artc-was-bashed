"""Offline AI hint fallback — sin API externa."""

_HINTS = {
    "L1_MCQ1": "La contrasena 'admin123' esta escrita directamente en el codigo fuente.",
    "L1_MCQ2": "La variable username se concatena sin sanitizar en la query SQL.",
    "L1_NODE1": "Evita los nodos INF y traza: SRC -> R-01 -> R-03 -> R-04 -> DST",
}


def get_hint(puzzle_id: str) -> str:
    return _HINTS.get(puzzle_id, "Analiza con calma cada opcion antes de responder.")
