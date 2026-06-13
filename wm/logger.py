"""Logging setup for the window manager."""

import logging
from pathlib import Path


def setup_logging(level=logging.INFO):
    """Configure logging for the window manager."""
    log_dir = Path.home() / ".local" / "share" / "ewmh-wm"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / "wm.log"
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return root_logger
