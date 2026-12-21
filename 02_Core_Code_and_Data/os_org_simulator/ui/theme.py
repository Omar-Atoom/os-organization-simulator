"""Dark-slate color palette, fonts, and ttk styling helpers."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


COLORS = {
    "bg_root": "#0F172A",
    "bg_card": "#1E293B",
    "bg_panel": "#162032",
    "bg_input": "#0B1220",
    "border": "#334155",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "cyan": "#38BDF8",
    "emerald": "#10B981",
    "rose": "#F43F5E",
    "amber": "#F59E0B",
    "purple": "#A855F7",
    "blue": "#2563EB",
    "blue_hover": "#1D4ED8",
}

FONTS = {
    "title": ("Segoe UI", 14, "bold"),
    "subtitle": ("Segoe UI", 10),
    "section": ("Segoe UI", 10, "bold"),
    "body": ("Segoe UI", 9),
    "body_bold": ("Segoe UI", 9, "bold"),
    "mono": ("Consolas", 10),
    "mono_bold": ("Consolas", 10, "bold"),
    "kpi": ("Consolas", 12, "bold"),
}


def configure_theme(root: tk.Tk) -> ttk.Style:
    """Apply the dark-slate ttk theme across the application."""
    root.configure(bg=COLORS["bg_root"])
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=COLORS["bg_root"], foreground=COLORS["text"], font=FONTS["body"])
    style.configure("TFrame", background=COLORS["bg_root"])
    style.configure("Card.TFrame", background=COLORS["bg_card"])
    style.configure("Panel.TFrame", background=COLORS["bg_panel"])

    style.configure(
        "Card.TLabelframe",
        background=COLORS["bg_card"],
        foreground=COLORS["cyan"],
        bordercolor=COLORS["border"],
        relief="solid",
        borderwidth=1,
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=COLORS["bg_card"],
        foreground=COLORS["cyan"],
        font=FONTS["section"],
    )

    style.configure("TLabel", background=COLORS["bg_root"], foreground=COLORS["text"], font=FONTS["body"])
    style.configure("Card.TLabel", background=COLORS["bg_card"], foreground=COLORS["text"], font=FONTS["body"])
    style.configure("Muted.TLabel", background=COLORS["bg_card"], foreground=COLORS["muted"], font=FONTS["body"])
    style.configure("Title.TLabel", background=COLORS["bg_root"], foreground=COLORS["text"], font=FONTS["title"])
    style.configure("Sub.TLabel", background=COLORS["bg_root"], foreground=COLORS["muted"], font=FONTS["subtitle"])

    style.configure(
        "TButton",
        background=COLORS["border"],
        foreground=COLORS["text"],
        borderwidth=0,
        padding=(10, 6),
        font=FONTS["body_bold"],
    )
    style.map(
        "TButton",
        background=[("active", "#475569"), ("disabled", "#1E293B")],
        foreground=[("disabled", "#64748B")],
    )

    style.configure(
        "Primary.TButton",
        background=COLORS["blue"],
        foreground=COLORS["text"],
        padding=(12, 6),
        font=FONTS["body_bold"],
    )
    style.map("Primary.TButton", background=[("active", COLORS["blue_hover"])])

    style.configure(
        "Success.TButton",
        background="#059669",
        foreground=COLORS["text"],
        padding=(12, 6),
        font=FONTS["body_bold"],
    )
    style.map("Success.TButton", background=[("active", "#047857")])

    style.configure(
        "Danger.TButton",
        background="#BE123C",
        foreground=COLORS["text"],
        padding=(10, 6),
        font=FONTS["body_bold"],
    )
    style.map("Danger.TButton", background=[("active", "#9F1239")])

    style.configure(
        "Warn.TButton",
        background="#B45309",
        foreground=COLORS["text"],
        padding=(10, 6),
        font=FONTS["body_bold"],
    )
    style.map("Warn.TButton", background=[("active", "#92400E")])

    style.configure("TNotebook", background=COLORS["bg_root"], borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=COLORS["bg_card"],
        foreground=COLORS["muted"],
        padding=(14, 7),
        font=FONTS["body_bold"],
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORS["blue"]), ("active", COLORS["border"])],
        foreground=[("selected", COLORS["text"]), ("active", COLORS["text"])],
    )

    style.configure(
        "Treeview",
        background=COLORS["bg_input"],
        fieldbackground=COLORS["bg_input"],
        foreground=COLORS["text"],
        bordercolor=COLORS["border"],
        rowheight=24,
        font=FONTS["mono"],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORS["bg_panel"],
        foreground=COLORS["cyan"],
        font=FONTS["body_bold"],
        borderwidth=1,
        relief="flat",
    )
    style.map("Treeview", background=[("selected", "#1D4ED8")], foreground=[("selected", COLORS["text"])])

    style.configure(
        "TCombobox",
        fieldbackground=COLORS["bg_input"],
        background=COLORS["border"],
        foreground=COLORS["text"],
        arrowcolor=COLORS["cyan"],
    )
    style.configure(
        "TCheckbutton",
        background=COLORS["bg_card"],
        foreground=COLORS["text"],
        font=FONTS["body_bold"],
    )
    style.map("TCheckbutton", background=[("active", COLORS["bg_card"])])

    return style
