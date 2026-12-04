import language
from language import LANGUAGES, tr
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageFont, ImageTk
from artwork import compose, save_pdf
from batch import BatchWindow

ALIGNMENTS = ("左揃え", "中央", "右揃え")
LINE_SPACING = (0, 4, 8, 16, 32, 64, 128, 256, 512)
CORRECTIONS = dict(zip("LMQH", ("L（約7%）", "M（約15%）", "Q（約25%）", "H（約30%）")))

INK = "#152c3b"
TEAL = "#09685e"
PAPER = "#ffffff"
SURFACE = "#e8efee"
HELP = """1　読み取ったときに表示したい内容を入力
Webページを開くなら https:// から始まるURLを貼り付けます。管理番号、日本語、複数行のメモも入力できます。

2　下に添える文字を整える
「入力内容をQRコードの下に表示」をオンにします。書体、文字サイズ、揃え方、コードとの間隔、文字の行間を選ぶと、プレビューに反映されます。自動折り返しは見た目だけに適用されます。

3　資料に貼る・保存する
「画像をコピー」を押し、PowerPointのスライドで Ctrl + V。QRコードと文字が1枚の画像として貼り付けられます。PNGは画像として再利用するとき、PDFはそのまま印刷するときに便利です。

Excelのセルをまとめて使う
メイン画面で書式を決めて「Excel一括作成」を開きます。Excelでコピーした範囲を貼り付け、一覧で各セルの画像を確認して保存します。A4に並べる場合は列×行を選び、「A4に並べてPDF保存」を押します。

印刷するとき
コード周囲の白い余白も含めて、縦横比を保って配置してください。配布前に実際の大きさでスマートフォンのカメラを向け、意図した内容が読み取れるか確認してください。"""


