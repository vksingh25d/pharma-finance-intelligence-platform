"""HTML building blocks for animated scenes. Every element with data-step=k is revealed at narration step k."""

from __future__ import annotations

from html import escape
from pathlib import Path

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

REPO = Path(__file__).resolve().parents[2]
CODE_LINE_PX = 36


def rv(step: int, body: str, anim: str = "fadeUp", d: float = 0.0, tag: str = "div", cls: str = "",
       style: str = "", gone: int | None = None, dim: int | None = None, t: float | None = None) -> str:
    attrs = f' data-step="{step}"'
    if gone is not None:
        attrs += f' data-gone="{gone}"'
    if dim is not None:
        attrs += f' data-dim="{dim}"'
    css = f"--a:{anim};--d:{d:.2f}s;" + (f"--t:{t}s;" if t else "") + style
    return f'<{tag}{attrs} class="{cls}" style="{css}">{body}</{tag}>'


def heading(step: int, kicker: str, text: str, size: str = "h2") -> str:
    return rv(step, f'<div class="kicker">{kicker}</div><div class="{size} grad">{text}</div>', anim="slideL")


def bullets(items: list[str], first_step: int, same_step: bool = False, size: int | None = None) -> str:
    style = f"font-size:{size}px" if size else ""
    lis = "".join(rv(first_step if same_step else first_step + i, item, anim="slideL",
                     d=(0.18 * i if same_step else 0), tag="li", style=style) for i, item in enumerate(items))
    return f'<ul class="bl">{lis}</ul>'


def card(step: int, title: str, text: str, icon: str = "", d: float = 0.0, accent: bool = False,
         anim: str = "zoomIn", style: str = "", **kw) -> str:
    ic = f'<div class="ic">{icon}</div>' if icon else ""
    return rv(step, f"{ic}<h3>{title}</h3><p>{text}</p>", anim=anim, d=d,
              cls="card accent" if accent else "card", style=style, **kw)


def snippet(rel_path: str, start: str, end: str | None = None, max_lines: int = 40) -> str:
    """Return real source lines from the repo: from the line containing `start` to the one containing `end`."""
    lines = (REPO / rel_path).read_text().splitlines()
    i = next(n for n, line in enumerate(lines) if start in line)
    j = next((n for n in range(i, len(lines)) if end and end in lines[n]), i + max_lines - 1) if end else i + max_lines - 1
    block = lines[i:j + 1]
    indent = min(len(x) - len(x.lstrip()) for x in block if x.strip())
    return "\n".join(x[indent:] for x in block)


def code(src: str, step: int, filename: str = "", lang: str = "python", highlights=(), font: int = 24,
         style: str = "", gone: int | None = None) -> str:
    """highlights: iterable of (step, first_line, last_line[, gone_step]) 1-based lines to spotlight."""
    line_px = round(font * 1.5)
    html = highlight(src, get_lexer_by_name(lang), HtmlFormatter(style="monokai", nowrap=True, noclasses=True))
    rows = html.rstrip("\n").split("\n")
    body = "".join(f'<span class="ln" style="min-height:{line_px}px">{r or " "}</span>' for r in rows)
    hls = ""
    for h in highlights:
        hs, a, b = h[:3]
        g = h[3] if len(h) > 3 else None
        hls += rv(hs, "", anim="wipeR", cls="hl", gone=g,
                  style=f"top:{18 + (a - 1) * line_px}px;height:{(b - a + 1) * line_px}px")
    bar = (f'<div class="bar"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i>'
           f'<i style="background:#27c93f"></i>&nbsp;&nbsp;{escape(filename)}</div>')
    pre = f'<pre style="font-size:{font}px;line-height:{line_px}px">{hls}{body}</pre>'
    return rv(step, bar + pre, anim="zoomIn", cls="code", style=style, gone=gone)


def terminal(text: str, step: int, title: str = "bash - pfip", font: int = 23, style: str = "",
             line_delay: float = 0.07, gone: int | None = None) -> str:
    out = []
    for i, line in enumerate(text.rstrip("\n").split("\n")):
        cls = "cmd" if line.startswith("$") else ("ok" if ("passed" in line or "saved" in line) else "")
        out.append(rv(step, escape(line) or " ", anim="fadeIn", d=0.35 + i * line_delay, t=0.25, tag="span",
                      cls=f"ln {cls}", style="display:block"))
    bar = (f'<div class="bar"><i style="background:#ff5f56"></i><i style="background:#ffbd2e"></i>'
           f'<i style="background:#27c93f"></i>&nbsp;&nbsp;{escape(title)}</div>')
    return rv(step, bar + f'<pre style="font-size:{font}px;line-height:{round(font * 1.48)}px">{"".join(out)}</pre>',
              anim="zoomIn", cls="term", style=style, gone=gone)


def table(headers: list[str], rows: list[list[str]], step: int, row_steps: list[int] | None = None,
          style: str = "") -> str:
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = ""
    for i, r in enumerate(rows):
        s = row_steps[i] if row_steps else step
        d = 0 if row_steps else 0.15 * (i + 1)
        body += rv(s, "".join(f"<td>{c}</td>" for c in r), anim="slideL", d=d, tag="tr")
    return rv(step, f'<table class="t"><tr>{head}</tr>{body}</table>', anim="fadeIn", style=style)


def image(step: int, src: Path | str, style: str = "", anim: str = "zoomIn", d: float = 0.0, **kw) -> str:
    return rv(step, f'<img src="{Path(src).as_uri() if isinstance(src, Path) else src}" style="{style}">',
              anim=anim, d=d, **kw)
