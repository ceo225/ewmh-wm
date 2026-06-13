#!/usr/bin/env python3
"""
EWMH-compliant Window Manager for FreeBSD
Features:
- EWMH compliance for inter-window-manager communication
- Editable taskbar with drag-and-drop support
- Settings manager with configuration persistence
- Multi-monitor support
- Virtual desktop support
"""

import sys
import signal
import logging
from pathlib import Path

try:
    import Xlib
    from Xlib import X, Xutil, Xatom
    from Xlib.ext import randr
except ImportError:
    print("Error: python3-xlib is required. Install with: pip install python3-xlib")
    sys.exit(1)

from wm.window_manager import WindowManager
from wm.config import ConfigManager
from wm.logger import setup_logging


def signal_handler(signum, frame):
    """Handle graceful shutdown."""
    logging.info(f"Received signal {signum}, shutting down gracefully...")
    sys.exit(0)


def main():
    """Main entry point for the window manager."""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("Starting EWMH Window Manager")
    
    config_manager = ConfigManager()
    config = config_manager.load_config()
    logger.info(f"Configuration loaded from {config_manager.config_path}")
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    wm = WindowManager(config)
    
    try:
        wm.run()
    except KeyboardInterrupt:
        logger.info("Window manager interrupted")
    except Exception as e:
        logger.error(f"Window manager error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        wm.cleanup()
        logger.info("Window manager shut down")


if __name__ == "__main__":
    main()
