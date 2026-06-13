# EWMH-Compliant Window Manager for FreeBSD

A Python-based, EWMH-compliant window manager with an editable taskbar and comprehensive settings manager.

## Features

✅ **EWMH Compliance** - Full Extended Window Manager Hints support  
✅ **Editable Taskbar** - Customizable with label editing  
✅ **Settings Manager** - GUI-based configuration with 5 tabs  
✅ **Multiple Layouts** - Tile, Floating, Fullscreen, Grid  
✅ **Virtual Workspaces** - Configurable desktops (1-10)  
✅ **Customizable Keybindings** - Full keyboard shortcut support  
✅ **Theme Support** - Colors and window decorations  
✅ **Multi-Monitor Ready** - RANDR support  

## Installation

```bash
# Install dependencies
pip install python3-xlib
pkg install python3-tkinter  # For GUI settings manager

# Clone and setup
git clone https://github.com/ceo225/ewmh-wm
cd ewmh-wm
pip install -r requirements.txt
```

## Usage

### Start Window Manager
```bash
python3 main.py
```

### Open Settings Manager
```bash
python3 settings_manager.py
```

## Configuration

Config stored at: `~/.config/ewmh-wm/config.json`

Default settings include:
- **General**: mod_key, terminal, launcher, focus model, workspaces
- **Taskbar**: position, height, colors, editable mode
- **Theme**: border colors/width, title bar height
- **Keybindings**: customizable shortcuts (mod4 = Super key)
- **Layouts**: tile (default), floating, fullscreen, grid

## Default Keybindings

| Binding | Action |
|---------|--------|
| mod4-Return | Terminal |
| mod4-d | Launcher |
| mod4-q | Close |
| mod4-m | Maximize |
| mod4-f | Floating |
| mod4-Tab | Cycle |
| mod4-[1-4] | Workspace |
| mod4-Left/Right | Prev/Next workspace |

## Architecture

- `main.py` - Entry point
- `wm/window_manager.py` - Core WM with event loop
- `wm/ewmh.py` - EWMH compliance
- `wm/window.py` - Window abstraction
- `wm/layout.py` - Layout managers
- `wm/taskbar.py` - Editable taskbar
- `wm/config.py` - Configuration system
- `settings_manager.py` - GUI config tool

## Requirements

- Python 3.7+
- X11 with python3-xlib
- FreeBSD or Linux with X11
- tkinter for GUI

## License

MIT License

## Contributing

Pull requests welcome!
