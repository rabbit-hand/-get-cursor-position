import tkinter as tk
from tkinter import messagebox
import pyautogui
import keyboard
import threading
import sys


class CoordinateRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("座標")
        self.root.geometry("240x390+0+423")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        self.counter = 0
        self.max_items = 10
        self.entries = []

        self.build_ui()
        self.register_hotkeys()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def build_ui(self):
        title_label = tk.Label(self.root, text="マウスカーソル座標")
        title_label.place(x=55, y=10, width=130, height=16)

        for i in range(self.max_items):
            y = 36 + i * 28

            num_label = tk.Label(self.root, text=str(i + 1))
            num_label.place(x=8, y=y + 4, width=16, height=16)

            entry = tk.Entry(self.root)
            entry.place(x=24, y=y, width=80, height=24)
            self.entries.append(entry)

            copy_btn = tk.Button(
                self.root,
                text="コピー",
                command=lambda idx=i: self.copy_entry(idx)
            )
            copy_btn.place(x=110, y=y, width=55, height=24)

            delete_btn = tk.Button(
                self.root,
                text="削除",
                command=lambda idx=i: self.delete_entry(idx)
            )
            delete_btn.place(x=170, y=y, width=55, height=24)

        clear_btn = tk.Button(self.root, text="全削除", command=self.clear_all)
        clear_btn.place(x=170, y=320, width=55, height=24)

        info_label = tk.Label(self.root, text="座標記録（HOME）")
        info_label.place(x=35, y=324, width=110, height=16)

    def register_hotkeys(self):
        def hotkey_worker():
            try:
                keyboard.add_hotkey("home", self.record_coordinate)
                keyboard.add_hotkey("end", self.safe_close)
                keyboard.wait()
            except Exception as e:
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "ホットキー登録エラー",
                        "グローバルホットキーの登録に失敗しました。\n"
                        "管理者権限で実行すると改善する場合があります。\n\n"
                        f"詳細: {e}"
                    )
                )

        self.hotkey_thread = threading.Thread(target=hotkey_worker, daemon=True)
        self.hotkey_thread.start()

    def record_coordinate(self):
        x, y = pyautogui.position()
        coord_text = f"{x},{y}"

        def update_ui():
            self.root.clipboard_clear()
            self.root.clipboard_append(coord_text)

            self.counter += 1
            if self.counter > self.max_items:
                self.counter = 1

            entry = self.entries[self.counter - 1]
            entry.delete(0, tk.END)
            entry.insert(0, coord_text)

        self.root.after(0, update_ui)

    def copy_entry(self, idx):
        text = self.entries[idx].get()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

    def delete_entry(self, idx):
        self.entries[idx].delete(0, tk.END)
        self.counter = idx

    def clear_all(self):
        for entry in self.entries:
            entry.delete(0, tk.END)
        self.counter = 0

    def safe_close(self):
        self.root.after(0, self.on_close)

    def on_close(self):
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        self.root.destroy()
        sys.exit(0)


def main():
    root = tk.Tk()
    app = CoordinateRecorder(root)
    root.mainloop()


if __name__ == "__main__":
    main()