"""Mechanical checks of the FYP LaTeX report against the FAST rules (rules.md IDs).

usage: python check_report.py <source dir | source.zip> [--pdf report.pdf] [--template FYPFast.zip] [--main main.tex]

Read-only. A zip is extracted to a temporary folder. Findings print as  [ID] file:line  message.
"""
import argparse, os, re, sys, tempfile, zipfile
from collections import Counter, defaultdict

STOP = {"a", "an", "the", "and", "or", "but", "nor", "of", "on", "in", "for", "at", "to", "by", "with", "vs",
        "via", "as", "from", "into", "per", "over", "than", "versus", "is"}
HEADS = ("chapter", "section", "subsection", "subsubsection")
NOTEXT_ENVS = {"table", "table*", "figure", "figure*", "tabular", "tabularx", "longtable", "itemize", "enumerate",
               "description", "equation", "equation*", "align", "align*", "lstlisting", "verbatim", "algorithm",
               "tikzpicture", "center", "minted", "thebibliography", "comment", "landscape"}
findings = defaultdict(list)
TEMPLATE_HEADINGS = set()  # headings that come verbatim from the template are never flagged for case


def add(rule, where, msg):
    findings[rule].append(f"{where}  {msg}")


# ---------------------------------------------------------------- loading
def strip_comment(line):
    return re.sub(r"(?<!\\)%.*", "", line)


def load(src, main):
    """Expand \\input/\\include from main in document order -> list of (file, lineno, text-without-comments)."""
    out, seen = [], set()

    def rec(name):
        path = os.path.join(src, name if name.endswith(".tex") else name + ".tex")
        if not os.path.exists(path) or path in seen:
            return
        seen.add(path)
        rel = os.path.relpath(path, src).replace("\\", "/")
        for i, raw in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            line = strip_comment(raw.rstrip("\r\n"))
            m = re.search(r"\\(?:input|include)\{([^}]+)\}", line)
            out.append((rel, i, line))
            if m:
                rec(m.group(1))
    rec(main)
    return out


def detex(s):
    """Rough plain text of a LaTeX fragment, for word counts."""
    s = re.sub(r"\\(cite|ref|eqref|label|autoref|cref|pageref|url|href)\*?(\[[^\]]*\])?\{[^}]*\}", " X ", s)
    s = re.sub(r"\$[^$]*\$", " X ", s)
    s = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?", " ", s)
    s = re.sub(r"[{}~\\]", " ", s)
    return s


def words(s):
    return [w for w in detex(s).split() if re.search(r"[A-Za-z0-9]", w)]


