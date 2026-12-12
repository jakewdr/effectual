from pathlib import Path

RESET: str = "\033[0m"
RED: str = "\033[31m"
YELLOW: str = "\033[33m"
BLUE: str = "\033[34m"
LIGHT_MAGENTA: str = "\033[95m"


def fileColor(filePath: Path) -> str:
    """Creates a yellow string with the size of a file

    Args:
        filePath (Path): Path to the file

    Returns:
        str: Output string
    """
    return f"{YELLOW}{round(filePath.stat().st_size / 1024, 1)}kB{RESET}"


def tagColor(nameOfTag: str) -> str:
    """Creates a blue tag with uppercase letters and squared brackets

    Args:
        nameOfTag (str): What the tag should be called

    Returns:
        str: Output string
    """
    return f"{BLUE}[{nameOfTag.upper()}]{RESET}"


def errorColor(errorString: str) -> str:
    """Makes an error string red

    Args:
        errorString (str):

    Returns:
        str: Output string
    """
    return f"{RED}{errorString}{RESET}"


def folderColor(sizeOfFolder: int) -> str:
    """Writes out the size of a folder

    Args:
        sizeOfFolder (int): Size of the folder in bytes

    Returns:
        str: Output string
    """
    return f"{YELLOW}{round((sizeOfFolder / 1024), 3)}kB{RESET}"


def completeColor(completeString: str) -> str:
    """Makes a string light magenta

    Args:
        completeString (str): String to be shown at end of process

    Returns:
        str: Output string
    """
    return f"{LIGHT_MAGENTA}{completeString}{RESET}"
