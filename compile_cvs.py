"""Compile all generated LaTeX CVs in output/ to PDF."""
import argparse
import subprocess
import sys
from pathlib import Path

OUTPUT_DIR = Path("output")


def compile_tex(tex_file: Path, clean: bool = True) -> bool:
    out_dir = str(tex_file.parent.resolve())
    try:
        for _ in range(2):
            subprocess.run(
                [
                    "pdflatex",
                    "-interaction=nonstopmode",
                    f"-output-directory={out_dir}",
                    str(tex_file.resolve()),
                ],
                check=True,
                capture_output=True,
            )
        if clean:
            for ext in (".aux", ".log", ".out"):
                aux = tex_file.with_suffix(ext)
                if aux.exists():
                    aux.unlink()
        pdf = tex_file.with_suffix(".pdf")
        print(f"  OK  {pdf.name}")
        return True
    except FileNotFoundError:
        print("  ERROR: pdflatex not found. Install with:", file=sys.stderr)
        print("         sudo apt install texlive-latex-extra", file=sys.stderr)
        sys.exit(1)
    except subprocess.CalledProcessError:
        log = tex_file.with_suffix(".log")
        print(f"  FAIL {tex_file.name}  (see {log})")
        return False


def main():
    parser = argparse.ArgumentParser(description="Compile LaTeX CVs to PDF")
    parser.add_argument(
        "files",
        nargs="*",
        help="Specific .tex files to compile (default: all in output/)",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Keep auxiliary files (.aux, .log, .out)",
    )
    args = parser.parse_args()

    if args.files:
        tex_files = [Path(f) for f in args.files]
    else:
        tex_files = sorted(OUTPUT_DIR.glob("*.tex"))

    if not tex_files:
        print("No .tex files found.")
        sys.exit(0)

    print(f"Compiling {len(tex_files)} file(s)...\n")
    ok = sum(compile_tex(f, clean=not args.no_clean) for f in tex_files)
    print(f"\n{ok}/{len(tex_files)} compiled successfully.")


if __name__ == "__main__":
    main()
