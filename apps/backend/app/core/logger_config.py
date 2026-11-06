import logging
import sys
from copy import copy
from datetime import datetime
from pathlib import Path

from uvicorn.logging import ColourizedFormatter


class ColoredFormatter(ColourizedFormatter):
    def __init__(self):
        super().__init__(
            "%(levelprefix)s%(asctime)s : [%(name)s]: %(message)s",
            use_colors=True,
        )

    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created)
        return dt.strftime("%d/%m/%Y %H:%M:%S:%f")[:-3]

    def should_use_colors(self):
        return True

    def formatMessage(self, record: logging.LogRecord) -> str:
        recordcopy = copy(record)
        levelname = recordcopy.levelname

        if self.use_colors:
            levelname = self.color_level_name(levelname, recordcopy.levelno)

        recordcopy.levelprefix = f"{levelname}: "

        if recordcopy.name.startswith("uvicorn"):
            recordcopy.name = f"\033[1m{recordcopy.name}\033[0m"

        return logging.Formatter.formatMessage(self, recordcopy)


class FileFormatter(logging.Formatter):
    def __init__(self):
        super().__init__("%(levelname)s: %(asctime)s : [%(name)s]: %(message)s")

    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created)
        return dt.strftime("%d/%m/%Y %H:%M:%S:%f")[:-3]


def enable_windows_ansi() -> None:
    if sys.platform != "win32":
        return

    import ctypes

    kernel32 = ctypes.windll.kernel32
    output_handle = kernel32.GetStdHandle(-11)
    mode = ctypes.c_ulong()

    if kernel32.GetConsoleMode(output_handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(output_handle, mode.value | 0x0004)


def setup_logging(level: int = logging.INFO):
    """Initializes project-wide colored console and file logging."""
    enable_windows_ansi()

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.handlers = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(ColoredFormatter())
    root_logger.addHandler(console_handler)

    # File handler
    log_dir = Path(__file__).resolve().parents[2] / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_filename = datetime.now().strftime("%d-%m-%Y.log")
    file_handler = logging.FileHandler(
        log_dir / log_filename,
        mode="a",
        encoding="utf-8",
    )
    file_handler.setFormatter(FileFormatter())
    root_logger.addHandler(file_handler)

    # Configure Uvicorn loggers
    uvicorn_loggers = ["uvicorn", "uvicorn.error", "uvicorn.access"]

    for logger_name in uvicorn_loggers:
        target_logger = logging.getLogger(logger_name)
        target_logger.handlers = []
        target_logger.propagate = True