# ---------------------------------------------------------------- source checks
def check_source(lines, src):
    text_all = "\n".join(l for _, _, l in lines)
    # body = from the first \chapter after \tableofcontents to \bibliography; front = before that
    first_ch = next((n for n, (_, _, l) in enumerate(lines) if re.search(r"\\chapter\{", l)), 0)
    bib_at = next((n for n, (_, _, l) in enumerate(lines) if re.search(r"\\bibliography\{|\\begin\{thebibliography", l)),
                  len(lines))
    env_stack, para, para_start, heading_ctx = [], [], None, None

    def env_now():
        return env_stack[-1] if env_stack else None

    def in_float():
        return any(e in ("table", "table*", "figure", "figure*", "tabular", "longtable", "tabularx") for e in env_stack)

    def flush_para(before=""):
        nonlocal para, para_start
        if para and para_start and first_ch <= para_start[2] < bib_at:
            w = words(" ".join(para))
            lead = re.match(r"\\begin\{(itemize|enumerate|description|table|figure|longtable|tabular|equation|align)", before)
            if len(w) < 5:
                pass
            elif lead and len(w) < 150:
                add("P1-lead", f"{para_start[0]}:{para_start[1]}", f"{len(w)}-word lead-in to a {lead.group(1)}: \"{' '.join(w[:8])} ...\"")
            elif len(w) < 150 or len(w) > 250:
                add("P1", f"{para_start[0]}:{para_start[1]}", f"paragraph of {len(w)} words: \"{' '.join(w[:8])} ...\"")
        para, para_start = [], None

    chapters, abbrev_defs = [], defaultdict(list)
    for n, (f, i, l) in enumerate(lines):
        where = f"{f}:{i}"
        body = first_ch <= n < bib_at
        for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", l):
            if m.group(1) == "begin":
                env_stack.append(m.group(2))
            elif env_stack and env_stack[-1] == m.group(2):
                env_stack.pop()
            elif m.group(2) in env_stack:
                env_stack.remove(m.group(2))
        hm = re.match(r"\s*\\(chapter|section|subsection|subsubsection)(\*?)(\[[^\]]*\])?\{(.*)", l)
        if hm:
            flush_para()
            kind, star, title = hm.group(1), hm.group(2), hm.group(4)
            title = re.sub(r"\}\s*(\\label\{[^}]*\})?\s*$", "", title).strip()
            if kind == "chapter":
                chapters.append((where, title))
            if star and body:
                add("H1", where, f"unnumbered heading in the body: {l.strip()[:80]}")
            if "\\cite" in title:
                add("H6", where, f"citation in heading: {title[:80]}")
            plain = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", title)
            plain = re.sub(r"[\\{}$^]", "", plain)
            bad = [w for k, w in enumerate(re.findall(r"[A-Za-z][A-Za-z0-9'\-]*", plain))
                   if w[0].islower() and (k == 0 or w.lower() not in STOP)
                   and not re.search(r"[A-Z0-9]", w)]  # eLocust3, mAP, k-fold style names are kept as written
            if bad and body and plain.strip().lower() not in TEMPLATE_HEADINGS:
                add("H4", where, f"not caption case ({', '.join(bad[:4])}): {plain[:70]}")
            # empty heading: next meaningful line is a heading/float/list
            for f2, i2, l2 in lines[n + 1:n + 40]:
                s = l2.strip()
                if not s or re.match(r"\\(label|addcontentsline|markboth|vspace|newpage|clearpage|FloatBarrier|noindent\s*$|setcounter|thispagestyle|pagestyle)", s):
                    continue
                if re.match(r"\\(chapter|section|subsection|subsubsection)\*?[\[{]|\\begin\{(table|figure|longtable|tabular|algorithm|lstlisting)", s):
                    if body:
                        add("H2", where, f"empty heading '{title[:50]}' -> next: {s[:45]}")
                elif re.match(r"\\begin\{(itemize|enumerate|description)", s):
                    if body:
                        add("H2-list", where, f"heading '{title[:50]}' opens straight into a list (add a lead-in sentence)")
                elif kind == "chapter" and body and len(words(s)) < 15 and not s.startswith("\\faizan"):
                    add("T4", where, f"chapter '{title[:40]}' opens with very little text: {s[:60]}")
                break
            heading_ctx = (kind, title)
            continue
        if not body:
            continue

        s = l.strip()
        # placeholders / template text
        if re.search(r"\\faizan\{", l):
            add("C6", where, "crop placeholder (\\faizan) still present")
        if re.search(r"\\textcolor\{red\}|\bLorem\b|\bTODO\b|\bTBD\b|\bXYZ\b|\?\?\?", l):
            add("T5", where, f"placeholder / leftover text: {s[:80]}")
        if re.search(r"This section (should|will include|describes many|lists use cases)|Describe in full detail|"
                     r"This chapter is mandatory|Provide a general description|Summarize the common attributes", l):
            add("T5", where, f"template instruction text: {s[:80]}")
        # bold/italic/underline
        for m in re.finditer(r"\\(textbf|textit|emph|underline|uline|textsc)\{|\{\\(bf|it|em)\s|\\(bfseries|itshape)\b", l):
            cmd = next(g for g in m.groups() if g)
            if in_float():
                add("P2-info", where, f"\\{cmd} inside {env_now()} (allowed for header rows/labels): {s[:60]}")
            else:
                add("P2", where, f"\\{cmd} in body text: {s[:80]}")
        if re.match(r"(\\noindent\s*)?\\(textbf|textit|underline)\{[^}]{2,60}\}[.:]?\s*(\\\\)?$", s) or \
                re.match(r"(\\noindent\s*)?\\textbf\{[^}]{2,60}[.:]\}", s):
            add("H3", where, f"bold pseudo-heading: {s[:70]}")
        # bullets
        if s.startswith("\\item"):
            item = s[5:].strip()
            if re.match(r"(\[[^\]]*\])?\s*\\textbf\{", item):
                add("B1", where, f"bold lead-in in bullet: {item[:70]}")
            elif re.match(r"[^:()]{1,45}:\s", detex(re.sub(r"^\[[^\]]*\]", "", item)).strip()) \
                    and not re.search(r"https?:", item):
                add("B1", where, f"colon after lead-in in bullet: {item[:70]}")
            # continuation lines of the same \item
            j, full = n + 1, item
            while j < len(lines) and lines[j][2].strip() and not re.match(r"\s*\\(item|end|begin)", lines[j][2]):
                full += " " + lines[j][2].strip(); j += 1
            nch = len(" ".join(words(full)))
            if nch > 100:
                add("B2-est", where, f"bullet of ~{nch} characters, likely over one printed line: {detex(item).strip()[:60]}")
        # floats
        for m in re.finditer(r"\\begin\{(figure|table)\*?\}\s*(\[[^\]]*\])?", l):
            spec = (m.group(2) or "").replace(" ", "")
            if "H" in spec:
                add("F4", where, f"forced placement {spec} on {m.group(1)}")
            elif spec:
                add("F4-info", where, f"placement {spec} on {m.group(1)} (template style)")
        if "\\FloatBarrier" in l:
            add("F4", where, "\\FloatBarrier forces placement")
        if re.search(r"\\(subfigure|subfloat|subcaption|subcaptionbox)\b|\\begin\{subfigure\}", l):
            add("F2", where, f"sub-caption / sub-figure: {s[:60]}")
        for m in re.finditer(r"\\includegraphics(\[[^\]]*\])?\{([^}]*)\}", l):
            opts = m.group(1) or ""
            if not re.search(r"width|height|scale", opts):
                add("F5", where, f"figure without a size option: {m.group(2)}")
            w = re.search(r"(?<!max )width\s*=\s*([0-9.]+)\\(text|line)width", opts)
            if w and float(w.group(1)) > 1.0:
                add("F5", where, f"figure wider than the text: {opts}")
        cm = re.search(r"\\caption(\[[^\]]*\])?\{(.*)", l)
        if cm:
            cap = cm.group(2)
            if re.match(r"\s*(This|The following) (figure|table|diagram|chart)", cap, re.I):
                add("F2" if any(e.startswith("figure") for e in env_stack) else "TB2", where, f"caption starts '{cap[:40]}'")
            if len(words(cap)) > 35:
                add("F2" if any(e.startswith("figure") for e in env_stack) else "TB2", where,
                    f"long caption ({len(words(cap))} words)")
        # spacing hacks around headings / paragraphs
        if re.match(r"\\vspace\*?\{|\\\\\s*$|\\newline\s*$|^\\\\\[", s) and not in_float() and env_now() not in ("tabular", "align", "align*"):
            add("P3", where, f"manual spacing: {s[:50]}")
        # abbreviations defined as  Long Words (ABBR)
        for m in re.finditer(r"([A-Z][a-zA-Z\-]+(?:\s+(?:[a-zA-Z\-]+)){0,6})\s+\(([A-Z][A-Za-z0-9\-]{1,9}s?)\)", detex(l)):
            ab = m.group(2)
            if sum(c.isupper() for c in ab) >= 2:
                abbrev_defs[ab.rstrip("s")].append(where)
        # paragraphs (outside lists/floats/equations)
        if any(e in NOTEXT_ENVS for e in env_stack) or \
                re.match(r"\\(begin|end|caption|label|includegraphics|centering|item|faizan|input|ucase|newcommand|renewcommand)\b|\{|&|\\hline", s):
            flush_para(s)
            continue
        if not s:
            flush_para()
            continue
        if para_start is None:
            para_start = (f, i, n)
        para.append(s)
    flush_para()

    for ab, wh in abbrev_defs.items():
        if len(wh) > 1:
            add("P4", wh[1], f"abbreviation ({ab}) defined {len(wh)} times: {', '.join(wh[:5])}")

    # chapter structure: intro + conclusion section per chapter
    body_lines = lines[first_ch:bib_at]
    chap_idx = [k for k, (_, _, l) in enumerate(body_lines) if re.match(r"\s*\\chapter\{", l)] + [len(body_lines)]
    for a, b in zip(chap_idx, chap_idx[1:]):
        f, i, l = body_lines[a]
        secs = [re.search(r"\\section\*?\{([^}]*)", x).group(1) for _, _, x in body_lines[a:b] if re.match(r"\s*\\section\*?\{", x)]
        if secs and not re.search(r"conclusion|summary", secs[-1], re.I) and not re.search(r"conclusion", l, re.I):
            add("T3", f"{f}:{i}", f"chapter's last section is '{secs[-1]}', not a Conclusion")

    # labels / refs / cites / bib
    labels = re.findall(r"\\label\{([^}]+)\}", text_all)
    for d in sorted({x for x in labels if labels.count(x) > 1}):
        add("T8", "-", f"duplicate label {d}")
    refs = set(re.findall(r"\\(?:ref|eqref|pageref|autoref|cref)\{([^}]+)\}", text_all))
    for r in sorted(refs - set(labels)):
        add("T8", "-", f"undefined reference {r}")
    for kind, rule in (("fig", "F3"), ("tab", "TB3")):
        for lab in sorted(x for x in set(labels) if x.startswith(kind + ":") or x.startswith(kind + "_")):
            if lab not in refs:
                add(rule, "-", f"{lab} is never referenced in the text")
    # floats without a label / caption position
    float_open = None
    for f, i, l in lines[first_ch:]:
        m = re.search(r"\\begin\{(figure|table)\*?\}", l)
        if m:
            float_open = dict(kind=m.group(1), where=f"{f}:{i}", cap=None, body=None, label=False)
        if float_open:
            if re.search(r"\\caption", l) and float_open["cap"] is None:
                float_open["cap"] = i
            if re.search(r"\\includegraphics|\\begin\{(tabular|tabularx|longtable)|\\input\{(results|tables|Figures)", l) and float_open["body"] is None:
                float_open["body"] = i
            if "\\label{" in l:
                float_open["label"] = True
            if re.search(r"\\end\{(figure|table)\*?\}", l):
                fo = float_open
                rule = "F1" if fo["kind"] == "figure" else "TB1"
                if fo["cap"] is None:
                    add(rule, fo["where"], f"{fo['kind']} without a caption")
                elif fo["body"] is not None:
                    if fo["kind"] == "figure" and fo["cap"] < fo["body"]:
                        add("F1", fo["where"], "figure caption is above the figure (must be below)")
                    if fo["kind"] == "table" and fo["cap"] > fo["body"]:
                        add("TB1", fo["where"], "table caption is below the table (must be above)")
                if not fo["label"]:
                    add(rule.replace("1", "3"), fo["where"], f"{fo['kind']} has no \\label, so it cannot be referenced")
                float_open = None

    bibs = [os.path.join(src, b.strip() + ".bib") for m in re.findall(r"\\bibliography\{([^}]+)\}", text_all) for b in m.split(",")]
    cites = set(k.strip() for c in re.findall(r"\\(?:no)?cite[pt]?\*?(?:\[[^\]]*\])?\{([^}]+)\}", text_all) for k in c.split(","))
    entries = {}
    for b in bibs:
        if os.path.exists(b):
            raw = open(b, encoding="utf-8", errors="replace").read()
            for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", raw, re.S):
                entries[m.group(2)] = (m.group(1).lower(), m.group(3))
    for k in sorted(cites - set(entries) - {"*"}):
        add("R2", "-", f"\\cite{{{k}}} has no bibliography entry")
    if "\\nocite{*}" not in text_all:
        for k in sorted(set(entries) - cites):
            add("R2", "fypbib.bib", f"entry {k} is never cited")
    for k, (typ, body) in sorted(entries.items()):
        if k not in cites:
            continue
        low = body.lower()
        if re.search(r"arxiv", low) and not re.search(r"arxiv preprint", low):
            add("R3", "fypbib.bib", f"{k}: arXiv source; cite the published venue or format as 'arXiv preprint, arXiv:...'")
        if typ in ("misc", "online", "electronic", "webpage") and re.search(r"url\s*=|howpublished\s*=\s*\{\\url", low) \
                and not re.search(r"urldate|accessed|access", low):
            add("R4", "fypbib.bib", f"{k}: web reference without an access date")
        if typ == "article" and not re.search(r"journal\s*=", low):
            add("R5", "fypbib.bib", f"{k}: article without journal")
        if typ == "inproceedings" and not re.search(r"booktitle\s*=", low):
            add("R5", "fypbib.bib", f"{k}: conference paper without booktitle")
        if typ in ("article", "inproceedings", "book", "incollection", "phdthesis", "techreport") \
                and not re.search(r"year\s*=|date\s*=", low):
            add("R5", "fypbib.bib", f"{k}: no year")

    # abstract and executive summary
    front = lines[:first_ch]
    def section_text(name):
        start = next((n for n, (_, _, l) in enumerate(front) if re.search(r"\\section\*?\{\s*%s" % name, l)), None)
        if start is None:
            return None, None
        out = []
        for f, i, l in front[start + 1:]:
            if re.match(r"\s*\\(section|chapter|tableofcontents|newpage|clearpage)", l):
                break
            out.append(l)
        return front[start][:2], out
    w, abs_lines = section_text("Abstract")
    if abs_lines is None:
        add("A1", "-", "no Abstract section found")
    else:
        n = len(words(" ".join(abs_lines)))
        paras = len([p for p in re.split(r"\n\s*\n", "\n".join(abs_lines)) if p.strip()])
        add("A2-info", f"{w[0]}:{w[1]}", f"abstract: {n} words, {paras} paragraph(s)")
        if n < 50 or n > 125:
            add("A2", f"{w[0]}:{w[1]}", f"abstract has {n} words (template: 50-125)")
        if paras > 1:
            add("A2", f"{w[0]}:{w[1]}", f"abstract has {paras} paragraphs (template: one)")
        if "\\cite" in " ".join(abs_lines):
            add("A2", f"{w[0]}:{w[1]}", "citation in the abstract")
    w, ex = section_text("Executive")
    if ex is None:
        add("A1", "-", "no Executive Summary section found")
    else:
        exs = " ".join(ex)
        add("A3-info", f"{w[0]}:{w[1]}", f"executive summary: {len(words(exs))} words")
        if re.search(r"\\(textbf|textit|emph|underline|MakeUppercase|uppercase)\{", exs):
            add("A3", f"{w[0]}:{w[1]}", "bold/italic/underline/capitals in the executive summary")
    if re.search(r"\\(chapter|section)\*?\{\s*(Table of Contents|List of Figures|List of Tables)", text_all):
        add("T2", "-", "hand-made Table of Contents / List heading found; use \\tableofcontents etc.")

    # spelling consistency and repeated sentences
    plain = detex("\n".join(l for _, _, l in lines[first_ch:bib_at])).lower()
    toks = Counter(re.findall(r"[a-z]+", plain))
    pairs = []
    for t in toks:
        for a, b in (("ise", "ize"), ("ised", "ized"), ("ising", "izing"), ("isation", "ization"), ("our", "or"), ("yse", "yze"), ("ysed", "yzed")):
            if t.endswith(a) and len(t) > len(a) + 3:
                us = t[: -len(a)] + b
                if toks.get(us):
                    pairs.append(f"{t} ({toks[t]}) / {us} ({toks[us]})")
    for p in sorted(set(pairs)):
        add("C3", "-", f"both spellings used: {p}")
    sents = defaultdict(list)
    for f, i, l in lines[first_ch:bib_at]:
        if "&" in l or f.startswith("results/"):  # table rows and generated tables repeat by design
            continue
        for s in re.split(r"(?<=[.!?])\s+", detex(l)):
            s2 = " ".join(s.split())
            if len(s2.split()) >= 12:
                sents[s2.lower()].append(f"{f}:{i}")
    for s, wh in sents.items():
        if len(set(wh)) > 1:
            add("C4", wh[0], f"sentence repeated at {', '.join(sorted(set(wh))[:4])}: \"{s[:70]}...\"")

    # literature review count (R6): distinct citation keys inside the LR chapter
    lr = [k for k, (_, _, l) in enumerate(lines) if re.match(r"\s*\\chapter\{Literature", l)]
    if lr:
        nxt = next((k for k in range(lr[0] + 1, len(lines)) if re.match(r"\s*\\chapter\{", lines[k][2])), len(lines))
        keys = set(k.strip() for c in re.findall(r"\\cite[pt]?\{([^}]+)\}", "\n".join(l for _, _, l in lines[lr[0]:nxt])) for k in c.split(","))
        add("R6-info", f"{lines[lr[0]][0]}:{lines[lr[0]][1]}", f"literature review cites {len(keys)} distinct sources")
        if len(keys) < 15:
            add("R6", f"{lines[lr[0]][0]}:{lines[lr[0]][1]}", f"only {len(keys)} distinct sources cited (need >= 15 studies)")
        if not any(re.search(r"Summary Table", l) for _, _, l in lines[lr[0]:nxt]):
            add("R6", f"{lines[lr[0]][0]}:{lines[lr[0]][1]}", "no 'Literature Review Summary Table' section")
    return chapters


