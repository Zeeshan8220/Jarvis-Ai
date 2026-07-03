import os
import shutil
import subprocess
import threading
from config import USER_NAME

_HOME = os.path.expanduser("~")

_PATH_MAP = {
    "desktop":   os.path.join(_HOME, "Desktop"),
    "downloads": os.path.join(_HOME, "Downloads"),
    "documents": os.path.join(_HOME, "Documents"),
    "music":     os.path.join(_HOME, "Music"),
    "pictures":  os.path.join(_HOME, "Pictures"),
    "videos":    os.path.join(_HOME, "Videos"),
    "home":      _HOME,
}


def _resolve_path(path: str) -> str:
    return _PATH_MAP.get(path.lower().strip(), path)


def open_folder(path: str) -> str:
    real = _resolve_path(path)
    try:
        subprocess.Popen(["explorer", real])
        return f"Opening {path} folder, {USER_NAME}."
    except Exception as e:
        return f"Could not open folder, {USER_NAME}. {e}"


def create_file(filename: str, location: str = "desktop") -> str:
    folder = _resolve_path(location)
    full   = os.path.join(folder, filename)
    try:
        os.makedirs(folder, exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write("")
        return f"Created '{filename}' at {folder}, {USER_NAME}."
    except Exception as e:
        return f"Could not create file, {USER_NAME}. {e}"


def _walk_search(root: str, target_lower: str, results: list, limit: int = 20):
    """Search a directory tree for files matching target name."""
    try:
        for dirpath, dirnames, filenames in os.walk(root):
            # Skip system/protected dirs
            basename = os.path.basename(dirpath)
            if basename in ("$Recycle.Bin", "System Volume Information",
                            "Windows", "ProgramData", "Recovery", "Program Files",
                            "Program Files (x86)", "AppData",
                            "__pycache__", ".git", "node_modules", "venv"):
                dirnames.clear()
                continue
            for name in filenames + dirnames:
                if target_lower in name.lower():
                    full = os.path.join(dirpath, name)
                    if full not in results:
                        results.append(full)
                        if len(results) >= limit:
                            return
            if len(results) >= limit:
                return
    except (PermissionError, OSError):
        pass


def search_file(filename: str) -> str:
    target = filename.strip()
    if not target:
        return f"Please specify a file name to search, {USER_NAME}."

    target_lower = target.lower()
    results = []
    lock = threading.Lock()

    # User profile directories first (fast)
    priority_dirs = [
        _PATH_MAP["desktop"],
        _PATH_MAP["downloads"],
        _PATH_MAP["documents"],
    ]
    for d in priority_dirs:
        _walk_search(d, target_lower, results)

    if not results:
        # Then search user home (slower)
        _walk_search(_HOME, target_lower, results)

    if not results:
        # Last resort: whole C drive (skip system dirs)
        for root in ["C:\\Users"]:
            _walk_search(root, target_lower, results, limit=10)

    if not results:
        return f"Could not find '{target}' on this computer, {USER_NAME}."

    lines = [f"Found {len(results)} result(s) for '{target}', {USER_NAME}:\n"]
    for i, f in enumerate(results[:15], 1):
        lines.append(f"{i}. {f}")
    return "\n".join(lines)


def delete_file(filename: str) -> str:
    result = search_file(filename)
    if "Could not find" in result:
        return result
    lines = result.split("\n")
    target = None
    for line in lines:
        if line.strip().startswith("1."):
            target = line.strip()[2:].strip()
            break
    if not target or not os.path.exists(target):
        return f"File not found for deletion, {USER_NAME}."
    try:
        if os.path.isdir(target):
            shutil.rmtree(target)
        else:
            os.remove(target)
        return f"Deleted '{target}', {USER_NAME}."
    except Exception as e:
        return f"Could not delete file, {USER_NAME}. {e}"
