from language import tr
import csv
import io
import os
import queue
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from zipfile import ZipFile

from PIL import Image, ImageTk
from artwork import compose, save_pages, save_a4


A4_LAYOUTS = {f"{cols} × {rows}": (cols, rows)
              for cols, rows in [(2, 3), (3, 4), (4, 5), (5, 7), (10, 10)]}


def excel_cells(text):
    try:
        rows = csv.reader(io.StringIO(text, newline=""), dialect="excel-tab", strict=True)
        cells = [cell.replace("\r\n", "\n").replace("\r", "\n")
                 for row in rows for cell in row if cell.strip()]
    except csv.Error as err:
        raise ValueError(tr("表の区切りを読み取れません。Excelからセル範囲をコピーし直してください。")) from err
    if not cells:
        raise ValueError(tr("文字の入ったセルをコピーしてください。"))
    return cells


def export_batch(cells, settings, path, progress, grid=None):
    path = Path(path)
    def images():
        for i, text in enumerate(cells, 1):
            try:
                image = compose(text, **settings)
            except (ValueError, OSError) as err:
                raise ValueError(tr("{i}件目（{sample}）：{error}", i=i, sample=text[:24], error=err)) from err
            yield image
            progress(i)

    # Replace the destination only after every page or ZIP entry is complete.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staging = Path(tmp.name)
    try:
        if path.suffix.lower() == ".pdf":
            if grid:
                save_a4(images(), staging, *grid)
            else:
                save_pages(images(), staging)
        elif path.suffix.lower() == ".zip":
            with ZipFile(staging, "w") as archive:
                digits = max(3, len(str(len(cells))))
                for i, image in enumerate(images(), 1):
                    with archive.open(f"QR-{i:0{digits}d}.png", "w") as entry:
                        image.save(entry, "PNG", dpi=(300, 300))
        else:
            raise ValueError(tr("保存形式には .zip または .pdf を選んでください。"))
        os.replace(staging, path)
    finally:
        staging.unlink(missing_ok=True)


