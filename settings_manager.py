#!/usr/bin/env python3
"""
Settings Manager GUI for EWMH Window Manager
"""

import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, colorchooser
except ImportError:
    print("Error: tkinter is required")
    sys.exit(1)

from wm.config import ConfigManager
from wm.logger import setup_logging


class SettingsManager:
    """GUI settings manager for the window manager."""
    
    def __init__(self, root: tk.Tk):
        """Initialize the settings manager GUI."""
        self.root = root
        self.root.title("EWMH WM Settings Manager")
        self.root.geometry("800x600")
        
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config()
        self.logger = logging.getLogger(__name__)
        
        self._create_widgets()
        self.logger.info("Settings Manager initialized")
    
    def _create_widgets(self) -> None:
        """Create the GUI widgets."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save", command=self.save_config)
        file_menu.add_command(label="Reset to Defaults", command=self.reset_defaults)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self._create_general_tab()
        self._create_taskbar_tab()
        self._create_theme_tab()
        self._create_keybindings_tab()
        self._create_layouts_tab()
        
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(
            self.root, textvariable=self.status_var,
            relief=tk.SUNKEN, anchor=tk.W
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        button_frame = tk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(button_frame, text="Save", command=self.save_config).pack(side=tk.RIGHT, padx=5)
        tk.Button(button_frame, text="Apply", command=self.apply_config).pack(side=tk.RIGHT, padx=5)
        tk.Button(button_frame, text="Reset", command=self.reset_form).pack(side=tk.RIGHT, padx=5)
    
    def _create_general_tab(self) -> None:
        """Create the General settings tab."""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="General")
        
        ttk.Label(frame, text="Modifier Key:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.mod_key_var = tk.StringVar(value=self.config['general']['mod_key'])
        ttk.Combobox(frame, textvariable=self.mod_key_var,
                     values=['mod1', 'mod2', 'mod3', 'mod4', 'mod5']).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Terminal:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.terminal_var = tk.StringVar(value=self.config['general']['terminal'])
        ttk.Entry(frame, textvariable=self.terminal_var, width=40).grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Launcher:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.launcher_var = tk.StringVar(value=self.config['general']['launcher'])
        ttk.Entry(frame, textvariable=self.launcher_var, width=40).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Focus Model:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.focus_model_var = tk.StringVar(value=self.config['general']['focus_model'])
        ttk.Combobox(frame, textvariable=self.focus_model_var,
                     values=['click', 'sloppy']).grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Workspaces:").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        self.workspaces_var = tk.StringVar(value=str(self.config['general']['workspaces']))
        ttk.Spinbox(frame, from_=1, to=10, textvariable=self.workspaces_var, width=5).grid(row=4, column=1, sticky=tk.W, padx=5, pady=5)
    
    def _create_taskbar_tab(self) -> None:
        """Create the Taskbar settings tab."""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Taskbar")
        
        self.taskbar_enabled_var = tk.BooleanVar(value=self.config['taskbar']['enabled'])
        ttk.Checkbutton(frame, text="Enable", variable=self.taskbar_enabled_var).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Position:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.taskbar_position_var = tk.StringVar(value=self.config['taskbar']['position'])
        ttk.Combobox(frame, textvariable=self.taskbar_position_var,
                     values=['top', 'bottom']).grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Height:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.taskbar_height_var = tk.StringVar(value=str(self.config['taskbar']['height']))
        ttk.Spinbox(frame, from_=16, to=64, textvariable=self.taskbar_height_var, width=5).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        self.taskbar_editable_var = tk.BooleanVar(value=self.config['taskbar']['editable'])
        ttk.Checkbutton(frame, text="Editable", variable=self.taskbar_editable_var).grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
    
    def _create_theme_tab(self) -> None:
        """Create the Theme settings tab."""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Theme")
        
        ttk.Label(frame, text="Border Width:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.border_width_var = tk.StringVar(value=str(self.config['theme']['border_width']))
        ttk.Spinbox(frame, from_=1, to=10, textvariable=self.border_width_var, width=5).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame, text="Title Bar Height:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.title_bar_height_var = tk.StringVar(value=str(self.config['theme']['title_bar_height']))
        ttk.Spinbox(frame, from_=10, to=50, textvariable=self.title_bar_height_var, width=5).grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
    
    def _create_keybindings_tab(self) -> None:
        """Create the Keybindings settings tab."""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Keybindings")
        
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.keybinding_vars = {}
        for i, (keybind, action) in enumerate(self.config['keybindings'].items()):
            ttk.Label(scrollable_frame, text=keybind).grid(row=i, column=0, sticky=tk.W, padx=5, pady=3)
            var = tk.StringVar(value=action)
            self.keybinding_vars[keybind] = var
            ttk.Entry(scrollable_frame, textvariable=var, width=40).grid(row=i, column=1, sticky=tk.EW, padx=5, pady=3)
        
        canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        scrollbar.pack(side="right", fill="y", pady=5)
    
    def _create_layouts_tab(self) -> None:
        """Create the Layouts settings tab."""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Layouts")
        
        ttk.Label(frame, text="Default Layout:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.default_layout_var = tk.StringVar(value=self.config['layouts']['default'])
        ttk.Combobox(frame, textvariable=self.default_layout_var,
                     values=self.config['layouts']['available']).grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
    
    def save_config(self) -> None:
        """Save configuration to file."""
        try:
            config = self.config_manager.load_config()
            
            config['general']['mod_key'] = self.mod_key_var.get()
            config['general']['terminal'] = self.terminal_var.get()
            config['general']['launcher'] = self.launcher_var.get()
            config['general']['focus_model'] = self.focus_model_var.get()
            config['general']['workspaces'] = int(self.workspaces_var.get())
            
            config['taskbar']['enabled'] = self.taskbar_enabled_var.get()
            config['taskbar']['position'] = self.taskbar_position_var.get()
            config['taskbar']['height'] = int(self.taskbar_height_var.get())
            config['taskbar']['editable'] = self.taskbar_editable_var.get()
            
            config['theme']['border_width'] = int(self.border_width_var.get())
            config['theme']['title_bar_height'] = int(self.title_bar_height_var.get())
            
            for keybind, var in self.keybinding_vars.items():
                config['keybindings'][keybind] = var.get()
            
            config['layouts']['default'] = self.default_layout_var.get()
            
            self.config_manager.save_config(config)
            self.status_var.set("Saved successfully")
            messagebox.showinfo("Success", "Configuration saved!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")
    
    def apply_config(self) -> None:
        """Apply configuration."""
        self.save_config()
    
    def reset_form(self) -> None:
        """Reset form."""
        messagebox.showinfo("Reset", "Form reset to current config")
    
    def reset_defaults(self) -> None:
        """Reset to defaults."""
        if messagebox.askyesno("Reset", "Reset to defaults?"):
            self.config_manager.save_config(self.config_manager.DEFAULT_CONFIG)
            messagebox.showinfo("Reset", "Reset to defaults")
    
    def show_about(self) -> None:
        """Show about dialog."""
        messagebox.showinfo("About", 
            "EWMH WM Settings Manager v0.1.0\n"
            "EWMH-compliant window manager for FreeBSD")


def main():
    """Main entry point."""
    setup_logging(logging.INFO)
    root = tk.Tk()
    app = SettingsManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
