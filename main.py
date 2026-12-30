# main.py — Nova X Promo Checker · White Winter Android
import queue
import random
import threading
import time
from pathlib import Path

import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

BASE = Path(__file__).parent
CODES_FILE = BASE / "codes.txt"
VALID_FILE = BASE / "valid.txt"

HEADERS = {
    'Accept': '*/*',
    'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
    'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"Windows"',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'X-Debug-Options': 'bugReporterEnabled',
    'X-Discord-Locale': 'en-GB',
    'X-Discord-Timezone': 'Asia/Calcutta',
    'X-Super-Properties': 'eyJvcyI6IldpbmRvd3MiLCJicm93c2VyIjoiQ2hyb21lIiwiZGV2aWNlIjoiIiwic3lzdGVtX2xvY2FsZSI6ImVuLUdCIiwiYnJvd3Nlcl91c2VyX2FnZW50IjoiTW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzEyMC4wLjAuMCBTYWZhcmkvNTM3LjM2IiwiYnJvd3Nlcl92ZXJzaW9uIjoiMTIwLjAuMC4wIiwib3NfdmVyc2lvbiI6IjEwIiwicmVmZXJyZXIiOiIiLCJyZWZlcnJpbmdfZG9tYWluIjoiIiwicmVmZXJyZXJfY3VycmVudCI6IiIsInJlZmVycmluZ19kb21haW5fY3VycmVudCI6IiIsInJlbGVhc2VfY2hhbm5lbCI6InN0YWJsZSIsImNsaWVudF9idWlsZF9udW1iZXIiOjI1NjIzMSwiY2xpZW50X2V2ZW50X3NvdXJjZSI6bnVsbH0=',
}
QS = "country_code=US&with_application=false&with_subscription_plan=true"

WHITE = (1, 1, 1, 1)
FROST = (0.96, 0.985, 1.0, 1)
ICE = (0.22, 0.68, 0.94, 1)
INK = (0.10, 0.16, 0.28, 1)
MUTED = (0.45, 0.55, 0.68, 1)
GREEN = (0.05, 0.62, 0.45, 1)
RED = (0.86, 0.24, 0.24, 1)
AMBER = (0.92, 0.55, 0.10, 1)


class Counter:
    Hit = 0
    Dead = 0
    limited = 0


def check_promo(promo, log_q, stop_ev, token):
    while not stop_ev.is_set():
        h = dict(HEADERS)
        h["Authorization"] = token
        try:
            r = requests.get(
                f"https://discord.com/api/v9/entitlements/gift-codes/{promo}?{QS}",
                headers=h, timeout=20,
            )
            if r.status_code == 200:
                uses = r.json().get("uses", 0)
                if uses == 0:
                    Counter.Hit += 1
                    with open(VALID_FILE, "a", encoding="utf-8") as f:
                        f.write(f"https://promos.discord.gg/{promo}\n")
                    log_q.put(("ok", f"VALID  {promo}"))
                else:
                    Counter.Dead += 1
                    log_q.put(("dead", f"Redeemed  {promo}"))
                return
            if "rate limited" in r.text.lower():
                Counter.limited += 1
                try:
                    retry = float(r.json().get("retry_after", 1000)) / 1000.0
                except Exception:
                    retry = 1.0
                log_q.put(("warn", f"rate-limited {promo} — wait {retry:.1f}s"))
                time.sleep(retry)
                continue
            if r.status_code == 401:
                log_q.put(("err", "TOKEN DEAD — paste a fresh Authorization token"))
                return
            Counter.Dead += 1
            log_q.put(("err", f"Invalid  {promo}"))
            return
        except Exception as e:
            log_q.put(("err", f"network {promo}: {e}"))
            time.sleep(2)


class CheckWorker(threading.Thread):
    def __init__(self, promos, log_q, stop_ev, done_ev, token):
        super().__init__(daemon=True)
        self.promos = promos
        self.log_q = log_q
        self.stop_ev = stop_ev
        self.done_ev = done_ev
        self.token = token

    def run(self):
        for p in self.promos:
            if self.stop_ev.is_set():
                break
            check_promo(p, self.log_q, self.stop_ev, self.token)
        self.done_ev.set()


