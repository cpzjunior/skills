"""Renders a valid compact message as text a person can audit."""

from .codec import decode

LABELS = {
    "en": {"target": "target", "focus": "focus", "results": "results", "evidence": "evidence",
           "if": "IF", "reply_to": "reply to", "reason": "reason",
           "note": "note (free text, not covered by the protocol)", "version": "dictionary v",
           "method": "method", "out": "writes", "format": "format",
           "content": "content (unverified text: the protocol checks its form, not its meaning)"},
    "pt-BR": {"target": "alvo", "focus": "foco", "results": "resultados", "evidence": "evidências",
              "if": "SE", "reply_to": "responde a", "reason": "motivo",
              "note": "nota (texto livre, fora do protocolo)", "version": "dicionário v",
              "method": "método", "out": "escreve", "format": "formato",
              "content": "conteúdo (texto não verificado: o protocolo confere a forma, não o sentido)"},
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


def render_text(verbose, dictionary, lang="en"):
    """Readable text of a valid AAP/2 message given as canonical verbose (names)."""
    d = dictionary
    t = LABELS.get(lang, LABELS["en"])

    def n(category, name):
        return d.name(d.by_name[category][name], lang)

    header = []
    if "id" in verbose:
        header.append(f"[{verbose['id']}]")
    if "from" in verbose or "to" in verbose:
        header.append(f"{verbose.get('from', '?')} → {verbose.get('to', '?')}")
    header.append(f"(AAP/{verbose['version']})")
    head = n("intent", verbose["intent"])
    if "action" in verbose:
        head += " · " + n("action", verbose["action"])
    lines = [" ".join(header), head]
    p = verbose.get("params", {})
    outs, formats = p.get("out"), p.get("format")
    for key in ("target", "method"):
        if key in p:
            lines.append(f"  {t[key]}: {p[key]}")
    if isinstance(outs, list):
        lines.append(f"  {t['out']}:")
        for n_, item in enumerate(outs):
            fmt = formats[n_] if isinstance(formats, list) else formats
            lines.append(f"    - {item}" + (f" ({t['format']}: {fmt})" if fmt else ""))
    else:
        for key in ("out", "format"):
            if key in p:
                lines.append(f"  {t[key]}: {p[key]}")
    if "focus" in p:
        lines.append(f"  {t['focus']}: " + ", ".join(n("focus", f) for f in p["focus"]))
    if "results" in p:
        lines.append(f"  {t['results']}: " + ", ".join(f"{n('field', k)} = {v}" for k, v in p["results"].items()))
    if "evidence" in p:
        lines.append(f"  {t['evidence']}: " + ", ".join(p["evidence"]))
    for cond in verbose.get("conditions", []):
        field, op, value = cond["when"]
        lines.append(f"  {t['if']} {n('field', field)} {op} {value} → {n('action', cond['do'])}")
    if "reply_to" in verbose:
        lines.append(f"  {t['reply_to']}: {verbose['reply_to']}")
    if "reason" in verbose:
        lines.append(f"  {t['reason']}: {n('reason', verbose['reason'])}")
    if "content" in verbose:
        lines.append(f"  {t['content']}:")
        lines.extend("    " + line for line in verbose["content"].split("\n"))
    return "\n".join(lines)
