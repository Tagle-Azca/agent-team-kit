#!/usr/bin/env python3
"""Connect linked files in the Obsidian vault to their notes.

- One run note per AgentTeam run (current + archived), linked up to its area or
  project index, linking down to every report in the run, and to the run it continues.
- A generated "Files" list in each index note for the folders linked next to it
  (docs, standards, handoff, skills, ...).

Safe to re-run: it only rewrites run notes it generated and the marked blocks in
index notes. Usage: python3 ~/.claude/agentteam/vault-sync.py
"""
import os
import re
import time

HOME = os.path.expanduser("~")
VAULT = os.path.expanduser(os.environ.get("AGENTTEAM_VAULT", os.path.join(HOME, "Documents", "Projects")))
SEARCH_ROOT = os.path.join(HOME, "Documents")
SKIP_DIRS = {"node_modules", ".git", ".next", "build", "dist", ".dart_tool", "Library", ".obsidian"}
INDEX_TYPES = {"project", "area", "tools"}
GENERATED = "generated: vault-sync"
BAD_NAME_CHARS = re.compile(r'[#|^\[\]:\\/*"<>?]')


# ---------------------------------------------------------------- helpers

def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write_if_changed(path, text):
    if read(path) != text:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return True
    return False


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
    return out


def tilde(path):
    return "~" + path[len(HOME):] if path.startswith(HOME) else path


def untilde(path):
    return HOME + path[1:] if path.startswith("~") else path


def md_files(folder):
    found = []
    for root, dirs, files in os.walk(folder, followlinks=True):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        found += [os.path.join(root, f) for f in sorted(files) if f.endswith(".md")]
    return found


def link(vault_path, alias=None):
    target = os.path.relpath(vault_path, VAULT)[:-3]  # drop .md
    return "[[%s|%s]]" % (target, alias) if alias else "[[%s]]" % target


def replace_block(text, name, body):
    start, end = "<!-- vault-sync:%s -->" % name, "<!-- /vault-sync:%s -->" % name
    block = "%s\n%s\n%s" % (start, body, end) if body else ""
    if start in text:
        return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, text, flags=re.S)
    return text.rstrip("\n") + ("\n\n" + block + "\n" if block else "\n")


# ---------------------------------------------------------------- vault scan

def scan_vault():
    """Index notes ({path, title, repo, type}) and symlinks (vault path -> real target)."""
    indexes, links = [], {}
    for root, dirs, files in os.walk(VAULT):  # does not follow symlinks
        dirs[:] = [d for d in dirs if d != ".obsidian"]
        for d in list(dirs) + files:
            p = os.path.join(root, d)
            if os.path.islink(p):
                links[p] = os.path.realpath(p)
        dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(root, d))]
        for f in files:
            if f.endswith(".md"):
                p = os.path.join(root, f)
                fm = frontmatter(read(p))
                if fm.get("type") in INDEX_TYPES:
                    indexes.append({"path": p, "title": f[:-3], "type": fm["type"],
                                    "repo": untilde(fm["repo"]) if fm.get("repo") else None})
    return indexes, links


def best_index(indexes, path):
    best, best_len = None, -1
    for ix in indexes:
        r = ix["repo"]
        if r and (path == r or path.startswith(r + os.sep)) and len(r) > best_len:
            best, best_len = ix, len(r)
    return best


def find_agentteam_roots():
    roots = []
    for root, dirs, _ in os.walk(SEARCH_ROOT):
        if os.path.realpath(root).startswith(os.path.realpath(VAULT)):
            dirs[:] = []
            continue
        if ".agentteam" in dirs:
            roots.append(os.path.join(root, ".agentteam"))
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if root.count(os.sep) - SEARCH_ROOT.count(os.sep) >= 4:
            dirs[:] = []
    return roots


# ---------------------------------------------------------------- runs