class BatchWindow:
    def __init__(self, parent, settings):
        self.settings = settings
        self.cells = []
        self.busy = False
        self.win = tk.Toplevel(parent)
        self.win.title(tr("Excel一括作成"))
        self.win.geometry("760x480")
        self.win.minsize(620, 400)
        self.win.transient(parent)
        self.win.grab_set()
        self.win.protocol("WM_DELETE_WINDOW", self.close)
        panel = ttk.Frame(self.win, padding=14)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, wraplength=575, text=tr("Excelでセル範囲をコピーし、ここで貼り付けてください。各セルを左から右、上から下の順に取り込みます。")).pack(anchor="w")
        self.paste_button = ttk.Button(panel, text=tr("セルを貼り付け（Ctrl + V）"), command=self.paste)
        self.paste_button.pack(anchor="w", pady=8)
        self.win.bind("<Control-v>", self.paste)
        self.paste_button.focus_set()
        middle = ttk.Frame(panel)
        middle.pack(fill="both", expand=True)
        scroll = ttk.Scrollbar(middle)
        self.items = tk.Listbox(middle, width=26, exportselection=False, yscrollcommand=scroll.set)
        scroll.configure(command=self.items.yview)
        self.items.pack(side="left", fill="y")
        scroll.pack(side="left", fill="y")
        self.preview = tk.Canvas(middle, background="#e8efee", highlightthickness=0)
        self.preview.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.items.bind("<<ListboxSelect>>", self.select)
        self.preview.bind("<Configure>", self.draw)
        self.image = self.photo = None
        self.status = tk.StringVar(value=tr("空セルはスキップします。同じ内容のセルはそれぞれ出力します。"))
        ttk.Label(panel, textvariable=self.status, wraplength=620).pack(anchor="w", pady=6)
        a4 = ttk.Frame(panel)
        a4.pack(fill="x", pady=(4, 8))
        ttk.Label(a4, text=tr("A4の配置")).pack(side="left")
        self.layout = tk.StringVar(value="3 × 4")
        self.layout_box = ttk.Combobox(a4, values=list(A4_LAYOUTS), textvariable=self.layout,
                                       width=8, state="readonly")
        self.layout_box.pack(side="left", padx=6)
        self.page_info = ttk.Label(a4)
        self.page_info.pack(side="left")
        self.layout_box.bind("<<ComboboxSelected>>", self.page_count)
        a4_button = ttk.Button(a4, text=tr("A4に並べてPDF保存"), state="disabled",
                               command=lambda: self.save("pdf", A4_LAYOUTS[self.layout.get()]))
        a4_button.pack(side="right")
        bar = ttk.Frame(panel)
        bar.pack(fill="x")
        self.buttons = [a4_button]
        for ext, label in [("zip", tr("連番PNGをZIP保存")), ("pdf", tr("1件1ページでPDF保存"))]:
            button = ttk.Button(bar, text=label, command=lambda e=ext: self.save(e), state="disabled")
            button.pack(side="right", padx=3)
            self.buttons.append(button)

    def paste(self, *_):
        if self.busy:
            return "break"
        try:
            cells = excel_cells(self.win.clipboard_get())
        except (ValueError, tk.TclError) as err:
            msg = str(err) if isinstance(err, ValueError) else tr("Excelでセルをコピーしてから貼り付けてください。")
            messagebox.showerror(tr("取り込めませんでした"), msg, parent=self.win)
            return "break"
        self.cells = cells
        self.page_count()
        self.items.delete(0, "end")
        for i, cell in enumerate(cells, 1):
            self.items.insert("end", f"{i:03}　{' '.join(cell.splitlines())[:60]}")
        self.items.selection_set(0)
        self.select()
        for button in self.buttons:
            button.configure(state="normal")
        return "break"

    def select(self, *_):
        selection = self.items.curselection()
        if not selection or self.busy:
            return
        i = selection[0]
        try:
            self.image = compose(self.cells[i], **self.settings)
            self.status.set(f"{i + 1} / {len(self.cells)} · {self.image.width} × {self.image.height} px")
        except (ValueError, OSError) as err:
            self.image = None
            self.status.set(tr("{i}件目：{error}", i=i + 1, error=err))
        self.draw()

    def draw(self, *_):
        self.preview.delete("all")
        if self.image:
            w, h = self.preview.winfo_width(), self.preview.winfo_height()
            thumb = self.image.copy()
            thumb.thumbnail((max(1, w - 24), max(1, h - 24)), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(thumb)
            self.preview.create_image(w // 2, h // 2, image=self.photo)

    def page_count(self, *_):
        cols, rows = A4_LAYOUTS[self.layout.get()]
        capacity = cols * rows
        pages = (len(self.cells) + capacity - 1) // capacity
        self.page_info.configure(text=tr("{capacity}件／枚　計{pages}枚", capacity=capacity, pages=pages))

    def save(self, ext, grid=None):
        path = filedialog.asksaveasfilename(parent=self.win, defaultextension="." + ext,
                                            initialfile=("QR-Codes-A4." if grid else "QR-Codes.") + ext, filetypes=[(ext.upper(), "*." + ext)])
        if not path:
            return
        if Path(path).suffix.lower() != "." + ext:
            messagebox.showerror(tr("保存形式"), tr("ファイル名の末尾を .{ext} にしてください。", ext=ext), parent=self.win)
            return
        self.busy = True
        self.layout_box.configure(state="disabled")
        for button in [self.paste_button, *self.buttons]:
            button.configure(state="disabled")
        self.status.set(tr("作成中　{n} / {total} 件", n=0, total=len(self.cells)))
        events = queue.Queue()

        def worker():
            try:
                export_batch(self.cells, self.settings, path, lambda n: events.put(("progress", n)), grid)
                events.put(("done", None))
            except Exception as err:
                events.put(("error", str(err)))

        def poll():
            while not events.empty():
                kind, value = events.get_nowait()
                if kind == "progress":
                    self.status.set(tr("作成中　{n} / {total} 件", n=value, total=len(self.cells)))
                else:
                    self.busy = False
                    self.layout_box.configure(state="readonly")
                    for button in [self.paste_button, *self.buttons]:
                        button.configure(state="normal")
                    if kind == "error":
                        self.status.set(tr("保存できませんでした。"))
                        messagebox.showerror(tr("保存できませんでした"), value, parent=self.win)
                    else:
                        self.status.set(tr("{n}件を保存しました　{name}", n=len(self.cells), name=Path(path).name))
                    return
            self.win.after(100, poll)

        threading.Thread(target=worker, daemon=True).start()
        self.win.after(100, poll)

    def close(self):
        if not self.busy:
            self.win.destroy()
