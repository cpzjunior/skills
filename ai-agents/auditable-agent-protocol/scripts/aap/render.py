"""Renders a valid compact message as text a person can audit."""

from .codec import decode

LABELS = {
    "en": {"target": "target", "focus": "focus", "results": "results", "evidence": "evidence",
           "if": "IF", "reply_to": "reply to", "reason": "reason",
           "note": "note (free text, not covered by the protocol)", "version": "dictionary v"},
    "pt-BR": {"target": "alvo", "focus": "foco", "results": "resultados", "evidence": "evidências",
              "if": "SE", "reply_to": "responde a", "reason": "motivo",
              "note": "nota (texto livre, fora do protocolo)", "version": "dicionário v"},
}


def render(compact, dictionary, lang="en"):
    decode(compact, dictionary)  # raises ProtocolError if invalid
    d = dictionary
    t = LABELS.get(lang, LABELS["en"])

    def n(code):
        return f"{d.name(code, lang)} ({code})"

    header = []
    if "m" in compact:
        header.append(f"[{compact['m']}]")
    if "s" in compact or "d" in compact:
        header.append(f"{compact.get('s', '?')} → {compact.get('d', '?')}")
    header.append(f"({t['version']}{compact['v']})")

    head = n(compact["i"])
    if "a" in compact:
        head += f" · {n(compact['a'])}"

    lines = [" ".join(header), head]
    p = compact.get("p", {})
    if "o" in p:
        lines.append(f"  {t['target']}: {p['o']}")
    if "f" in p:
        lines.append(f"  {t['focus']}: " + ", ".join(n(c) for c in p["f"]))
    if "q" in p:
        lines.append(f"  {t['results']}: " + ", ".join(f"{n(int(k))} = {v}" for k, v in p["q"].items()))
    if "e" in p:
        lines.append(f"  {t['evidence']}: " + ", ".join(p["e"]))
    for cond in compact.get("c", []):
        field, op, value = cond["w"]
        lines.append(f"  {t['if']} {n(field)} {op} {value} → {n(cond['a'])}")
    if "r" in compact:
        lines.append(f"  {t['reply_to']}: {compact['r']}")
    if "k" in compact:
        lines.append(f"  {t['reason']}: {n(compact['k'])}")
    if "x" in compact:
        lines.append(f"  {t['note']}: {compact['x']}")
    return "\n".join(lines)
