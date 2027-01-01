"""Terminal colors for the assistant. Change the look here."""
import os
import sys

# Lets older Windows consoles understand color codes
if os.name == "nt":
    os.system("")

# Color only a real terminal, and respect the NO_COLOR convention
ENABLED = sys.stdout.isatty() and "NO_COLOR" not in os.environ

GREEN = "1;32"   # bold green, for "You"
CYAN = "1;36"    # bold cyan, for "Assistant"
GRAY = "90"      # gray, for timings, searches and sources
RED = "31"       # red, for errors


def paint(text, code):
    """Wrap text in a color code.

    Args:
        text: The text to color.
        code: One of the color codes above.

    Returns:
        The colored text, or the plain text if colors are off.
    """
    return f"\033[{code}m{text}\033[0m" if ENABLED else text


def debug(text):
    """Print a background detail in gray.

    Args:
        text: The message to print.
    """
    print(paint(text, GRAY))


def error(text):
    """Print an error message in red.

    Args:
        text: The message to print.
    """
    print(paint(text, RED))
