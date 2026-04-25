import os
import shutil
from pathlib import Path
from git import Repo, GitCommandError
from dotenv import load_dotenv

load_dotenv()

SUPPORTED_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".go", ".java", ".cpp", ".c", ".h",
    ".rs", ".rb", ".php", ".cs", ".swift"
}

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".venv",
    "venv", "dist", "build", ".next", "vendor"
}


def clone_repo(repo_url: str, clone_dir: str = "data/repos") -> dict:
    """
    GitHub repo clone karta hai aur saari code files ka list deta hai.

    Args:
        repo_url: GitHub repo URL (public ya private dono)
        clone_dir: Local folder jahan clone hoga

    Returns:
        dict with repo_path, files list, aur stats
    """
    repo_name = _extract_repo_name(repo_url)
    local_path = Path(clone_dir) / repo_name

    if local_path.exists():
        print(f"Repo already exists: {local_path} — pulling latest...")
        repo = Repo(local_path)
        repo.remotes.origin.pull()
    else:
        print(f"Cloning {repo_url} ...")
        local_path.mkdir(parents=True, exist_ok=True)

        github_token = os.getenv("GITHUB_TOKEN")
        if github_token and "github.com" in repo_url:
            repo_url = _inject_token(repo_url, github_token)

        try:
            Repo.clone_from(repo_url, local_path)
        except GitCommandError as e:
            shutil.rmtree(local_path, ignore_errors=True)
            raise RuntimeError(f"Clone fail hua: {e}") from e

    files = _collect_code_files(local_path)

    print(f"Done! {len(files)} code files mili")
    return {
        "repo_name": repo_name,
        "repo_path": str(local_path),
        "files": files,
        "stats": {
            "total_files": len(files),
            "by_extension": _count_by_ext(files),
        }
    }


def delete_repo(repo_name: str, clone_dir: str = "data/repos"):
    """Cloned repo ko local se delete karta hai."""
    path = Path(clone_dir) / repo_name
    if path.exists():
        shutil.rmtree(path)
        print(f"Deleted: {path}")
    else:
        print(f"Repo not found: {path}")


def _collect_code_files(repo_path: Path) -> list[str]:
    """Sirf code files collect karo, junk skip karo."""
    files = []
    for file in repo_path.rglob("*"):
        if not file.is_file():
            continue
        if any(skip in file.parts for skip in SKIP_DIRS):
            continue
        if file.suffix in SUPPORTED_EXTENSIONS:
            files.append(str(file))
    return sorted(files)


def _extract_repo_name(url: str) -> str:
    """URL se repo name nikalta hai."""
    name = url.rstrip("/").split("/")[-1]
    return name.replace(".git", "")


def _inject_token(url: str, token: str) -> str:
    """Private repo ke liye token URL mein daalta hai."""
    return url.replace("https://", f"https://{token}@")


def _count_by_ext(files: list[str]) -> dict:
    """Extension ke hisaab se files count karta hai."""
    counts = {}
    for f in files:
        ext = Path(f).suffix
        counts[ext] = counts.get(ext, 0) + 1
    return dict(sorted(counts.items(), key=lambda x: -x[1]))


if __name__ == "__main__":
    result = clone_repo("https://github.com/pallets/flask")

    print(f"\nRepo: {result['repo_name']}")
    print(f"Path: {result['repo_path']}")
    print(f"Total files: {result['stats']['total_files']}")
    print("\nFiles by extension:")
    for ext, count in result['stats']['by_extension'].items():
        print(f"  {ext}: {count} files")
    print("\nSample files:")
    for f in result['files'][:5]:
        print(f"  {f}")