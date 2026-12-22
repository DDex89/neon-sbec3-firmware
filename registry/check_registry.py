"""Check the local research register: unique IDs and the same IDs in the JSON and the Markdown.

    python3 registry/check_registry.py           # check
    python3 registry/check_registry.py --write   # rebuild RESEARCH_REGISTER.md from the JSON, then check

Edit research_register.json; the Markdown is generated from it.
"""
import collections, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = (("rom", "ROM"), ("architecture", "Architecture"), ("level", "Level"), ("scope", "Scope"),
          ("path", "Path"), ("movedPaths", "Moved to"), ("evidenceCommit", "Evidence commit"), ("owner", "Owner"))


def render(reg):
    src = reg["source"]
    lines = [reg["header"].rstrip("\n"), "",
             f"Entries / записей: {len(reg['entries'])}. Source / источник: ECU-Test-Bench `{src['commit'][:10]}` "
             "(private bench repository / приватный репозиторий стенда).", ""]
    groups = collections.defaultdict(list)
    for e in reg["entries"]:
        groups[e.get("group", "")].append(e)
    for g in sorted(groups):
        lines += [f"## {g} ({len(groups[g])})", ""]
        for e in groups[g]:
            lines.append(f"### {e['id']}")
            for key, label in FIELDS:
                v = e.get(key)
                if v in (None, "", []):
                    continue
                lines.append(f"- **{label}:** " + ("; ".join(map(str, v)) if isinstance(v, list) else str(v)))
            if e.get("open"):
                v = e["open"]
                lines.append("- **Open:** " + ("; ".join(map(str, v)) if isinstance(v, list) else str(v)))
            lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def main():
    reg = json.loads((HERE / "research_register.json").read_text(encoding="utf-8"))
    md_path = HERE / "RESEARCH_REGISTER.md"
    if "--write" in sys.argv:
        md_path.write_text(render(reg), encoding="utf-8")
    ids = [e["id"] for e in reg["entries"]]
    dup = [i for i, n in collections.Counter(ids).items() if n > 1]
    md_ids = re.findall(r"^### (.+)$", md_path.read_text(encoding="utf-8"), re.M)
    problems = []
    if dup:
        problems.append(f"duplicate IDs in JSON: {dup}")
    if set(ids) != set(md_ids) or len(md_ids) != len(set(md_ids)):
        problems.append(f"JSON and Markdown differ: only in JSON {sorted(set(ids) - set(md_ids))[:5]}, "
                        f"only in Markdown {sorted(set(md_ids) - set(ids))[:5]}")
    if md_path.read_text(encoding="utf-8") != render(reg):
        problems.append("RESEARCH_REGISTER.md is not the rendering of the JSON; run with --write")
    print(f"{len(ids)} entries; " + ("; ".join(problems) if problems else "JSON and Markdown agree"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
