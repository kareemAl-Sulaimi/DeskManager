from __future__ import annotations

import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog


APP_TITLE = "DeskManager"
APP_VERSION = "2.0"
WINDOW_SIZE = "780x540"

TITLE_FONT = ("Arial", 18, "bold")
SUBTITLE_FONT = ("Arial", 10)
BUTTON_FONT = ("Arial", 11)
STATUS_FONT = ("Arial", 10)

BUTTON_BG = "#2E8B57"
BUTTON_FG = "white"

ASSETS_ICON = Path("assets") / "icon.ico"


class DeskManagerApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.base_dir = self._get_default_base_dir()

        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready.")
        self.path_var = tk.StringVar(value=str(self.base_dir))

        self._setup_window()
        self._setup_menu()
        self._build_ui()
        self.refresh_folders()

    def _get_default_base_dir(self) -> Path:
        desktop = Path.home() / "Desktop"
        return desktop if desktop.exists() else Path.home()

    def _setup_window(self) -> None:
        self.root.title(f"{APP_TITLE} v{APP_VERSION}")
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(740, 500)

        try:
            if ASSETS_ICON.exists():
                self.root.iconbitmap(ASSETS_ICON)
        except Exception:
            pass

    def _setup_menu(self) -> None:
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Browse Folder...", command=self.browse_folder)
        file_menu.add_command(label="Refresh", command=self.refresh_folders)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        tools_menu = tk.Menu(menu_bar, tearoff=0)
        tools_menu.add_command(label="Create Folder", command=self.create_folder)
        tools_menu.add_command(label="Create Multiple Folders", command=self.create_multiple_folders)
        tools_menu.add_separator()
        tools_menu.add_command(label="Rename Selected Folder", command=self.rename_folder)
        tools_menu.add_command(label="Delete Selected Folder", command=self.delete_folder)
        tools_menu.add_command(label="Open Selected Folder", command=self.open_selected_folder)
        tools_menu.add_separator()
        tools_menu.add_command(label="Search / Filter", command=self.focus_search)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)

        menu_bar.add_cascade(label="File", menu=file_menu)
        menu_bar.add_cascade(label="Tools", menu=tools_menu)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menu_bar)

    def _build_ui(self) -> None:
        outer = tk.Frame(self.root, padx=14, pady=14)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer)
        header.pack(fill="x", pady=(0, 10))

        title_block = tk.Frame(header)
        title_block.pack(side="left", fill="x", expand=True)

        tk.Label(title_block, text=APP_TITLE, font=TITLE_FONT).pack(anchor="w")
        tk.Label(
            title_block,
            text="Manage folders, create ranges, and organize your workspace",
            font=SUBTITLE_FONT
        ).pack(anchor="w", pady=(2, 0))

        tk.Button(
            header,
            text="Browse Folder",
            command=self.browse_folder,
            font=BUTTON_FONT,
            padx=12,
            pady=7
        ).pack(side="right")

        path_frame = tk.Frame(outer)
        path_frame.pack(fill="x", pady=(0, 10))

        tk.Label(path_frame, text="Current path:").pack(side="left")
        tk.Entry(
            path_frame,
            textvariable=self.path_var,
            state="readonly"
        ).pack(side="left", fill="x", expand=True, padx=(8, 0))

        search_frame = tk.Frame(outer)
        search_frame.pack(fill="x", pady=(0, 10))

        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_folders())
        self.search_entry.bind("<Return>", lambda event: self.refresh_folders())

        tk.Button(
            search_frame,
            text="Clear",
            command=self.clear_search,
            font=BUTTON_FONT,
            padx=10
        ).pack(side="left", padx=(8, 0))

        main_frame = tk.Frame(outer)
        main_frame.pack(fill="both", expand=True)

        list_frame = tk.LabelFrame(main_frame, text="Folders")
        list_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.folder_list = tk.Listbox(list_frame, font=("Arial", 11))
        self.folder_list.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

        scrollbar = tk.Scrollbar(list_frame, command=self.folder_list.yview)
        scrollbar.pack(side="right", fill="y", pady=10)
        self.folder_list.config(yscrollcommand=scrollbar.set)

        self.folder_list.bind("<Double-Button-1>", lambda event: self.open_selected_folder())
        self.folder_list.bind("<Delete>", lambda event: self.delete_folder())
        self.folder_list.bind("<F2>", lambda event: self.rename_folder())

        action_frame = tk.LabelFrame(main_frame, text="Actions", padx=10, pady=10)
        action_frame.pack(side="right", fill="y")

        self._make_action_button(action_frame, "Create Folder", self.create_folder).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "Create Multiple", self.create_multiple_folders).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "Rename Folder", self.rename_folder).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "Delete Folder", self.delete_folder).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "Open Folder", self.open_selected_folder).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "Refresh", self.refresh_folders).pack(fill="x", pady=5)
        self._make_action_button(action_frame, "About", self.show_about).pack(fill="x", pady=5)

        tk.Label(
            action_frame,
            text="Shortcuts:\nF2 = Rename\nDelete = Delete",
            justify="left",
            font=SUBTITLE_FONT
        ).pack(anchor="w", pady=(14, 0))

        tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            relief="sunken",
            padx=10,
            font=STATUS_FONT
        ).pack(side="bottom", fill="x")

    def _make_action_button(self, parent: tk.Widget, text: str, command) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=BUTTON_FONT,
            bg=BUTTON_BG,
            fg=BUTTON_FG,
            activebackground=BUTTON_BG,
            activeforeground=BUTTON_FG,
            width=18,
            pady=6
        )

    def set_status(self, text: str) -> None:
        self.status_var.set(text)

    def focus_search(self) -> None:
        self.search_entry.focus_set()
        self.search_entry.select_range(0, tk.END)

    def clear_search(self) -> None:
        self.search_var.set("")
        self.refresh_folders()
        self.set_status("Search cleared.")

    def browse_folder(self) -> None:
        chosen = filedialog.askdirectory(initialdir=str(self.base_dir), title="Choose folder")
        if not chosen:
            return

        self.base_dir = Path(chosen)
        self.path_var.set(str(self.base_dir))
        self.search_var.set("")
        self.refresh_folders()
        self.set_status(f"Browsing: {self.base_dir}")

    def _get_selected_folder_name(self) -> str | None:
        selection = self.folder_list.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a folder first.")
            return None
        return self.folder_list.get(selection[0])

    def _selected_folder_path(self) -> Path | None:
        name = self._get_selected_folder_name()
        if name is None:
            return None
        return self.base_dir / name

    def _load_folders(self) -> list[str]:
        query = self.search_var.get().strip().lower()

        try:
            folders = [
                item.name
                for item in self.base_dir.iterdir()
                if item.is_dir() and query in item.name.lower()
            ]
            folders.sort(key=str.lower)
            return folders
        except Exception as e:
            messagebox.showerror("Error", f"Could not read folder contents.\n\n{e}")
            self.set_status("Failed to read folder contents.")
            return []

    def refresh_folders(self) -> None:
        self.folder_list.delete(0, tk.END)

        folders = self._load_folders()
        for folder in folders:
            self.folder_list.insert(tk.END, folder)

        self.set_status(f"{len(folders)} folder(s) shown.")

    def create_folder(self) -> None:
        folder_name = simpledialog.askstring("Create Folder", "Enter folder name:")
        if folder_name is None:
            return

        folder_name = folder_name.strip()
        if not folder_name:
            messagebox.showwarning("Warning", "Folder name cannot be empty.")
            return

        new_path = self.base_dir / folder_name

        try:
            new_path.mkdir()
            self.refresh_folders()
            self.set_status(f"Created: {folder_name}")
            messagebox.showinfo("Success", f"Folder created:\n{folder_name}")
        except FileExistsError:
            messagebox.showerror("Error", "This folder already exists.")
            self.set_status("Create failed: folder exists.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not create folder.\n\n{e}")
            self.set_status("Create failed.")

    def create_multiple_folders(self) -> None:
        prefix = simpledialog.askstring("Create Multiple Folders", "Enter prefix:")
        if prefix is None:
            return
        prefix = prefix.strip()

        start_num = simpledialog.askinteger("Create Multiple Folders", "Start number:")
        if start_num is None:
            return

        end_num = simpledialog.askinteger("Create Multiple Folders", "End number:")
        if end_num is None:
            return

        digits = simpledialog.askinteger("Create Multiple Folders", "Number of digits:", initialvalue=2)
        if digits is None:
            return

        if end_num < start_num:
            messagebox.showerror("Error", "End number must be greater than or equal to start number.")
            return

        created_count = 0
        skipped_count = 0
        errors = []

        try:
            for number in range(start_num, end_num + 1):
                folder_name = f"{prefix}{str(number).zfill(digits)}"
                target = self.base_dir / folder_name

                try:
                    target.mkdir()
                    created_count += 1
                except FileExistsError:
                    skipped_count += 1
                except Exception as e:
                    skipped_count += 1
                    errors.append(f"{folder_name}: {e}")

            self.refresh_folders()
            self.set_status(
                f"Created: {created_count}, Skipped: {skipped_count}"
            )

            message = f"Created {created_count} folder(s)."
            if skipped_count:
                message += f"\nSkipped {skipped_count} existing/problematic folder(s)."
            if errors:
                message += "\n\nSome errors occurred."

            messagebox.showinfo("Done", message)

        except Exception as e:
            messagebox.showerror("Error", f"Could not create multiple folders.\n\n{e}")
            self.set_status("Batch create failed.")

    def delete_folder(self) -> None:
        folder_path = self._selected_folder_path()
        if folder_path is None:
            return

        if not folder_path.exists():
            messagebox.showerror("Error", "Selected folder no longer exists.")
            self.refresh_folders()
            return

        if not messagebox.askokcancel(
            "Confirm Delete",
            f"Delete folder?\n\n{folder_path.name}\n\n"
            f"Note: this works only if the folder is empty."
        ):
            return

        try:
            folder_path.rmdir()
            self.refresh_folders()
            self.set_status(f"Deleted: {folder_path.name}")
            messagebox.showinfo("Success", f"Folder deleted:\n{folder_path.name}")
        except OSError as e:
            messagebox.showerror(
                "Error",
                f"Could not delete folder.\n\n"
                f"Reason: the folder may not be empty.\n{e}"
            )
            self.set_status("Delete failed.")

    def rename_folder(self) -> None:
        source_path = self._selected_folder_path()
        if source_path is None:
            return

        if not source_path.exists():
            messagebox.showerror("Error", "Selected folder no longer exists.")
            self.refresh_folders()
            return

        new_name = simpledialog.askstring(
            "Rename Folder",
            f"New name for:\n{source_path.name}"
        )
        if new_name is None:
            return

        new_name = new_name.strip()
        if not new_name:
            messagebox.showwarning("Warning", "New folder name cannot be empty.")
            return

        destination_path = self.base_dir / new_name

        if destination_path.exists():
            messagebox.showerror("Error", "A folder with this name already exists.")
            return

        try:
            source_path.rename(destination_path)
            self.refresh_folders()
            self.set_status(f"Renamed: {source_path.name} → {new_name}")
            messagebox.showinfo("Success", f"Renamed to:\n{new_name}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not rename folder.\n\n{e}")
            self.set_status("Rename failed.")

    def open_selected_folder(self) -> None:
        folder_path = self._selected_folder_path()
        if folder_path is None:
            return

        if not folder_path.exists():
            messagebox.showerror("Error", "Selected folder no longer exists.")
            self.refresh_folders()
            return

        try:
            os.startfile(str(folder_path))
            self.set_status(f"Opened: {folder_path.name}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder.\n\n{e}")
            self.set_status("Open failed.")

    def show_about(self) -> None:
        messagebox.showinfo(
            "About DeskManager",
            f"{APP_TITLE} v{APP_VERSION}\n\n"
            "A simple folder manager built with Python and Tkinter.\n"
            "Features: create, batch create, delete, rename, search, refresh, browse.\n"
            "Created by Kareem Al-Sulaimi"
        )


def main() -> None:
    root = tk.Tk()
    app = DeskManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()