def run_info(run_dir, files):
    ledger = read(os.path.join(run_dir, "LEDGER.md"))
    info = {"id": None, "request": "", "status": "", "continues": None}
    m = re.search(r"^\**Run ID:?\**:?\s*(\S+)", ledger, re.M)
    if m:
        info["id"] = m.group(1).strip("*`")
    m = re.search(r"^\**Request:?\**:?\s*(.+)", ledger, re.M)
    if m:
        info["request"] = m.group(1).strip()
    m = re.search(r"^\**Final state:?\**:?\s*\**(PASS|FAIL|BLOCKED)", ledger, re.M | re.I)
    if m:
        info["status"] = m.group(1).upper()
    m = re.search(r"^\**Continues:?\**:?\s*(\S+)", ledger, re.M)
    if m and not m.group(1).lower().startswith("none"):
        info["continues"] = m.group(1).strip("*`")

    if not info["request"]:
        for name in ("PLAN.md", "BRIEF.md", "IDEA.md"):
            m = re.search(r"^#+\s*(.+)", read(os.path.join(run_dir, name)), re.M)
            if m:
                info["request"] = m.group(1).strip()
                break
    if not info["status"]:
        for f in files:
            if re.search(r"(REVIEW|MANAGER)", os.path.basename(f)):
                found = re.findall(r"Status:\**\s*\**(PASS|FAIL|BLOCKED)", read(f))
                if found:
                    info["status"] = found[-1]
    return info


def run_date(run_dir, run_id):
    for s in (run_id or "", os.path.basename(run_dir)):
        m = re.search(r"(20\d\d)-?(\d\d)-?(\d\d)", s)
        if m:
            return "-".join(m.groups())
    return time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(run_dir)))


def run_title(run_dir, info):
    if info["id"]:
        slug = re.sub(r"^[\dTZ:-]+", "", info["id"]).strip("-_")
        if slug:
            return slug.replace("-", " ").replace("_", " ")
    t = info["request"]
    t = re.sub(r"^(PLAN|Brief)\s*[—:-]*\s*", "", t, flags=re.I)
    t = re.sub(r"\(.*?\)", "", t)
    t = BAD_NAME_CHARS.sub(" ", t)
    words = t.split()[:7]
    return " ".join(words) if words else os.path.basename(run_dir)


def pick_area(indexes, project_ix, run_dir, files):
    """For a run started in a hub folder, use the one child area its reports mention."""
    if project_ix["type"] != "project":
        return project_ix
    children = [ix for ix in indexes if ix["repo"] and ix is not project_ix
                and ix["repo"].startswith(project_ix["repo"] + os.sep)]
    text = "\n".join(read(f) for f in files)
    hits = [c for c in children if os.path.basename(c["repo"]) in text]
    return hits[0] if len(hits) == 1 else project_ix