class SnowLayer(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.flakes = []
        self._spawn(70)
        Clock.schedule_interval(self._tick, 1 / 30)
        Window.bind(size=lambda *_: self._respawn())

    def _spawn(self, n):
        W, H = Window.size
        for _ in range(n):
            self.flakes.append({
                "x": random.uniform(0, W), "y": random.uniform(0, H),
                "r": random.uniform(1.6, 5.0),
                "vy": random.uniform(28, 90), "vx": random.uniform(-14, 14),
                "a": random.uniform(0.45, 0.95),
            })

    def _respawn(self):
        self.flakes = []
        self._spawn(70)

    def _tick(self, dt):
        W, H = Window.size
        for f in self.flakes:
            f["x"] += (f["vx"] + 10 * random.uniform(-1, 1)) * dt
            f["y"] -= f["vy"] * dt
            if f["y"] < -10 or f["x"] < -10 or f["x"] > W + 10:
                f["x"] = random.uniform(0, W)
                f["y"] = H + random.uniform(0, 40)
        self.canvas.clear()
        with self.canvas:
            for f in self.flakes:
                Color(1, 1, 1, f["a"])
                Ellipse(pos=(f["x"] - f["r"], f["y"] - f["r"]),
                        size=(f["r"] * 2, f["r"] * 2))


class Root(FloatLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.log_q = queue.Queue()
        self.stop_ev = threading.Event()
        self.done_ev = threading.Event()
        self.worker = None

        with self.canvas.before:
            Color(*FROST)
            self._bg = Rectangle(size=Window.size, pos=(0, 0))
            Color(0.86, 0.94, 1.0, 0.55)
            self._glow = Ellipse(size=(480, 360))
        Window.bind(size=self._resize)

        self.add_widget(SnowLayer(size_hint=(1, 1)))

        card = BoxLayout(orientation="vertical", padding=14, spacing=8,
                         size_hint=(0.92, 0.94),
                         pos_hint={"center_x": 0.5, "center_y": 0.5})

        logo = BASE / "logo.png"
        if logo.exists():
            card.add_widget(Image(source=str(logo), size_hint=(None, None),
                                  size=(100, 100), pos_hint={"center_x": 0.5}))

        card.add_widget(Label(text="Nova X Promo Checker", font_size=22, bold=True,
                              color=INK, size_hint_y=None, height=32))
        card.add_widget(Label(text="discord.gift promo codes · winter",
                              font_size=12, color=MUTED,
                              size_hint_y=None, height=20))

        self.stats_lbl = Label(text="Valid: 0   RateLimit: 0   Dead: 0",
                               font_size=13, bold=True, color=ICE,
                               size_hint_y=None, height=22)
        card.add_widget(self.stats_lbl)

        card.add_widget(Label(text="Discord Authorization token",
                              font_size=11, color=MUTED,
                              size_hint_y=None, height=18, halign="left"))
        self.auth_in = TextInput(
            text="", multiline=False,
            hint_text="paste fresh token here",
            size_hint_y=None, height=40,
            background_color=(0.98, 0.99, 1, 1), foreground_color=INK,
            cursor_color=ICE, font_size=11, padding=[8, 8],
        )
        card.add_widget(self.auth_in)

        card.add_widget(Label(text="Codes (one per line / URLs ok)",
                              font_size=11, color=MUTED,
                              size_hint_y=None, height=18, halign="left"))
        self.codes_in = TextInput(
            text=self._load_codes_text(), multiline=True,
            size_hint_y=None, height=150,
            background_color=(0.98, 0.99, 1, 1), foreground_color=INK,
            cursor_color=ICE, font_size=12,
        )
        card.add_widget(self.codes_in)

        self.start_btn = Button(text="Check Codes", size_hint_y=None, height=50,
                                background_normal="", background_color=ICE,
                                color=WHITE, bold=True)
        self.start_btn.bind(on_press=self.start)
        card.add_widget(self.start_btn)

        self.stop_btn = Button(text="Stop", size_hint_y=None, height=40,
                               background_normal="", background_color=RED,
                               color=WHITE, disabled=True)
        self.stop_btn.bind(on_press=self.stop_)
        card.add_widget(self.stop_btn)

        self.status = Label(text="idle", size_hint_y=None, height=22, color=MUTED)
        card.add_widget(self.status)

        self.scroll = ScrollView(size_hint=(1, 1))
        self.log_box = GridLayout(cols=1, size_hint_y=None, spacing=2)
        self.log_box.bind(minimum_height=self.log_box.setter("height"))
        self.scroll.add_widget(self.log_box)
        card.add_widget(self.scroll)

        self.add_widget(card)

        self.front_snow = SnowLayer(size_hint=(1, 1))
        self.front_snow.opacity = 0.35
        self.add_widget(self.front_snow)

        Clock.schedule_interval(self._poll, 0.15)

    def _load_codes_text(self):
        if CODES_FILE.exists():
            return CODES_FILE.read_text(encoding="utf-8")
        return ""

    def _resize(self, *_):
        self._bg.size = Window.size
        self._glow.pos = (Window.width * 0.5 - 240, Window.height - 220)

    def _parse_codes(self, raw):
        out = []
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            if "/" in line:
                line = line.split("/")[-1]
            if line:
                out.append(line)
        return out

    def start(self, *_):
        token = (self.auth_in.text or "").strip()
        if not token:
            self.status.text = "paste your Discord token first"
            return
        promos = self._parse_codes(self.codes_in.text or "")
        if not promos:
            self.status.text = "no codes"
            return
        Counter.Hit = 0
        Counter.Dead = 0
        Counter.limited = 0
        self.stop_ev.clear()
        self.done_ev.clear()
        self.log_box.clear_widgets()
        self.start_btn.disabled = True
        self.stop_btn.disabled = False
        self.status.text = f"checking {len(promos)} codes…"
        self.worker = CheckWorker(promos, self.log_q, self.stop_ev, self.done_ev, token)
        self.worker.start()

    def stop_(self, *_):
        self.stop_ev.set()
        self.start_btn.disabled = False
        self.stop_btn.disabled = True
        self.status.text = "stopped"

    def _poll(self, _dt):
        while not self.log_q.empty():
            kind, msg = self.log_q.get()
            color = {"ok": GREEN, "dead": RED, "warn": AMBER, "err": RED}.get(kind, MUTED)
            self.log_box.add_widget(Label(
                text=msg, size_hint_y=None, height=22, font_size=11,
                color=color, halign="left", valign="middle",
                text_size=(Window.width * 0.85, None)))
        self.stats_lbl.text = (f"Valid: {Counter.Hit}   "
                               f"RateLimit: {Counter.limited}   "
                               f"Dead: {Counter.Dead}")
        if self.done_ev.is_set() and self.worker and not self.worker.is_alive():
            self.start_btn.disabled = False
            self.stop_btn.disabled = True
            self.status.text = f"done — {Counter.Hit} valid / {Counter.Dead} dead"


class PromoApp(App):
    def build(self):
        Window.clearcolor = FROST
        return Root()


if __name__ == "__main__":
    PromoApp().run()
