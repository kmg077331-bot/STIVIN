import sqlite3
import threading
import urllib.request
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle


BG = (0.97, 0.94, 0.98, 1)
CARD = (1, 1, 1, 1)
PINK = (0.94, 0.68, 0.79, 1)
PURPLE = (0.72, 0.66, 0.88, 1)
INK = (0.25, 0.22, 0.31, 1)


class SoftCard(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.padding = dp(14)
        self.spacing = dp(8)
        with self.canvas.before:
            Color(*CARD)
            self.bg_rect = RoundedRectangle(radius=[dp(18)])
        self.bind(pos=self._update, size=self._update)

    def _update(self, *_):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size


class StivinApp(App):
    def build(self):
        self.title = "STIVIN"
        self.db_path = self.user_data_dir + "/stivin_history.db"
        self._init_db()

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        with root.canvas.before:
            Color(*BG)
            self.bg_rect = RoundedRectangle()
        root.bind(pos=self._resize_bg, size=self._resize_bg)

        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(76))
        header.add_widget(Label(
            text="[b]STIVIN[/b]  ♡", markup=True, font_size="28sp",
            color=INK, halign="left", valign="middle"
        ))
        header.add_widget(Label(
            text="Pastel Portal Diagnostics", font_size="14sp",
            color=PURPLE, halign="left"
        ))
        root.add_widget(header)

        status_card = SoftCard(orientation="vertical", size_hint_y=None, height=dp(132))
        status_card.add_widget(Label(
            text="[b]Connection status[/b]", markup=True, color=INK,
            font_size="18sp", halign="left"
        ))
        self.status_label = Label(
            text="Not checked yet", color=INK, font_size="16sp"
        )
        status_card.add_widget(self.status_label)
        check_btn = self.make_button("Check internet connection", PINK)
        check_btn.bind(on_release=lambda *_: self.check_connection())
        status_card.add_widget(check_btn)
        root.add_widget(status_card)

        history_card = SoftCard(orientation="vertical")
        history_card.add_widget(Label(
            text="[b]Local history[/b]", markup=True, color=INK,
            font_size="18sp", size_hint_y=None, height=dp(30), halign="left"
        ))
        self.history_label = Label(
            text="", color=INK, font_size="13sp", halign="left",
            valign="top", size_hint_y=None
        )
        self.history_label.bind(texture_size=lambda w, s: setattr(w, "size", s))
        scroll = ScrollView()
        scroll.add_widget(self.history_label)
        history_card.add_widget(scroll)
        root.add_widget(history_card)

        footer = Label(
            text="Diagnostics only • No password or voucher guessing",
            color=PURPLE, font_size="11sp", size_hint_y=None, height=dp(24)
        )
        root.add_widget(footer)
        self.refresh_history()
        return root

    def _resize_bg(self, *_):
        self.bg_rect.pos = self.root_widget.pos if self.root_widget else (0, 0)
        self.bg_rect.size = self.root_widget.size if self.root_widget else (0, 0)

    def make_button(self, text, color):
        btn = Button(
            text=text, size_hint_y=None, height=dp(44),
            background_normal="", background_color=color,
            color=INK, font_size="14sp"
        )
        return btn

    def _init_db(self):
        with sqlite3.connect(self.db_path) as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    checked_at TEXT NOT NULL,
                    result TEXT NOT NULL
                )
            """)

    def check_connection(self):
        self.status_label.text = "Checking..."
        threading.Thread(target=self._connection_worker, daemon=True).start()

    def _connection_worker(self):
        result = "Offline / check failed"
        try:
            request = urllib.request.Request(
                "https://connectivitycheck.gstatic.com/generate_204",
                headers={"User-Agent": "STIVIN-Diagnostics/1.0"}
            )
            with urllib.request.urlopen(request, timeout=8) as response:
                result = "Internet reachable" if response.status in (200, 204) else (
                    "Response: " + str(response.status)
                )
        except Exception:
            result = "No internet response"
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(self.db_path) as con:
            con.execute(
                "INSERT INTO history (checked_at, result) VALUES (?, ?)",
                (stamp, result)
            )
        Clock.schedule_once(lambda *_: self._show_result(stamp, result), 0)

    def _show_result(self, stamp, result):
        self.status_label.text = result
        self.refresh_history()

    def refresh_history(self):
        with sqlite3.connect(self.db_path) as con:
            rows = con.execute(
                "SELECT checked_at, result FROM history ORDER BY id DESC LIMIT 20"
            ).fetchall()
        if not rows:
            self.history_label.text = "No checks recorded yet."
        else:
            self.history_label.text = "\n".join(
                f"{stamp}  •  {result}" for stamp, result in rows
            )


if __name__ == "__main__":
    StivinApp().run()