def installed_fonts():
    folder = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    paths = [folder / f for f in ("meiryo.ttc", "YuGothM.ttc", "yumin.ttf", "msgothic.ttc", "arial.ttf")]
    paths += [Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")]
    result = {}
    for path in paths:
        if path.exists():
            face = ImageFont.truetype(str(path), 16)
            result[face.getname()[0]] = str(path)
    return result


class Studio:
    def __init__(self, root):
        self.root = root
        self.labels = []
        root.title("QR Code Studio")
        root.geometry("960x650")
        root.minsize(760, 560)
        root.configure(bg=SURFACE)
        root.option_add("*Font", "{Yu Gothic UI} 10")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", padding=4, fieldbackground=PAPER)
        style.configure("TCheckbutton", background=PAPER, font=("Yu Gothic UI", 10))
        header = tk.Frame(root, bg=INK, padx=22, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="QR Code Studio", bg=INK, fg=PAPER,
                 font=("Segoe UI", 19, "bold")).pack(side="left")
        self.language_box = ttk.Combobox(header, values=list(LANGUAGES.values()), width=10, state="readonly")
        self.language_box.set(LANGUAGES[language.active])
        self.language_box.pack(side="right", padx=(8, 0))
        self.language_box.bind("<<ComboboxSelected>>", self.change_language)
        self.button(header, "使い方", self.help, "#294353", PAPER).pack(side="right")

        self.button(header, "Excel一括作成", self.batch, TEAL, PAPER).pack(side="right", padx=8)

        bar = tk.Frame(root, bg=PAPER, padx=18, pady=12)
        bar.pack(side="bottom", fill="x")
        self.status = tk.StringVar()
        tk.Label(bar, textvariable=self.status, bg=PAPER, fg=TEAL, wraplength=260,
                 justify="left").pack(side="left")
        self.actions = []
        for label, action in [("画像をコピー", "copy"), ("PDF保存", "pdf"), ("PNG保存", "png")]:
            primary = action == "copy"
            btn = self.button(bar, label, lambda a=action: self.output(a),
                              TEAL if primary else SURFACE, PAPER if primary else INK)
            btn.pack(side="right", padx=3)
            self.actions.append(btn)

        left = tk.Frame(root, bg=PAPER, padx=20, pady=14)
        left.pack(side="left", fill="y", padx=(14, 0), pady=14)
        self.heading(left, "コードにする内容")
        self.editor = tk.Text(left, width=32, height=4, wrap="char", relief="solid",
                              bd=1, padx=9, pady=8, undo=True, fg=INK)
        self.editor.pack(fill="x", pady=(8, 4))
        tk.Label(left, textvariable=self.label("URL・管理番号・メモなどを入力"), fg="#526775", bg=PAPER).pack(anchor="w")
        ttk.Separator(left).pack(fill="x", pady=14)
        self.heading(left, "文字のレイアウト")
        self.show = tk.BooleanVar(value=True)
        ttk.Checkbutton(left, textvariable=self.label("入力内容をQRコードの下に表示"), variable=self.show,
                        command=self.schedule).pack(anchor="w", pady=8)
        form = tk.Frame(left, bg=PAPER)
        form.pack(fill="x")
        self.fonts = installed_fonts()
        self.custom = tr("ファイルから選択…")
        self.font = tk.StringVar(value=next(iter(self.fonts), self.custom))
        self.size = tk.StringVar(value="36")
        self.align = tk.StringVar(value=tr("中央"))
        self.gap = tk.StringVar(value="8")
        self.line_gap = tk.StringVar(value=tr("自動"))
        self.correction = tk.StringVar(value=tr("M（約15%）"))
        self.version = tk.StringVar(value=tr("自動"))
        self.border = tk.StringVar(value="4")
        self.controls = []
        rows = [("書体", self.font, [*self.fonts, self.custom]), ("文字サイズ (8～512 px)", self.size, (8, 512)),
                ("揃え方", self.align, [tr(k) for k in ALIGNMENTS]), ("文字までの間隔 (0～512 px)", self.gap, (0, 512)),
                ("文字の行間 (0～512 px)", self.line_gap, (tr("自動"), *LINE_SPACING))]
        for i, (label, var, choices) in enumerate(rows):
            tk.Label(form, textvariable=self.label(label), bg=PAPER, fg=INK).grid(row=i, column=0, sticky="w", pady=3)
            if i in (1, 3):
                box = ttk.Spinbox(form, textvariable=var, from_=choices[0], to=choices[1], width=16)
                var.trace_add("write", self.schedule)
            elif var is self.line_gap:
                box = ttk.Combobox(form, textvariable=var, values=choices, width=16)
                self.line_gap_box = box
                var.trace_add("write", self.schedule)
            else:
                box = ttk.Combobox(form, textvariable=var, values=choices, width=16, state="readonly")
            box.grid(row=i, column=1, sticky="ew", padx=(8, 0), pady=3)
            box.bind("<<ComboboxSelected>>", self.choose_font if i == 0 else self.schedule)
            self.controls.append(box)
        self.button(left, "QRコードの詳細設定…", self.details, SURFACE, INK).pack(anchor="w", pady=(9, 0))
        self.previous_font = self.font.get()
        self.image = self.photo = self.pending = None
        self.preview = tk.Canvas(root, bg=SURFACE, highlightthickness=0)
        self.preview.pack(fill="both", expand=True, padx=12, pady=14)
        self.preview.bind("<Configure>", lambda _: self.paint())
        self.editor.bind("<<Modified>>", self.edited)
        self.editor.focus_set()
        self.refresh()

    def details(self):
        win = tk.Toplevel(self.root)
        win.title(tr("QRコードの詳細設定"))
        win.transient(self.root)
        win.grab_set()
        panel = ttk.Frame(win, padding=16)
        panel.pack()
        rows = [(tr("誤り訂正レベル"), self.correction, [tr(k) for k in CORRECTIONS.values()]),
                (tr("型番"), self.version, (tr("自動"), *range(1, 41))),
                (tr("周囲の白い余白（セル）"), self.border, range(4, 17))]
        for i, (label, var, values) in enumerate(rows):
            ttk.Label(panel, text=label).grid(row=i, column=0, sticky="w", pady=5)
            field = ttk.Combobox(panel, values=list(values), textvariable=var, state="readonly", width=15)
            field.grid(row=i, column=1)
            field.bind("<<ComboboxSelected>>", self.schedule)
        ttk.Label(panel, wraplength=330, text=tr("汚れやすいラベルにはQ・Hが候補です。割合はコードワードの復元能力の目安です。型番を自動にすると、入力が収まる最小の型番を選びます。周囲の白い余白はコードの全周に付き、文字までの間隔はその下に追加されます。")).grid(
                      row=3, column=0, columnspan=2, pady=10)
        ttk.Button(panel, text=tr("閉じる"), command=win.destroy).grid(row=4, columnspan=2)

    def settings(self):
        def number(var, label, low, high):
            raw = var.get()
            if not raw.isascii() or not raw.isdecimal() or len(raw) > 4 or not low <= int(raw) <= high:
                raise ValueError(tr("{label}は{low}～{high}の整数で入力してください。", label=label, low=low, high=high))
            return int(raw)
        show = self.show.get()
        return dict(show=show, font_path=self.fonts.get(self.font.get(), ""),
                    size=number(self.size, tr("文字サイズ"), 8, 512) if show else 36,
                    line_gap=number(self.line_gap, tr("文字の行間"), 0, 512) if show and self.line_gap.get() != tr("自動") else None,
                    alignment=ALIGNMENTS[self.controls[2].current()], gap=number(self.gap, tr("文字までの間隔"), 0, 512) if show else 0,
                    correction=self.correction.get()[0], border=int(self.border.get()),
                    fixed_version=0 if self.version.get() == tr("自動") else int(self.version.get()))

    def batch(self):
        try:
            BatchWindow(self.root, self.settings())
        except ValueError as err:
            messagebox.showerror(tr("設定を確認してください"), str(err))

    def label(self, message):
        value = tk.StringVar(value=tr(message))
        self.labels.append((message, value))
        return value

    def change_language(self, _event):
        code = next(key for key, name in LANGUAGES.items() if name == self.language_box.get())
        if code == language.active:
            return
        alignment = self.controls[2].current()
        auto_version = self.version.get() == tr("自動")
        auto_spacing = self.line_gap.get() == tr("自動")
        choose_font = self.font.get() == self.custom
        correction = self.correction.get()[0]
        language.active = code
        language.remember(code)
        for key, value in self.labels:
            value.set(tr(key))
        self.custom = tr("ファイルから選択…")
        self.controls[0].configure(values=[*self.fonts, self.custom])
        if choose_font:
            self.font.set(self.custom)
            self.previous_font = self.custom
        self.controls[2].configure(values=[tr(key) for key in ALIGNMENTS])
        self.controls[2].current(alignment)
        self.line_gap_box.configure(values=[tr("自動"), *LINE_SPACING])
        if auto_spacing:
            self.line_gap.set(tr("自動"))
        if auto_version:
            self.version.set(tr("自動"))
        self.correction.set(tr(CORRECTIONS[correction]))
        self.schedule()

    def heading(self, parent, text):
        tk.Label(parent, textvariable=self.label(text), bg=PAPER, fg=INK, font=("Yu Gothic UI", 13, "bold")).pack(anchor="w")

    def button(self, parent, text, command, bg, fg):
        return tk.Button(parent, textvariable=self.label(text), command=command, bg=bg, fg=fg, activebackground="#c3d9d5",
                         relief="flat", bd=0, padx=13, pady=6, cursor="hand2")

    def help(self):
        win = tk.Toplevel(self.root)
        win.title(tr("使い方"))
        win.transient(self.root)
        win.grab_set()
        win.configure(bg=PAPER)
        tk.Label(win, text=tr(HELP), bg=PAPER, fg=INK, wraplength=510, justify="left",
                 padx=20, pady=20).pack()
        ttk.Button(win, text=tr("閉じる"), command=win.destroy).pack(pady=(0, 12))

    def choose_font(self, _):
        if self.font.get() == self.custom:
            path = filedialog.askopenfilename(filetypes=[(tr("フォント"), "*.ttf *.ttc *.otf")])
            self.font.set(self.previous_font)
            if path:
                try:
                    face = ImageFont.truetype(path, 16)
                except OSError as err:
                    messagebox.showerror(tr("フォントを開けません"), str(err))
                    return
                name = " ".join(face.getname())
                self.fonts[name] = path
                self.controls[0].configure(values=[*self.fonts, self.custom])
                self.font.set(name)
        self.previous_font = self.font.get()
        self.schedule()

    def edited(self, _):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            self.schedule()

    def schedule(self, *_):
        if self.pending:
            self.root.after_cancel(self.pending)
        self.pending = self.root.after(180, self.refresh)
        for button in self.actions:
            button.configure(state="disabled")

    def refresh(self):
        self.pending = None
        self.image = None
        for box in self.controls:
            enabled = "normal" if isinstance(box, ttk.Spinbox) or box is self.line_gap_box else "readonly"
            box.configure(state=enabled if self.show.get() else "disabled")
        try:
            self.image = compose(self.editor.get("1.0", "end-1c"), **self.settings())
            self.status.set(f"{self.image.width} × {self.image.height} px")
        except (ValueError, OSError) as err:
            self.status.set(str(err))
        for button in self.actions:
            button.configure(state="normal" if self.image else "disabled")
        self.paint()

    def paint(self):
        canvas = self.preview
        canvas.delete("all")
        w, h = canvas.winfo_width(), canvas.winfo_height()
        canvas.create_text(14, 10, text=tr("プレビュー"), anchor="nw", fill=INK, font=("Yu Gothic UI", 13, "bold"))
        if self.image:
            thumb = self.image.copy()
            thumb.thumbnail((max(1, w - 36), max(1, h - 64)), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(thumb)
            canvas.create_image(w // 2, h // 2 + 15, image=self.photo)
        else:
            has_input = bool(self.editor.get("1.0", "end-1c").strip())
            message = ("入力内容と画面下のメッセージを確認してください。" if has_input else
                       "左の入力欄にURLや管理番号を貼り付けてください。\nQRコードが表示されたら「画像をコピー」で資料に貼り付けられます。")
            canvas.create_text(w // 2, h // 2, text=tr(message), fill="#526775",
                               justify="center", width=max(1, w - 36))

    def output(self, kind):
        if self.pending or self.image is None:
            return
        try:
            if kind == "copy":
                from clipboard_win import copy_image
                copy_image(self.image, self.root.winfo_id())
                self.status.set(tr("コピーしました。Ctrl + V で貼り付け"))
                return
            path = filedialog.asksaveasfilename(defaultextension="." + kind, initialfile="QR-Code." + kind,
                                                filetypes=[(kind.upper(), "*." + kind)])
            if path:
                if kind == "pdf":
                    save_pdf(self.image, path)
                else:
                    self.image.save(path, format="PNG", dpi=(300, 300))
                self.status.set(tr("保存しました"))
        except (OSError, ValueError, AttributeError) as err:
            messagebox.showerror(tr("出力できませんでした"), str(err))


def main():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    language.active = language.load_preference()
    root = tk.Tk()
    Studio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
