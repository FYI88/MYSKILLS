#!/usr/bin/env python3
"""Render PlantUML source (.puml) to PNG and/or SVG.

Usage:
  render_puml.py diagram.puml [-o OUTDIR] [--format png svg] [--no-theme]

Needs Java. Jar lookup order: PLANTUML_JAR env var, a jar placed in this skill's
assets/ folder (plantuml*.jar, for offline use), the cache in ~/.cache/plantuml,
then a one-time download from GitHub. The shared look in assets/style.puml is
injected after @startuml unless --no-theme is given. Exits with code 2 and prints
the PlantUML error (with line number) if the source has a syntax error.
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import sys
import urllib.request
from pathlib import Path

VERSION = "1.2024.7"
URL = f"https://github.com/plantuml/plantuml/releases/download/v{VERSION}/plantuml-{VERSION}.jar"


SKILL_ROOT = Path(__file__).resolve().parent.parent


def find_jar():
    env = os.environ.get("PLANTUML_JAR")
    if env and Path(env).is_file():
        return env
    for local in sorted((SKILL_ROOT / "assets").glob("plantuml*.jar")):
        return str(local)
    cache = Path.home() / ".cache" / "plantuml" / f"plantuml-{VERSION}.jar"
    if cache.is_file() and cache.stat().st_size > 5_000_000:
        return str(cache)
    cache.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading PlantUML {VERSION} (one time)...", file=sys.stderr)
    try:
        urllib.request.urlretrieve(URL, cache)
    except Exception as e:
        sys.exit(f"Could not download PlantUML ({e}). Allow github.com / release-assets.githubusercontent.com, "
                 "set PLANTUML_JAR to a local jar, or paste the .puml into https://plantuml.com.")
    return str(cache)


def theme_lines():
    style = SKILL_ROOT / "assets" / "style.puml"
    return len(style.read_text(encoding="utf-8").rstrip().splitlines()) if style.is_file() else 0


def with_theme(text):
    """Insert assets/style.puml after every @startuml line (later skinparams in the diagram still win)."""
    style = SKILL_ROOT / "assets" / "style.puml"
    if not style.is_file() or "uml-theme" in text or "!include" in text:
        return text
    theme = style.read_text(encoding="utf-8")
    out = []
    for line in text.splitlines():
        out.append(line)
        if line.strip().lower().startswith("@startuml"):
            out.append(theme.rstrip())
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Render PlantUML to PNG/SVG")
    ap.add_argument("source", help=".puml file")
    ap.add_argument("-o", "--outdir", help="output directory (default: next to the source)")
    ap.add_argument("--format", nargs="+", default=["png"], choices=["png", "svg"])
    ap.add_argument("--no-theme", action="store_true", help="do not apply assets/style.puml")
    args = ap.parse_args()

    src = Path(args.source).resolve()
    if not src.is_file():
        sys.exit(f"No such file: {src}")
    if not shutil.which("java"):
        sys.exit("Java is not installed, so PlantUML cannot run here. "
                 "Deliver the .puml source and tell the user to paste it into https://plantuml.com.")
    out = Path(args.outdir).resolve() if args.outdir else src.parent
    out.mkdir(parents=True, exist_ok=True)
    jar = find_jar()
    if not shutil.which("dot"):
        print("note: Graphviz 'dot' not found; add '!pragma layout smetana' to the diagram if rendering fails.",
              file=sys.stderr)

    work = tempfile.mkdtemp(prefix="puml_")
    text = src.read_text(encoding="utf-8")
    if not args.no_theme:
        text = with_theme(text)
    injected = 0
    start_line = 0
    if not args.no_theme and text != src.read_text(encoding="utf-8"):
        injected = theme_lines()
        start_line = next(i for i, l in enumerate(text.splitlines(), 1) if l.strip().lower().startswith("@startuml"))
    tmp_src = Path(work) / src.name
    tmp_src.write_text(text, encoding="utf-8")

    failed = False
    for fmt in args.format:
        cmd = ["java", "-Djava.awt.headless=true", "-jar", jar, "-charset", "UTF-8",
               f"-t{fmt}", "-o", str(out), str(tmp_src)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        text = "\n".join(l for l in (r.stdout + r.stderr).splitlines()
                         if "JAVA_TOOL_OPTIONS" not in l).strip()
        if injected:  # report line numbers of the user's file, not of the themed copy
            def fix(m):
                n = int(m.group(1))
                return f"Error line {n - injected if n > start_line + injected else n} in file: {src}"
            text = re.sub(r"Error line (\d+) in file: \S+", fix, text)
        target = out / f"{src.stem}.{fmt}"
        if r.returncode != 0 or "Error" in text or "contains errors" in text:
            failed = True
            print(f"PlantUML reported a problem:\n{text}", file=sys.stderr)
        elif target.is_file():
            print(f"wrote {target}")
        else:
            failed = True
            print(f"No output produced.\n{text}", file=sys.stderr)
    shutil.rmtree(work, ignore_errors=True)
    sys.exit(2 if failed else 0)


if __name__ == "__main__":
    main()
