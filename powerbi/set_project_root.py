r"""Points the Power BI project at this copy of the repository. Close Power BI first.

    python powerbi/set_project_root.py            uses the folder that holds this repository
    python powerbi/set_project_root.py "E:\Work"   uses another folder
    python powerbi/set_project_root.py --check    prints the folder now in the model
    python powerbi/set_project_root.py --reset    puts the neutral default back, before a commit
"""
import re
import sys
from pathlib import Path

DEFAULT = r"C:\Instamart-360"
HERE = Path(__file__).resolve().parent
MODELS = [HERE / f"{n}.SemanticModel" / "model.bim" for n in ("Instamart_360", "Instamart_360_Live")]
PATTERN = re.compile(r'("name": "ProjectRoot".*?"expression": "\\")(.*?)(\\" meta \[IsParameterQuery)', re.S)


def main() -> int:
    given = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = DEFAULT if "--reset" in sys.argv else given[0] if given else str(HERE.parent)
    for model in filter(Path.exists, MODELS):
        text = model.read_text(encoding="utf-8")
        found = PATTERN.findall(text)
        if len(found) != 1:
            print(f"{model.parent.name}: the ProjectRoot parameter was not found. Nothing was changed."); return 1
        now = found[0][1].replace("\\\\", "\\")
        if "--check" in sys.argv:
            print(f"{model.parent.stem}: {now}"); continue
        new = root.replace("\\", "\\\\")
        model.write_text(PATTERN.sub(lambda m: m[1] + new + m[3], text), encoding="utf-8", newline="\n")
        print(f"{model.parent.stem}: {now} -> {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
