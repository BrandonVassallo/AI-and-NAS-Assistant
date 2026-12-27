"""Make Docker, Ollama and SearXNG start automatically.

Run once, after all three are installed:
    Windows:  python autostart.py
    Ubuntu:   python3 autostart.py     (without sudo; it asks when needed)
"""
import os
import platform
import subprocess
import sys
from pathlib import Path

# Folder that holds docker-compose.yml
SEARXNG_DIR = Path.home() / "searxng"
# Name used for this user's Windows startup entries
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def run(command, cwd=None):
    """Show a command, run it, and report whether it worked.

    Args:
        command: The program and its arguments, as a list.
        cwd: Folder to run it in, or None for the current one.

    Returns:
        True if the command succeeded.
    """
    print(">", " ".join(command))
    try:
        subprocess.run(command, cwd=cwd, check=True)
        return True
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"  Failed: {error}")
        return False


def find_first(paths):
    """Return the first path that exists, or None.

    Args:
        paths: Possible locations of a file.
    """
    return next((path for path in paths if path.is_file()), None)


def add_windows_startup(name, program):
    """Start a program when the current user signs in to Windows.

    Args:
        name: Label for the startup entry.
        program: Path to the program.
    """
    import winreg  # only exists on Windows

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, name, 0, winreg.REG_SZ, f'"{program}"')
    print(f"{name}: will start at sign-in.")


def setup_windows():
    """Add startup entries for Docker Desktop and Ollama.

    Returns:
        True if both programs were handled.
    """
    local = Path(os.environ["LOCALAPPDATA"])
    program_files = Path(os.environ["ProgramFiles"])
    shortcut = Path(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu",
                    "Programs", "Startup", "Ollama.lnk")
    success = True

    docker = find_first([
        local / "Programs" / "DockerDesktop" / "Docker Desktop.exe",  # per-user install
        program_files / "Docker" / "Docker" / "Docker Desktop.exe",   # all-users install
    ])
    if docker:
        add_windows_startup("Docker Desktop", docker)
    else:
        print("Docker Desktop not found. Turn on auto-start in its settings instead.")
        success = False

    ollama = find_first([local / "Programs" / "Ollama" / "ollama app.exe"])
    if shortcut.is_file():
        # Ollama's installer normally does this, so avoid starting it twice
        print("Ollama: already starts at sign-in.")
    elif ollama:
        add_windows_startup("Ollama", ollama)
    else:
        print("Ollama not found.")
        success = False
    return success


def setup_linux():
    """Enable the Docker and Ollama services so they start at boot.

    Returns:
        True if every service was enabled.
    """
    services = ["containerd.service", "docker.service", "ollama.service"]
    results = [run(["sudo", "systemctl", "enable", "--now", name]) for name in services]
    return all(results)


def start_searxng():
    """Start SearXNG; its restart policy brings it back from then on.

    Returns:
        True if the container started.
    """
    if not (SEARXNG_DIR / "docker-compose.yml").is_file():
        print(f"No docker-compose.yml in {SEARXNG_DIR}. Edit SEARXNG_DIR.")
        return False
    return run(["docker", "compose", "up", "-d"], cwd=SEARXNG_DIR)


def main():
    """Set up auto-start for whichever system this is."""
    setups = {"Windows": setup_windows, "Linux": setup_linux}
    system = platform.system()
    if system not in setups:
        sys.exit(f"Unsupported system: {system}")

    services_ok = setups[system]()
    searxng_ok = start_searxng()  # Docker must already be running
    if services_ok and searxng_ok:
        print("\nDone. Restart the machine to check it.")
    else:
        sys.exit("\nFinished with problems. See the messages above.")


if __name__ == "__main__":
    main()
