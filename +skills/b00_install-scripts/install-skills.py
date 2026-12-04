#!/usr/bin/env python3
"""
Install skills from +skills to a target directory (.agents/skills, .kiro/skills, etc.).

Usage:
    python +skills/b00_install-scripts/install-skills.py [--target PATH] [--dry-run]
"""

import os
import sys
import re
import shutil
import argparse
from pathlib import Path

EXCLUDE_PATTERNS = [
    r'^\.gitkeep$',
    r'^!_.*',
    r'^SKILL_.*',
    r'^__pycache__$',
    r'.*\.pyc$',
]

def should_exclude(name: str) -> bool:
    for pattern in EXCLUDE_PATTERNS:
        if re.match(pattern, name):
            return True
    return False

def extract_skill_name(skill_md_path: Path) -> str:
    content = skill_md_path.read_text(encoding='utf-8')
    match = re.search(r'^---\r?\n(.*?)\r?\n---', content, re.DOTALL)
    if not match:
        return ""
    frontmatter = match.group(1)
    name_match = re.search(r'^name:\s*([^\r\n#]+)', frontmatter, re.MULTILINE)
    if name_match:
        return name_match.group(1).strip()
    return ""

def sync_directory(src: Path, dst: Path, dry_run: bool = False):
    """Recursively copy files from src to dst, excluding patterns and removing obsolete files."""
    if not dst.exists():
        if not dry_run:
            dst.mkdir(parents=True, exist_ok=True)

    src_entries = {p.name: p for p in src.iterdir() if not should_exclude(p.name)}

    # Remove obsolete files/dirs in destination if not in src
    if dst.exists():
        for dst_child in dst.iterdir():
            if dst_child.name not in src_entries and not should_exclude(dst_child.name):
                if not dry_run:
                    if dst_child.is_dir():
                        shutil.rmtree(dst_child)
                    else:
                        dst_child.unlink()
                print(f"  [-] Removed obsolete: {dst_child.name}")

    for name, src_child in src_entries.items():
        dst_child = dst / name
        if src_child.is_dir():
            sync_directory(src_child, dst_child, dry_run=dry_run)
        else:
            if not dst_child.exists() or src_child.stat().st_mtime > dst_child.stat().st_mtime or src_child.stat().st_size != dst_child.stat().st_size:
                if not dry_run:
                    dst_child.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_child, dst_child)
                print(f"  [+] Copied: {src_child.name} -> {dst_child}")

def install_skills(repo_root: Path, target_dir: Path, dry_run: bool = False):
    plus_skills = repo_root / "+skills"
    if not plus_skills.exists():
        print(f"Error: +skills directory not found at {plus_skills}")
        sys.exit(1)

    print(f"Installing skills from {plus_skills} to {target_dir}...")
    if dry_run:
        print("Mode: DRY RUN (no changes will be written)")

    installed = []

    # Iterate through b[0-9]* directories
    for folder in sorted(plus_skills.iterdir()):
        if not folder.is_dir():
            continue
        if not re.match(r'^b[0-9]+', folder.name):
            continue

        skill_md = folder / "SKILL.md"
        if not skill_md.exists():
            continue

        skill_name = extract_skill_name(skill_md)
        if not skill_name:
            print(f"Warning: Could not parse skill name in {skill_md}, skipping.")
            continue

        dst_skill_dir = target_dir / skill_name
        print(f"\n* Syncing {folder.name} -> {skill_name}")
        sync_directory(folder, dst_skill_dir, dry_run=dry_run)
        installed.append((folder.name, skill_name, dst_skill_dir))

    print(f"\nFinished syncing {len(installed)} skills to {target_dir}.")
    return installed

def main():
    parser = argparse.ArgumentParser(description="Install skills to target directory")
    parser.add_argument("--target", "-t", default=".agents/skills", help="Target skills directory (default: .agents/skills)")
    parser.add_argument("--dry-run", "-n", action="store_true", help="Preview sync without writing changes")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent.parent
    target_path = Path(args.target)
    if not target_path.is_absolute():
        target_path = repo_root / target_path

    install_skills(repo_root, target_path, dry_run=args.dry_run)

if __name__ == "__main__":
    main()
