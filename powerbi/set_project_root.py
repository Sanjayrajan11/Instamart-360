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
MODEL = Path(__file__).resolve().parent / "Instamart_360.SemanticModel" / "model.bim"
PATTERN = re.compile(r'(\\")([^"]*?)(\\" meta \[IsParameterQuery)')


def main() -> int:
    text = MODEL.read_text(encoding="utf-8")
    found = PATTERN.findall(text)
    if len(found) != 1:
        print("The ProjectRoot parameter was not found. Nothing was changed."); return 1
    now = found[0][1].replace("\\\\", "\\")
    if "--check" in sys.argv:
        print(now); return 0
    given = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = DEFAULT if "--reset" in sys.argv else given[0] if given else str(MODEL.parents[2])
    new = root.replace("\\", "\\\\")
    MODEL.write_text(PATTERN.sub(lambda m: m[1] + new + m[3], text), encoding="utf-8", newline="\n")
    print(f"ProjectRoot: {now} -> {root}"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
