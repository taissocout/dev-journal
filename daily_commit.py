#!/usr/bin/env python3
"""
daily_commit.py
Registra o que você estudou/fez hoje e faz commit automático.
Uso: python daily_commit.py "Studied SQL injection lab, fixed XSS in bank-api"
      python daily_commit.py  (abre modo interativo)
"""
import subprocess, sys, os
from pathlib import Path
from datetime import datetime

REPO_PATH = Path.home() / "dev-journal"
JOURNAL_FILE = REPO_PATH / "journal.md"
LOG_FILE = REPO_PATH / "log.txt"

def run(cmd, cwd=REPO_PATH):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=str(cwd))

def ok(m):   print(f"\033[32m[OK]\033[0m {m}", flush=True)
def info(m): print(f"\033[36m[--]\033[0m {m}", flush=True)
def erro(m): print(f"\033[31m[XX]\033[0m {m}", flush=True)

def setup_repo():
    """Cria o repo local se não existir."""
    if not REPO_PATH.exists():
        REPO_PATH.mkdir(parents=True)
        info(f"Criando repo em {REPO_PATH}")

        # README
        (REPO_PATH / "README.md").write_text("""# dev-journal

Daily learning log — consistency is the skill.

Tracking study sessions, labs, projects, and progress.

---

> *Small steps every day beat big steps sometimes.*
""")

        # journal.md inicial
        JOURNAL_FILE.write_text("""# Journal

""")

        # log.txt
        LOG_FILE.write_text("")

        run("git init", cwd=REPO_PATH)
        run("git branch -M main", cwd=REPO_PATH)
        run("git add .", cwd=REPO_PATH)
        run('git commit -m "chore: initialize dev-journal"', cwd=REPO_PATH)
        ok("Repo inicializado!")
        print()
        print("  Agora crie o repo no GitHub e rode:")
        print("  git remote add origin https://github.com/taissocout/dev-journal.git")
        print("  git push -u origin main")
        print()
        return False
    return True

def get_entry():
    """Pega a entrada do usuário."""
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:])

    print()
    print("\033[1;35m╔══════════════════════════════════════╗")
    print("║       dev-journal · daily commit     ║")
    print("╚══════════════════════════════════════╝\033[0m")
    print()
    print("O que você fez/estudou hoje?")
    print("(pode ser curto — ex: 'Studied XSS lab, reviewed OWASP A03')")
    print()
    entry = input("  > ").strip()
    if not entry:
        erro("Entrada vazia. Abortando.")
        sys.exit(1)
    return entry

def commit(entry):
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M")
    weekday = now.strftime("%A")

    # Append ao journal.md
    with open(JOURNAL_FILE, "a", encoding="utf-8") as f:
        f.write(f"## {date_str} · {weekday}\n\n")
        f.write(f"- {entry}\n\n")

    # Append ao log.txt (linha simples para histórico)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{date_str} {time_str} | {entry}\n")

    # Git add + commit
    run("git add .")
    msg = f"log({date_str}): {entry[:72]}"
    r = run(f'git commit -m "{msg}"')

    if r.returncode == 0:
        ok(f"Committed: {msg}")
    else:
        erro(f"Commit falhou: {r.stderr[:80]}")
        return False

    # Push
    info("Pushing...")
    r2 = run("git push origin main")
    if r2.returncode == 0:
        ok("✅ Pushed → github.com/taissocout/dev-journal")
        ok(f"Streak mantido! {date_str} {time_str}")
    else:
        erro(f"Push falhou: {r2.stderr[:80]}")
        info("Tente: git push origin main")

    return True

def show_streak():
    """Mostra os últimos 7 dias do log."""
    if not LOG_FILE.exists():
        return
    lines = LOG_FILE.read_text().strip().split("\n")
    if not lines or lines == [""]:
        return
    print()
    info("Últimas entradas:")
    for line in lines[-7:]:
        print(f"   {line}")

def main():
    ready = setup_repo()
    if not ready:
        return

    entry = get_entry()
    commit(entry)
    show_streak()

if __name__ == "__main__":
    main()
