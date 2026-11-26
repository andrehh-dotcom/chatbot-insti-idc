"""Búsqueda determinista en la base de conocimiento, sin LLM."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "kb.json"
STOPWORDS = {
    "que", "como", "cual", "cuales", "donde", "cuando", "cuanto", "cuanta",
    "los", "las", "del", "por", "para", "con", "una", "unos", "unas", "hay",
    "sobre", "mas", "sus", "este", "esta", "esos", "esas", "idc", "hola",
}


def normalize(text: str) -> str:
    """Minúsculas, sin tildes y solo alfanumérico separado por espacios."""
    text = unicodedata.normalize("NFD", text or "")
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = "".join(c if c.isalnum() else " " for c in text.lower())
    return " ".join(text.split())


SINONIMOS = {
    "donde": "ubicacion", "cuanto": "costo", "cuando": "cronograma",
}


def tokens(text: str) -> list[str]:
    palabras = [SINONIMOS.get(p, p) for p in normalize(text).split()]
    return [t for t in palabras if len(t) >= 3 and t not in STOPWORDS]


class KnowledgeBase:
    def __init__(self, path: str | Path | None = None, threshold: float = 0.35,
                 entries: list[dict] | None = None):
        self.threshold = threshold
        if entries is not None:
            self.entries = entries
        else:
            self.entries = json.loads(Path(path or KB_PATH).read_text(encoding="utf-8"))

    def get(self, entry_id: str) -> dict | None:
        return next((e for e in self.entries if e["id"] == entry_id), None)

    @staticmethod
    def _score(entry: dict, wanted: set[str]) -> float:
        focus = set(tokens(f"{entry['tema']} {entry['pregunta']}"))
        body = set(tokens(entry["respuesta"]))
        hits = sum(2 if t in focus else 1 for t in wanted if t in focus or t in body)
        return hits / (2 * len(wanted))

    def rank(self, query: str, k: int = 3) -> list[dict]:
        """Mejores entradas por score, sin umbral (para armar contexto RAG)."""
        wanted = set(tokens(query))
        if not wanted:
            return []
        scored = [(self._score(e, wanted), i, e) for i, e in enumerate(self.entries)]
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [entry for score, _, entry in scored[:k] if score > 0]

    def search(self, query: str) -> tuple[str | None, float]:
        """Devuelve (respuesta, score). Score normalizado entre 0 y 1."""
        wanted = set(tokens(query))
        if not wanted:
            return None, 0.0
        best_entry, best_score = None, 0.0
        for entry in self.entries:
            score = self._score(entry, wanted)
            if score > best_score:  # estricto: los empates conservan el primer archivo
                best_entry, best_score = entry, score
        if best_entry is None or best_score < self.threshold:
            return None, best_score
        return best_entry["respuesta"], best_score