def sync_runs(indexes, links):
    by_target = {t: p for p, t in links.items()}
    notes = {}  # note path -> dict
    id_to_name = {}

    for root in find_agentteam_roots():
        real_root = os.path.realpath(root)
        owner = best_index(indexes, os.path.dirname(real_root))
        if not owner:
            continue
        vault_root = by_target.get(real_root)
        if not vault_root:  # create the Runs link next to the owning index
            folder = os.path.dirname(owner["path"])
            vault_root = os.path.join(folder, "Runs")
            if os.path.lexists(vault_root):
                vault_root += " " + os.path.basename(os.path.dirname(real_root))
            os.symlink(real_root, vault_root)
            links[vault_root] = real_root

        run_dirs = [real_root] + sorted(
            os.path.join(real_root, "archive", d)
            for d in os.listdir(os.path.join(real_root, "archive"))
            if os.path.isdir(os.path.join(real_root, "archive", d))
        ) if os.path.isdir(os.path.join(real_root, "archive")) else [real_root]

        for run_dir in run_dirs:
            if run_dir == real_root:
                files = [f for f in md_files(run_dir) if "/archive/" not in f[len(real_root):]]
            else:
                files = md_files(run_dir)
            if not files:
                continue
            info = run_info(run_dir, files)
            area = pick_area(indexes, owner, run_dir, files)
            date = run_date(run_dir, info["id"])
            name = "Run %s %s" % (date, run_title(run_dir, info))
            name = BAD_NAME_CHARS.sub(" ", name).strip()
            note_path = os.path.join(os.path.dirname(area["path"]), "Run notes", name + ".md")
            vault_files = [(vault_root + f[len(real_root):], os.path.relpath(f, run_dir)[:-3]) for f in files]
            notes[note_path] = {"name": name, "date": date, "area": area, "info": info,
                                "files": vault_files, "run_dir": run_dir}
            if info["id"]:
                id_to_name[info["id"]] = name

    changes = {}  # run id -> change note names (written by AgentTeam's vault-note step)
    for ix in indexes:
        for f in md_files(os.path.join(os.path.dirname(ix["path"]), "Changes")):
            run_id = frontmatter(read(f)).get("run")
            if run_id:
                changes.setdefault(run_id, []).append(os.path.basename(f)[:-3])

    written = 0
    for note_path, n in sorted(notes.items()):
        info = n["info"]
        lines = ["---", "type: run", GENERATED, "date: %s" % n["date"],
                 "area: %s" % n["area"]["title"], "status: %s" % info["status"],
                 "run: %s" % (info["id"] or os.path.basename(n["run_dir"])), "---",
                 "Up: [[%s]]" % n["area"]["title"]]
        if info["continues"] and info["continues"] in id_to_name:
            lines.append("Continues: [[%s]]" % id_to_name[info["continues"]])
        for c in changes.get(info["id"] or "", []):
            lines.append("Change note: [[%s]]" % c)
        lines += ["", "**Request:** %s" % (info["request"] or "—"), "", "## Files"]
        lines += ["- " + link(f, label) for f, label in n["files"]]
        written += write_if_changed(note_path, "\n".join(lines) + "\n")

    # Remove run notes generated earlier whose run is gone
    removed = 0
    for ix in indexes:
        folder = os.path.join(os.path.dirname(ix["path"]), "Run notes")
        if os.path.isdir(folder):
            for f in os.listdir(folder):
                p = os.path.join(folder, f)
                if p not in notes and GENERATED in read(p):
                    os.remove(p)
                    removed += 1

    # Runs list in each index note, newest first
    for ix in indexes:
        mine = sorted((n for n in notes.values() if n["area"] is ix), key=lambda n: n["date"], reverse=True)
        body = "\n".join("- [[%s]]%s" % (n["name"], " · " + n["info"]["status"] if n["info"]["status"] else "")
                         for n in mine)
        text = read(ix["path"])
        new = replace_block(text, "runs", ("## Runs\n" + body) if body else "")
        write_if_changed(ix["path"], new)
    return len(notes), written, removed


# ---------------------------------------------------------------- linked folders

def sync_files(indexes, links):
    """List the files of non-run linked folders in the index note next to them."""
    by_folder = {}
    for vpath, target in links.items():
        if os.path.basename(target) == ".agentteam" or not os.path.isdir(vpath):
            continue
        by_folder.setdefault(os.path.dirname(vpath), []).append(vpath)
    count = 0
    for ix in indexes:
        groups = []
        for vpath in sorted(by_folder.get(os.path.dirname(ix["path"]), [])):
            files = md_files(vpath)
            if not files:
                continue
            groups.append("### %s" % os.path.basename(vpath))
            for f in files:
                rel = os.path.relpath(f, vpath)
                # Collapse the long synced-skills id folder for readability
                rel = re.sub(r"^synced/[0-9a-f_-]{30,}/", "synced/", rel)
                groups.append("- " + link(f, rel[:-3]))
                count += 1
        body = ("## Files\n" + "\n".join(groups)) if groups else ""
        write_if_changed(ix["path"], replace_block(read(ix["path"]), "files", body))
    return count


if __name__ == "__main__":
    if not os.path.isdir(VAULT):
        raise SystemExit("vault not found: %s" % VAULT)
    indexes, links = scan_vault()
    runs, written, removed = sync_runs(indexes, links)
    files = sync_files(indexes, links)
    print("runs: %d (%d updated, %d removed) · linked files: %d" % (runs, written, removed, files))
