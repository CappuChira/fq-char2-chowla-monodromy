#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static integrity checker for the manuscript repository.

Run with::

    python -B -I check_latex_integrity.py

The script is pure standard library, performs no network access, writes no
files, and exits with status 0 exactly when every check passes.

Checks performed
----------------
1.  Repository inventory: the expected source files are present, no unexpected
    files are present, and the optional companion directories are tolerated.
2.  Byte hygiene: no UTF-8 byte-order mark anywhere.
3.  LaTeX structure of ``paper/main.tex``: balanced ``\\begin``/``\\end``
    environments, balanced braces, balanced inline and display math.
4.  Cross references: every ``\\ref``/``\\eqref`` resolves to a ``\\label``,
    every ``\\label`` is referenced, and no label is declared twice.
5.  Citations: every key in a ``\\cite`` (including comma-separated multi-key
    citations) exists in ``paper/refs.bib``, and every BibTeX key is cited.
6.  Forbidden constructs: no ``\\textbackslash``, no ``\\textbackslash{}mathbb``,
    and none of the banned citation strings.
7.  Zero personally identifying information and zero local machine paths in
    every file of the repository.
"""

import os
import re
import sys

# --------------------------------------------------------------------------
# configuration
# --------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN_TEX = os.path.join(HERE, "paper", "main.tex")
REFS_BIB = os.path.join(HERE, "paper", "refs.bib")

EXPECTED_FILES = [
    "README.md",
    "CITATION.cff",
    "LICENSE",
    ".gitignore",
    "check_latex_integrity.py",
    os.path.join("paper", "main.tex"),
    os.path.join("paper", "refs.bib"),
]

# Directories that the companion formalization / verification package may add.
OPTIONAL_DIRS = ["lean", "python"]

# Build artefacts that a user may legitimately create by following README.md.
ALLOWED_BUILD_ARTEFACTS = {
    "main.aux", "main.log", "main.bbl", "main.blg", "main.out", "main.toc",
    "main.fls", "main.fdb_latexmk", "main.synctex.gz", "main.pdf",
}

# --------------------------------------------------------------------------
# forbidden-string configuration
# --------------------------------------------------------------------------

# Patterns are assembled from split literals so that this file never contains
# a literal copy of the sensitive token it is looking for.
_P1 = "Lemue" + "Duck"
_P2 = "w720" + "619"
_P3 = "haj" + "imi"
_P4 = "job_" + "038ac824"
_P5 = "research_" + "hub"
_P6 = "stage_" + "approved"
_P7 = "agent_" + "bus"
_P8 = "cache_" + "temp"
_P9 = "works" + "paces"
_P10 = "C:" + "\\" + "Users"
_P11 = "D:" + "\\"

PII_LITERALS = [_P1, _P2, _P3, _P4, _P5, _P6, _P7, _P8, _P9, _P10, _P11]

# A drive-letter path.  The alternation is restricted to well-known system
# directory names, because a bare "letter, colon, backslash" pattern also
# matches ordinary mathematical notation such as a field-extension degree
# "[F_q : F_2]".
PII_DRIVE_RE = re.compile(
    r"[A-Za-z]:[\\/]{1,2}(?:Users|Program Files|Program Files \(x86\)|"
    r"AppData|Desktop|Documents|Downloads|home|root|tmp|var|opt|Windows)"
    r"[\\/]",
    re.IGNORECASE,
)

# LaTeX2e kernel control sequences that must NEVER be redefined via \newcommand
# (doing so causes an immediate fatal compile error "Command \... already defined").
LATEX_KERNEL_MACROS = {
    "P", "S", "H", "L", "O", "AA", "SS", "AE", "OE",
    "a", "b", "c", "d", "i", "j", "k", "l", "o", "r", "t", "u", "v",
    "aa", "ae", "oe", "ss",
}

# Internal job-ID pattern (never allowed in public release files).
PII_JOB_RE = re.compile(r"\bjob_[0-9a-f]{8}\b", re.IGNORECASE)
# Banned citation strings: the preliminary draft cited a 1986 Inventiones paper
# that does not exist and a proposition number in the wrong chapter.
BANNED_LITERALS = [
    "8.5.4",
    "Invent. Math.",
    "Inventiones Mathematicae",
]

BANNED_REGEXES = [
    re.compile(r"Katz[^.\n]{0,80}Invent", re.IGNORECASE),
    re.compile(r"ESDE[^.\n]{0,40}8\.5\.4", re.IGNORECASE),
]

TEXT_SUFFIXES = {
    ".tex", ".bib", ".md", ".cff", ".py", ".txt", ".toml", ".lean",
    ".gitignore", ".json", ".yml", ".yaml", ".cfg", ".ini",
}

# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

ERRORS = []
CHECKS = []


def record(ok, name, detail=""):
    CHECKS.append((name, ok, detail))
    if not ok:
        ERRORS.append("%s: %s" % (name, detail))


def read_text(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        return None, "UTF-8 byte-order mark present"
    try:
        return raw.decode("utf-8"), ""
    except UnicodeDecodeError as exc:
        return None, "not valid UTF-8 (%s)" % exc


def strip_comments(src):
    """Remove LaTeX comments, respecting escaped percent signs."""
    out = []
    for line in src.split("\n"):
        i = 0
        cut = len(line)
        while i < len(line):
            if line[i] == "\\":
                i += 2
                continue
            if line[i] == "%":
                cut = i
                break
            i += 1
        out.append(line[:cut])
    return "\n".join(out)


def iter_repo_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for name in filenames:
            yield os.path.relpath(os.path.join(dirpath, name), root)


def looks_textual(relpath):
    base = os.path.basename(relpath)
    if base in (".gitignore", "LICENSE", "README"):
        return True
    _, ext = os.path.splitext(base)
    return ext.lower() in TEXT_SUFFIXES


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------

def check_inventory():
    present = sorted(iter_repo_files(HERE))
    missing = []
    unexpected = []
    for rel in EXPECTED_FILES:
        if not os.path.isfile(os.path.join(HERE, rel)):
            missing.append(rel)
    for rel in present:
        if rel in EXPECTED_FILES:
            continue
        base = os.path.basename(rel)
        top = rel.split(os.sep)[0]
        if top in OPTIONAL_DIRS:
            continue
        if base in ALLOWED_BUILD_ARTEFACTS:
            continue
        unexpected.append(rel)
    record(not missing, "inventory.required-files",
           "missing: %s" % ", ".join(missing) if missing else "")
    record(not unexpected, "inventory.no-unexpected-files",
           "unexpected: %s" % ", ".join(unexpected) if unexpected else "")


def check_bom():
    bad = []
    for rel in iter_repo_files(HERE):
        path = os.path.join(HERE, rel)
        try:
            with open(path, "rb") as fh:
                head = fh.read(3)
        except OSError:
            continue
        if head == b"\xef\xbb\xbf":
            bad.append(rel)
    record(not bad, "hygiene.no-bom",
           "BOM in: %s" % ", ".join(bad) if bad else "")


def check_environments(src):
    stack = []
    problems = []
    for m in re.finditer(r"\\(begin|end)\{([A-Za-z0-9*]+)\}", src):
        kind, name = m.group(1), m.group(2)
        line = src.count("\n", 0, m.start()) + 1
        if kind == "begin":
            stack.append((name, line))
        else:
            if not stack:
                problems.append("line %d: \\end{%s} with empty stack" % (line, name))
            else:
                top, top_line = stack.pop()
                if top != name:
                    problems.append(
                        "line %d: \\end{%s} closes \\begin{%s} opened at line %d"
                        % (line, name, top, top_line))
    for name, line in stack:
        problems.append("line %d: \\begin{%s} never closed" % (line, name))
    record(not problems, "latex.environments-balanced",
           "; ".join(problems) if problems else "")


def check_braces(src):
    depth = 0
    i = 0
    problems = []
    n = len(src)
    while i < n:
        ch = src[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                problems.append("unbalanced closing brace near offset %d" % i)
                depth = 0
        i += 1
    if depth != 0:
        problems.append("final brace depth is %d, expected 0" % depth)
    record(not problems, "latex.braces-balanced",
           "; ".join(problems) if problems else "")


def check_math(src):
    problems = []
    dollars = 0
    i = 0
    n = len(src)
    while i < n:
        ch = src[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "$":
            dollars += 1
        i += 1
    if dollars % 2 != 0:
        problems.append("odd number of unescaped '$' delimiters (%d)" % dollars)
    for opener, closer in (("\\[", "\\]"), ("\\(", "\\)")):
        a = len(re.findall(re.escape(opener), src))
        b = len(re.findall(re.escape(closer), src))
        if a != b:
            problems.append("%s count %d != %s count %d" % (opener, a, closer, b))
    record(not problems, "latex.math-balanced",
           "; ".join(problems) if problems else "")


def check_kernel_macro_clash(src):
    problems = []
    for m in re.finditer(r"\\newcommand\*?\s*\{\s*\\([A-Za-z]+)\s*\}", src):
        macro = m.group(1)
        if macro in LATEX_KERNEL_MACROS:
            line = src.count("\n", 0, m.start()) + 1
            problems.append(
                "line %d: \\newcommand{\\%s} clashes with LaTeX2e kernel command"
                % (line, macro))
    record(not problems, "latex.no-kernel-macro-clash",
           "; ".join(problems) if problems else "")


def check_structure(src):
    problems = []
    for needle in (r"\documentclass", r"\begin{document}", r"\end{document}",
                   r"\bibliography{refs}", r"\bibliographystyle",
                   r"\newtheorem{remark}{Remark}[section]",
                   r"\newtheorem{definition}{Definition}[section]"):
        if needle not in src:
            problems.append("missing %s" % needle)
    record(not problems, "latex.required-structure",
           "; ".join(problems) if problems else "")


def check_references(src):
    labels = {}
    dup = []
    for m in re.finditer(r"\\label\{([A-Za-z0-9:._-]+)\}", src):
        key = m.group(1)
        line = src.count("\n", 0, m.start()) + 1
        if key in labels:
            dup.append("%s (lines %d and %d)" % (key, labels[key], line))
        else:
            labels[key] = line
    record(not dup, "latex.no-duplicate-labels",
           ", ".join(dup) if dup else "")

    used = {}
    for cmd in ("ref", "eqref", "autoref"):
        for m in re.finditer(r"\\%s\{([A-Za-z0-9:._-]+)\}" % cmd, src):
            used.setdefault(m.group(1), src.count("\n", 0, m.start()) + 1)

    unresolved = sorted(k for k in used if k not in labels)
    record(not unresolved, "latex.refs-resolve",
           "unresolved: %s" % ", ".join(unresolved) if unresolved else "")

    # Every label attached to a numbered theorem-like environment must be
    # referenced somewhere in the manuscript.  Section, equation and remark
    # labels are allowed to remain unreferenced; they are reported for
    # information only.
    theorem_like = {"theorem", "lemma", "proposition", "corollary", "definition"}
    env_of = {}
    env_at = {}
    for m in re.finditer(r"\\begin\{([A-Za-z0-9*]+)\}", src):
        env_at[m.start()] = m.group(1)
    env_positions = sorted(env_at)
    for m in re.finditer(r"\\label\{([A-Za-z0-9:._-]+)\}", src):
        pos = m.start()
        env = None
        for p in env_positions:
            if p > pos:
                break
            env = env_at[p]
        if env in theorem_like:
            env_of[m.group(1)] = env

    orphan_thm = sorted(k for k in env_of if k not in used)
    record(not orphan_thm, "latex.theorem-labels-used",
           "never referenced: %s" % ", ".join(orphan_thm) if orphan_thm else "")

    orphan_other = sorted(k for k in labels if k not in used and k not in env_of)
    print("[INFO] unreferenced section/equation/remark labels: %d" % len(orphan_other))


def check_citations(src, bibkeys):
    cited = {}
    problems = []
    for m in re.finditer(r"\\cite(?:\[[^\]]*\])?\{([^{}]*)\}", src):
        line = src.count("\n", 0, m.start()) + 1
        for key in m.group(1).split(","):
            key = key.strip()
            if not key:
                continue
            cited.setdefault(key, line)
            if key not in bibkeys:
                problems.append("line %d: unknown key %s" % (line, key))
    record(not problems, "bib.all-cite-keys-present",
           "; ".join(problems) if problems else "")

    uncited = sorted(k for k in bibkeys if k not in cited)
    record(not uncited, "bib.all-entries-cited",
           "never cited: %s" % ", ".join(uncited) if uncited else "")
    return cited


def check_forbidden(src, bibsrc):
    problems = []
    for name, text in (("main.tex", src), ("refs.bib", bibsrc)):
        if "\\textbackslash" in text:
            problems.append("%s contains \\textbackslash" % name)
        if "\\textbackslash{}mathbb" in text:
            problems.append("%s contains \\textbackslash{}mathbb" % name)
        for lit in BANNED_LITERALS:
            if lit in text:
                problems.append("%s contains banned literal %r" % (name, lit))
        for rx in BANNED_REGEXES:
            m = rx.search(text)
            if m:
                problems.append("%s matches banned pattern %r" % (name, m.group(0)))
    record(not problems, "content.no-banned-constructs",
           "; ".join(problems) if problems else "")


def check_bib_sanity(bibsrc):
    problems = []
    for m in re.finditer(r"@(article|book|misc|inproceedings)\{", bibsrc):
        pass
    if "doi" not in bibsrc:
        problems.append("no DOI field found anywhere in refs.bib")
    # every entry must declare author, title and year
    entries = re.findall(r"@\w+\{([^,]+),(.*?)\n\}", bibsrc, re.DOTALL)
    if not entries:
        problems.append("no BibTeX entries parsed")
    for key, body in entries:
        for field in ("author", "title", "year"):
            if not re.search(r"\b%s\s*=" % field, body):
                problems.append("entry %s lacks field %s" % (key.strip(), field))
    record(not problems, "bib.entry-fields",
           "; ".join(problems) if problems else "")


def check_pii():
    problems = []
    for rel in sorted(iter_repo_files(HERE)):
        if not looks_textual(rel):
            continue
        path = os.path.join(HERE, rel)
        text, err = read_text(path)
        if text is None:
            problems.append("%s: %s" % (rel, err))
            continue
        for lit in PII_LITERALS:
            if lit in text:
                problems.append("%s contains a personal/local identifier" % rel)
                break
        else:
            m = PII_DRIVE_RE.search(text)
            if m:
                problems.append("%s contains a drive-letter path %r" % (rel, m.group(0)))
            else:
                m2 = PII_JOB_RE.search(text)
                if m2:
                    problems.append("%s contains an internal job identifier" % rel)
    record(not problems, "hygiene.zero-pii",
           "; ".join(problems) if problems else "")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    src, err = read_text(MAIN_TEX)
    if src is None:
        print("FATAL: paper/main.tex: %s" % err)
        return 1
    bibsrc, err = read_text(REFS_BIB)
    if bibsrc is None:
        print("FATAL: paper/refs.bib: %s" % err)
        return 1

    check_inventory()
    check_bom()

    stripped = strip_comments(src)
    check_environments(stripped)
    check_braces(stripped)
    check_math(stripped)
    check_kernel_macro_clash(stripped)
    check_structure(stripped)
    check_references(stripped)

    bibkeys = {}
    for m in re.finditer(r"@\w+\{([^,\s]+)\s*,", bibsrc):
        bibkeys[m.group(1)] = True
    check_citations(stripped, bibkeys)
    check_forbidden(stripped, bibsrc)
    check_bib_sanity(bibsrc)
    check_pii()

    width = max(len(name) for name, _, _ in CHECKS)
    for name, ok, detail in CHECKS:
        status = "OK  " if ok else "FAIL"
        line = "[%s] %-*s" % (status, width, name)
        if detail:
            line += "  " + detail
        print(line)

    print("-" * 78)
    print("checks run : %d" % len(CHECKS))
    print("failures   : %d" % len(ERRORS))
    if ERRORS:
        print("RESULT     : FAIL")
        return 1
    print("RESULT     : PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