def read_template(template):
    if not template or not os.path.exists(template):
        add("T1-info", "-", f"template not found at {template}; template comparison skipped")
        return ""
    try:
        z = zipfile.ZipFile(template)
        name = next(n for n in z.namelist() if n.endswith("main.tex"))
        t = z.read(name).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        add("T1-info", "-", f"could not read template: {e}")
        return ""
    for h in re.findall(r"\\(?:chapter|section|subsection|subsubsection)\*?\{([^}]*)\}", t):
        TEMPLATE_HEADINGS.add(" ".join(h.split()).lower())
    return t


def check_template(chapters, t):
    if not t:
        return
    tch = re.findall(r"^\s*\\chapter\{([^}]*)\}", t, re.M)
    ours = [c for _, c in chapters]
    add("T1-info", "-", "template chapters: " + " | ".join(tch))
    add("T1-info", "-", "report chapters:   " + " | ".join(ours))
    for c in tch:
        if not any(c.lower().split()[0] in o.lower() for o in ours):
            add("T1-info", "-", f"template chapter not in report: {c} (fine if it belongs to another deliverable)")


# ---------------------------------------------------------------- pdf checks
def check_pdf(pdf):
    try:
        import fitz  # PyMuPDF
    except ImportError:
        add("X0", pdf, "PyMuPDF not installed (pip install pymupdf); PDF checks skipped")
        return
    doc = fitz.open(pdf)
    chars = Counter()  # characters of visible text per font (embedded figure fonts barely count)
    for p in doc:
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln["spans"]:
                    chars[sp["font"].split("+")[-1]] += len(sp["text"].strip())
    main_font = chars.most_common(1)[0][0] if chars else "?"
    bold = sum(v for f, v in chars.items() if re.search(r"bold|medi|-b\b|black|semibold", f, re.I))
    add("X1-info", pdf, f"{doc.page_count} pages; body font {main_font}; top fonts: "
        + ", ".join(f"{f} {v}" for f, v in chars.most_common(6)))
    if not re.search(r"times|nimbusrom|ptm|termes", main_font, re.I):
        add("X1", pdf, f"body font is {main_font}, not Times: built with XeLaTeX/LuaLaTeX? Rebuild with pdfLaTeX")
    if bold < 500:
        add("X1", pdf, f"almost no bold text ({bold} characters): headings and captions lost their bold (wrong compiler?)")
    toc_page = None
    for k, p in enumerate(doc):
        txt = p.get_text()
        if toc_page is None and re.search(r"Table of Contents|^Contents$", txt, re.M):
            toc_page = k
        if "??" in txt:
            add("T8", f"PDF p.{k + 1}", "'??' (undefined reference or citation)")
        if re.search(r"Error! Bookmark|Error! Reference", txt):
            add("T8", f"PDF p.{k + 1}", "Word-style bookmark error text")
        # list items longer than one printed line: an item row starts with a marker (bullet, "1.", "O3.", "(a)")
        # and the next row is indented past the marker (hanging indent) without a marker of its own
        rows = []  # [y, x0, text]; pieces on the same baseline are merged
        for b in p.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                t = "".join(s["text"] for s in ln["spans"])
                if t.strip():
                    rows.append([ln["bbox"][1], ln["bbox"][0], t])
        rows.sort(key=lambda r: (round(r[0]), r[1]))
        merged = []
        for y, x, t in rows:
            if merged and abs(merged[-1][0] - y) < 2.5:
                merged[-1][2] += " " + t
            else:
                merged.append([y, x, t])
        marker = re.compile(r"\s*([•●▪◦∙–]|\d{1,2}\.|[A-Z]{1,3}\d{1,2}\.|\([a-z0-9]{1,3}\)|[a-z]\))\s")
        for j in range(len(merged) - 1):
            y, x, t = merged[j]
            ny, nx, nt = merged[j + 1]
            if marker.match(t) and not marker.match(nt) and nx > x + 4 and 0 < ny - y < 32 \
                    and not re.match(r"\s*\d+(\.\d+)+\s", t):  # numbered headings like 2.3.1 are not list items
                add("B2", f"PDF p.{k + 1}", f"list item over one line: {t.strip()[:70]}")
    if toc_page is not None:
        for k in range(1, toc_page):
            p = doc[k]
            top = p.get_text(clip=fitz.Rect(0, 0, p.rect.width, 60)).strip()
            bot = p.get_text(clip=fitz.Rect(0, p.rect.height - 50, p.rect.width, p.rect.height)).strip()
            if top:
                add("T7", f"PDF p.{k + 1}", f"header text before the Table of Contents: {top[:50]!r}")
            if re.fullmatch(r"[ivxlc0-9]+", bot or "-", re.I):
                add("T7-info", f"PDF p.{k + 1}", f"page number before the Table of Contents: {bot!r}")
        body_start = toc_page + 3
        no_header = [k + 1 for k in range(body_start, doc.page_count)
                     if not doc[k].get_text(clip=fitz.Rect(0, 0, doc[k].rect.width, 70)).strip()]
        if len(no_header) > doc.page_count * 0.3:
            add("T7", pdf, f"{len(no_header)} body pages without header text (chapter name / page number), e.g. {no_header[:6]}")


