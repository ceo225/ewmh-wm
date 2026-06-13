"""Configuration management for EWMH WM."""

import json
import logging
from pathlib import Path
from typing import Any, Dict


class ConfigManager:
    """Manages window manager configuration."""
    
    DEFAULT_CONFIG = {
        "general": {
            "mod_key": "mod4",
            "terminal": "xterm",
            "launcher": "dmenu_run",
            "focus_model": "click",
            "workspaces": 4,
        },
        "taskbar": {
            "enabled": True,
            "position": "bottom",
            "height": 24,
            "background_color": "#1e1e1e",
            "text_color": "#ffffff",
            "font": "DejaVu Sans Mono",
            "font_size": 10,
            "show_clock": True,
            "show_workspace_names": True,
            "editable": True,
        },
        "theme": {
            "border_color_active": "#0087bd",
            "border_color_inactive": "#444444",
            "border_width": 2,
            "title_bar_height": 20,
        },
        "keybindings": {
            "mod4-Return": "spawn terminal",
            "mod4-d": "spawn launcher",
            "mod4-q": "close_window",
            "mod4-m": "toggle_maximize",
            "mod4-f": "toggle_floating",
            "mod4-Tab": "cycle_windows",
            "mod4-Right": "next_workspace",
            "mod4-Left": "prev_workspace",
            "mod4-1": "workspace 1",
            "mod4-2": "workspace 2",
            "mod4-3": "workspace 3",
            "mod4-4": "workspace 4",
        },
        "layouts": {
            "default": "tile",
            "available": ["tile", "floating", "fullscreen", "grid"],
        },
    }
    
    def __init__(self):
        """Initialize the configuration manager."""
        self.logger = logging.getLogger(__name__)
        self.config_dir = Path.home() / ".config" / "ewmh-wm"
        self.config_path = self.config_dir / "config.json"
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file, or create default if not found."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                self.logger.info(f"Loaded config from {self.config_path}")
                return self._merge_with_defaults(config)
            except Exception as e:
                self.logger.warning(f"Failed to load config: {e}, using defaults")
        
        self.save_config(self.DEFAULT_CONFIG)
        return self.DEFAULT_CONFIG.copy()
    
    def save_config(self, config: Dict[str, Any]) -> None:
        """Save configuration to file."""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            self.logger.info(f"Saved config to {self.config_path}")
        except Exception as e:
            self.logger.error(f"Failed to save config: {e}")
    
    def _merge_with_defaults(self, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user config with defaults."""
        config = self.DEFAULT_CONFIG.copy()
        for key in config:
            if key in user_config and isinstance(config[key], dict):
                config[key].update(user_config[key])
            elif key in user_config:
                config[key] = user_config[key]
        return config
    
    def get(self, section: str, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        config = self.load_config()
        if section in config and key in config[section]:
            return config[section][key]
        return default
    
    def set(self, section: str, key: str, value: Any) -> None:
        """Set a configuration value."""
        config = self.load_config()
        if section not in config:
            config[section] = {}
        config[section][key] = value
        self.save_config(config)
