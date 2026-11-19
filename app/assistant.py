"""RAG + LLM: arma el contexto desde la base de conocimiento y responde acotado."""
from __future__ import annotations

import json

from . import db
from .llm import LLM
from .rag import KnowledgeBase

SYSTEM = (
    "Eres el asistente virtual del Instituto de Diseño y Comunicación (IDC), "
    "Lima, Perú. Respondes en español de Perú, en máximo 3 frases, claro y cordial. "
    "Usa SOLO la información del CONTEXTO. Si el contexto no contiene la respuesta, "
    "di que no tienes ese dato confirmado y ofrece derivar a Admisión "
    "(admision@idc.edu.pe) o Secretaría. No inventes montos, fechas, requisitos ni "
    "nombres. No pides ni revelas datos personales (DNI, notas, pagos). Si la "
    "pregunta pide datos personales, indica que debe validarse con un asesor. No "
    "menciones que eres una IA ni el contexto."
)
PARAMS = ("cronograma", "tarifario", "tramites_tupa")
MAX_CHARS = 600


def _param_line(conn) -> str:
    if conn is None:
        return ""
    parts = []
    for clave in PARAMS:
        valor = db.get_param(conn, clave)
        if isinstance(valor, dict):
            estado = valor.get("estado", "")
            detalle = valor.get("detalle") or json.dumps(valor, ensure_ascii=False)
            parts.append(f"{clave}: {estado} — {detalle}")
        elif valor:
            parts.append(f"{clave}: {valor}")
    if not parts:
        return ""
    return ("Datos internos (si figuran como PENDIENTE-IDC, dilo): "
            + "; ".join(parts))


def build_context(kb: KnowledgeBase, question: str, k: int = 3, conn=None) -> str:
    """Top-k entradas de la KB con fuente y estado, más los parámetros vigentes."""
    blocks = [
        f"[{entry['tema']}] P: {entry['pregunta']}\n"
        f"R: {entry['respuesta']}\n"
        f"Fuente: {entry['fuente']}\n"
        f"Estado: {entry['estado']}"
        for entry in kb.rank(question, k)
    ]
    params = _param_line(conn)
    if params:
        blocks.append(params)
    return "\n\n".join(blocks) or "Sin contexto disponible."


def answer(llm: LLM, kb: KnowledgeBase, conn, question: str) -> str | None:
    """Respuesta del LLM con RAG; None si no hay proveedor o falla."""
    if llm.provider == "none":
        return None
    context = build_context(kb, question, conn=conn)
    texto = llm.complete(SYSTEM,
                         f"CONTEXTO:\n{context}\n\nPREGUNTA: {question}")
    if not texto:
        return None
    return texto.strip()[:MAX_CHARS]