def check_log(src):
    log = os.path.join(src, "main.log")
    if not os.path.exists(log):
        return
    t = open(log, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"(LaTeX Warning: (Reference|Citation) [^\n]+undefined[^\n]*)", t):
        add("T8", "main.log", m.group(1)[:100])
    for m in re.finditer(r"Overfull \\hbox \((\d+\.?\d*)pt too wide\)[^\n]*lines? (\d+)", t):
        if float(m.group(1)) > 5:
            add("F5", "main.log", f"overfull hbox {m.group(1)}pt near line {m.group(2)}")


# ---------------------------------------------------------------- main
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--pdf")
    ap.add_argument("--template", default=r"C:\Users\SS\Downloads\FYPFast.zip")
    ap.add_argument("--main", default="main.tex")
    ap.add_argument("--limit", type=int, default=60, help="max lines printed per rule (0 = all)")
    a = ap.parse_args()
    src = a.source
    if src.lower().endswith(".zip"):
        tmp = tempfile.mkdtemp(prefix="fypsrc_")
        zipfile.ZipFile(src).extractall(tmp)
        hits = [os.path.join(r, a.main) for r, _, fs in os.walk(tmp) if a.main in fs and "\\documentclass" in
                open(os.path.join(r, a.main), encoding="utf-8", errors="replace").read()]
        if not hits:
            sys.exit(f"no {a.main} with \\documentclass in {src}")
        src = os.path.dirname(hits[0])
        print(f"extracted to {src}")
    lines = load(src, a.main)
    if not lines:
        sys.exit(f"cannot read {os.path.join(src, a.main)}")
    tmpl = read_template(a.template)
    chapters = check_source(lines, src)
    check_template(chapters, tmpl)
    check_log(src)
    if a.pdf:
        check_pdf(a.pdf)

    order = ["T", "A", "H", "P", "B", "F", "TB", "R", "C", "X"]
    def key(r):
        base = re.match(r"[A-Z]+", r).group(0)
        return (order.index(base) if base in order else 99, "-info" in r, r)
    print("CHAPTERS:", " | ".join(f"{c}" for _, c in chapters))
    for r in sorted(findings, key=key):
        items = findings[r]
        print(f"\n[{r}] {len(items)}")
        lim = a.limit or len(items)
        for it in items[:lim]:
            print("  " + it)
        if len(items) > lim:
            print(f"  ... {len(items) - lim} more (use --limit 0 for all)")
    print("\nSUMMARY:", ", ".join(f"{r}={len(findings[r])}" for r in sorted(findings, key=key) if "-info" not in r and "-est" not in r) or "no findings")


if __name__ == "__main__":
    main()
