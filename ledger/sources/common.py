"""Shared source-adapter helpers and constants.

These are the filesystem-safety primitives and candidate constants that both the
filesystem adapter and the inventory-policy adapter rely on. Nothing here decides
canonical identity.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Iterable

README_CANDIDATES = [
    "README.md",
    "Readme.md",
    "readme.md",
    "README.txt",
    "Readme.txt",
    "readme.txt",
]

SIDECAR_CANDIDATES = [
    ".project-ledger.json",
    "project-ledger.json",
]

CODE_EXTENSIONS = {
    ".c",
    ".cpp",
    ".cs",
    ".go",
    ".java",
    ".js",
    ".jsx",
    ".mjs",
    ".ps1",
    ".py",
    ".rb",
    ".rs",
    ".sh",
    ".sql",
    ".ts",
    ".tsx",
}

SPECIAL_FILES = {
    "AGENTS.md",
    "Cargo.toml",
    "MOC.md",
    "PRD.md",
    "README.md",
    "docker-compose.yml",
    "docker-compose.yaml",
    "environment.yml",
    "go.mod",
    "package.json",
    "pyproject.toml",
    "requirements.txt",
}

DEFAULT_EXCLUDES = {
    ".git",
    ".idea",
    ".mypy_cache",
    ".obsidian",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    ".vscode",
    "__pycache__",
    "node_modules",
    "venv",
}


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object.")
    return data


def resolve_path(raw_path: str, config_dir: Path) -> Path:
    expanded = os.path.expandvars(os.path.expanduser(raw_path))
    path = Path(expanded)
    if not path.is_absolute():
        path = (config_dir / path).resolve()
    return path.resolve()


def safe_path_exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        return False


def safe_path_is_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


def safe_path_is_file(path: Path) -> bool:
    try:
        return path.is_file()
    except OSError:
        return False


def safe_path_is_symlink(path: Path) -> bool:
    try:
        return path.is_symlink()
    except OSError:
        return False


def iter_shallow_files(directory: Path, ignore_names: set[str], max_depth: int = 1) -> Iterable[Path]:
    try:
        for child in directory.iterdir():
            if child.name in ignore_names:
                continue
            try:
                if child.is_file():
                    yield child
                    continue
                if child.is_dir() and not child.is_symlink() and max_depth >= 1:
                    for nested in child.iterdir():
                        if nested.name in ignore_names:
                            continue
                        if safe_path_is_file(nested):
                            yield nested
            except OSError:
                continue
    except OSError:
        return


def find_first_existing(directory: Path, candidates: Iterable[str]) -> Path | None:
    for name in candidates:
        candidate = directory / name
        try:
            if candidate.exists():
                return candidate
        except OSError:
            continue
    return None


_PROJECT_LEDGER_SELF_EXCLUDES = {
    "build",
    "dist",
    "output",
    "project_ledger.egg-info",
    "state",
}


def merge_exclude_names(root_cfg: dict, defaults: dict) -> set[str]:
    exclude_names = set(DEFAULT_EXCLUDES)
    exclude_names.update(defaults.get("exclude_names", []))
    exclude_names.update(root_cfg.get("exclude_names", []))
    return exclude_names


def effective_candidate_excludes(directory: Path, root_cfg: dict, defaults: dict) -> set[str]:
    exclude_names = merge_exclude_names(root_cfg, defaults)
    if safe_path_is_file(directory / "build_ledger.py") and safe_path_is_file(
        directory / "ledger" / "__init__.py"
    ):
        exclude_names.update(_PROJECT_LEDGER_SELF_EXCLUDES)
    return exclude_names


def infer_storage_scope(directory: Path, canonical_url: str) -> str:
    normalized = str(directory).lower()
    cloud_markers = ("onedrive", "dropbox", "google drive", "drive", "icloud")
    if any(marker in normalized for marker in cloud_markers):
        return "shared"
    if canonical_url:
        return "shared"
    return "local"


def load_sidecar(sidecar_path: Path | None) -> dict:
    if not sidecar_path:
        return {}
    from ..sidecar import validate_sidecar_file

    envelope, accepted = validate_sidecar_file(sidecar_path)
    result = dict(accepted)
    if envelope["issues"]:
        result["_sidecar_error"] = "; ".join(
            str(issue.get("detail") or issue.get("code") or "invalid sidecar")
            for issue in envelope["issues"]
        )
    if envelope.get("warnings"):
        result["_stale_sidecar"] = bool(envelope.get("stale"))
        result["_sidecar_warnings"] = [
            str(w.get("detail") or w.get("code") or "stale_sidecar")
            for w in envelope["warnings"]
        ]
    return result


_HTML_HEADING_RE = re.compile(r"^<h[1-6]\b[^>]*>(.*?)</h[1-6]>$", re.IGNORECASE)
_HTML_TAG_NAMES = (
    "a|abbr|article|aside|b|bdi|bdo|blockquote|body|br|button|caption|center|cite|code|"
    "col|colgroup|dd|del|details|dfn|div|dl|dt|em|figcaption|figure|font|footer|h[1-6]|"
    "head|header|hr|html|i|iframe|img|ins|kbd|li|link|main|mark|meta|nav|noscript|ol|p|"
    "path|picture|pre|q|s|samp|script|section|small|source|span|strike|strong|style|sub|"
    "summary|sup|svg|table|tbody|td|tfoot|th|thead|title|tr|tt|u|ul|var|video|wbr"
)
_HTML_TAG_RE = re.compile(
    rf"<!--.*?-->|</?(?:{_HTML_TAG_NAMES})(?:\s[^>]*)?/?>",
    re.IGNORECASE | re.DOTALL,
)
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
_MD_BADGE_PREFIX_RE = re.compile(
    r"^(?:(?:\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)|!\[[^\]]*\]\([^)]*\))\s*)+"
)
_EMPTY_MD_LINK_PREFIX_RE = re.compile(r"^(?:\[\s*\]\([^)]*\)\s*)+")
_GENERIC_README_TITLES = frozenset({"directory summary"})


def clean_markdown_inline(raw: str) -> str:
    """Strip Markdown links, real HTML tags, and emphasis while preserving code/snake_case."""
    code_spans: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        idx = len(code_spans)
        code_spans.append(match.group(1))
        return f"\ue000CODE{idx}\ue001"

    text = _INLINE_CODE_RE.sub(_stash_code, raw)
    text = _MD_LINK_RE.sub(r"\1", text)
    text = _HTML_TAG_RE.sub("", text)
    text = re.sub(r"\*{1,3}([^*\n]+?)\*{1,3}", r"\1", text)
    text = re.sub(r"(?<!\w)\*+(?=\w)|(?<=\w)\*+(?!\w)", "", text)
    text = re.sub(r"(?<!\w)_{1,2}([^_\n]+?)_{1,2}(?![\w(])", r"\1", text)
    text = text.replace("`", "")
    for idx, span in enumerate(code_spans):
        text = text.replace(f"\ue000CODE{idx}\ue001", span)
    return re.sub(r"\s+", " ", text).strip()


_clean_readme_inline = clean_markdown_inline


def _decode_readme_text(readme_path: Path) -> str:
    raw_bytes = readme_path.read_bytes()
    if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw_bytes.decode("utf-16", errors="replace")
    else:
        text = raw_bytes.decode("utf-8-sig", errors="replace")
    return text.replace("\x00", "")


def parse_readme_summary(readme_path: Path | None) -> tuple[str, str]:
    if not readme_path:
        return "", ""
    try:
        lines = _decode_readme_text(readme_path).splitlines()
    except OSError:
        return "", ""

    title = ""
    description = ""
    in_comment = False
    in_fence = False
    for raw in lines[:120]:
        line = raw.strip()
        if not line:
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if line.startswith("<!--"):
            if "-->" not in line:
                in_comment = True
            continue
        if line.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or line.startswith("---"):
            continue
        html_heading = _HTML_HEADING_RE.match(line)
        if html_heading:
            cand = _clean_readme_inline(html_heading.group(1))
            if not title and cand and cand.casefold() not in _GENERIC_README_TITLES:
                title = cand
            continue
        if line.startswith("#"):
            cand = _clean_readme_inline(line.lstrip("#"))
            if not title and cand and cand.casefold() not in _GENERIC_README_TITLES:
                title = cand
            continue
        cleaned = _MD_BADGE_PREFIX_RE.sub("", line).strip()
        cleaned = _HTML_TAG_RE.sub("", cleaned).strip()
        cleaned = _EMPTY_MD_LINK_PREFIX_RE.sub("", cleaned).strip()
        cleaned = _MD_BADGE_PREFIX_RE.sub("", cleaned).strip()
        if not cleaned or cleaned.startswith(("[![", "![")):
            continue
        cleaned = _clean_readme_inline(cleaned)
        if not cleaned:
            continue
        if not title:
            if cleaned.casefold() not in _GENERIC_README_TITLES:
                title = cleaned
            continue
        description = cleaned
        break
    return title[:160], description[:240]