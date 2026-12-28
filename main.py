from kivy.config import Config
Config.set("graphics", "width", "1280")
Config.set("graphics", "height", "720")
Config.set("graphics", "resizable", "1")
Config.set("input", "mouse", "mouse,multitouch_on_demand")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager, FadeTransition
from kivy.uix.widget import Widget
import random
import time

Window.clearcolor = (0.025, 0.045, 0.11, 1)
Window.softinput_mode = "below_target"


def style_button(text, font_size=16, bg=(0.12, 0.28, 0.58, 0.92)):
    b = Button(text=text, font_size=font_size, color=(1, 1, 1, 1),
               background_normal="", background_down="", background_color=bg,
               bold=False)
    return b


class Backdrop(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.025, 0.045, 0.12, 1)
            self.bg = Rectangle(pos=self.pos, size=self.size)
            Color(0.06, 0.15, 0.34, 0.72)
            self.glow1 = Ellipse(size=(dp(560), dp(560)), pos=(dp(460), dp(130)))
            Color(0.08, 0.34, 0.55, 0.20)
            self.glow2 = Ellipse(size=(dp(700), dp(260)), pos=(dp(250), dp(-100)))
        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *_):
        self.bg.pos, self.bg.size = self.pos, self.size
        self.glow1.pos = (self.x + self.width * .38, self.y + self.height * .18)
        self.glow2.pos = (self.x + self.width * .20, self.y - self.height * .12)


class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.generation = "PS5"
        root = Backdrop()
        self.add_widget(root)

        top = BoxLayout(size_hint=(1, None), height=dp(58), padding=[dp(30), dp(8)], spacing=dp(12))
        top.add_widget(Label(text="[b]PLAY[/b] [color=55baff]STATION[/color]", markup=True,
                             font_size="23sp", halign="left"))
        top.add_widget(Label(text="Профиль  •  Пользователь 1     ◉  19:30",
                             font_size="14sp", halign="right", color=(.78,.86,1,1)))
        root.add_widget(top)

        self.title = Label(text="Главное меню  /  PS5", size_hint=(None, None),
                           pos_hint={"x": .045, "top": .88}, size_hint_x=.7,
                           font_size="25sp", halign="left", color=(1,1,1,1))
        root.add_widget(self.title)

        tabs = BoxLayout(size_hint=(None, None), size=(dp(450), dp(42)),
                         pos_hint={"right": .96, "top": .91}, spacing=dp(7))
        for gen in ("PS3", "PS4", "PS5"):
            btn = style_button(gen, 15, (.10,.30,.55,.88))
            btn.bind(on_release=lambda inst, g=gen: self.set_generation(g))
            tabs.add_widget(btn)
        root.add_widget(tabs)

        self.cards = GridLayout(cols=4, spacing=dp(14), size_hint=(.91, .40),
                                pos_hint={"center_x": .5, "center_y": .49})
        root.add_widget(self.cards)
        self.fill_cards()

        bottom = BoxLayout(size_hint=(1, None), height=dp(56), padding=[dp(28), dp(6)])
        bottom.add_widget(Label(text="◯ Выбрать     ✕ Назад     △ Параметры",
                                color=(.72,.82,.98,1), font_size="13sp", halign="left"))
        bottom.add_widget(Label(text="Fan-made console interface • Python",
                                color=(.48,.61,.8,1), font_size="12sp", halign="right"))
        root.add_widget(bottom)

    def set_generation(self, gen):
        self.generation = gen
        self.title.text = f"Главное меню  /  {gen}"
        self.fill_cards()

    def fill_cards(self):
        self.cards.clear_widgets()
        entries = [
            ("Игры", "🎮", "gamehub"),
            ("Snake", "🐍", "snake"),
            ("Реакция", "⚡", "reaction"),
            ("Медиа", "♫", "media"),
        ]
        for title, symbol, target in entries:
            btn = style_button(f"{symbol}\\n{title}", 20, (.08, .20, .40, .88))
            btn.bind(on_release=lambda inst, t=target: self.open_target(t))
            self.cards.add_widget(btn)

    def open_target(self, target):
        if target == "snake":
            self.manager.current = "snake"
        elif target == "reaction":
            self.manager.current = "reaction"
        else:
            self.manager.current = "gamehub" if target == "gamehub" else "media"


class SimplePage(Screen):
    def __init__(self, heading, body, **kwargs):
        super().__init__(**kwargs)
        root = Backdrop()
        self.add_widget(root)
        box = BoxLayout(orientation="vertical", padding=dp(32), spacing=dp(20))
        box.add_widget(Label(text=heading, font_size="30sp", size_hint=(1,.2)))
        box.add_widget(Label(text=body, font_size="18sp", halign="center", valign="middle"))
        back = style_button("←  На главный экран", 17)
        back.size_hint=(None,None); back.size=(dp(250),dp(52))
        back.pos_hint={"center_x":.5}
        back.bind(on_release=lambda *_: setattr(self.manager, "current", "home"))
        box.add_widget(back)
        root.add_widget(box)


class SnakeGame(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.root_box = Backdrop()
        self.add_widget(self.root_box)
        layout = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(8))
        header = BoxLayout(size_hint=(1,None), height=dp(48))
        header.add_widget(Label(text="SNAKE  •  Мини-игра", font_size="24sp", halign="left"))
        self.score_label = Label(text="Счёт: 0", font_size="17sp")
        header.add_widget(self.score_label)
        back = style_button("В меню", 14)
        back.size_hint=(None,1); back.width=dp(110)
        back.bind(on_release=lambda *_: self.leave())
        header.add_widget(back)
        layout.add_widget(header)

        self.board = SnakeBoard(size_hint=(1,1))
        layout.add_widget(self.board)
        controls = BoxLayout(size_hint=(1,None), height=dp(65), spacing=dp(8))
        for label, direction in [("↑","up"),("←","left"),("↓","down"),("→","right"),("Заново","reset")]:
            b=style_button(label, 20 if len(label)==1 else 14)
            b.bind(on_release=lambda inst, d=direction: self.board.command(d))
            controls.add_widget(b)
        layout.add_widget(controls)
        self.root_box.add_widget(layout)
        self.board.bind(score=lambda _, v: setattr(self.score_label, "text", f"Счёт: {v}"))

    def leave(self):
        self.board.stop()
        self.manager.current="home"


class SnakeBoard(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score=0
        self.reset()
        self.bind(pos=self.draw, size=self.draw)
        self.event = Clock.schedule_interval(self.tick, .16)

    def reset(self):
        self.snake=[(8,7),(7,7),(6,7)]
        self.direction=(1,0); self.food=(13,8); self.score=0
        self.dead=False
        self.draw()

    def stop(self):
        if self.event: self.event.cancel()

    def command(self, d):
        dirs={"up":(0,1),"down":(0,-1),"left":(-1,0),"right":(1,0)}
        if d=="reset": self.reset(); return
        nd=dirs[d]
        if nd != (-self.direction[0],-self.direction[1]): self.direction=nd

    def tick(self, dt):
        if self.dead: return
        x,y=self.snake[0]; dx,dy=self.direction
        head=(x+dx,y+dy)
        if not (0<=head[0]<20 and 0<=head[1]<12) or head in self.snake:
            self.dead=True; self.draw(); return
        self.snake.insert(0,head)
        if head==self.food:
            self.score+=1
            self.food=(random.randrange(20),random.randrange(12))
            self._score=self.score
            self.dispatch_score()
        else: self.snake.pop()
        self.draw()

    def dispatch_score(self):
        self._trigger_score = self.score
        # score property is mirrored by the screen through this event
        for cb in self._score_callbacks[:]:
            cb(self, self.score)

    _score_callbacks=[]
    def bind(self, **kwargs):
        score_cb=kwargs.pop("score", None)
        if score_cb:
            self._score_callbacks.append(score_cb)
        return super().bind(**kwargs)

    def draw(self, *_):
        self.canvas.clear()
        cw=self.width/20; ch=self.height/12
        with self.canvas:
            Color(.015,.035,.075,1); Rectangle(pos=self.pos,size=self.size)
            Color(.10,.19,.30,.55)
            for i in range(21): Line(points=[self.x+i*cw,self.y,self.x+i*cw,self.top],width=.5)
            for j in range(13): Line(points=[self.x,self.y+j*ch,self.right,self.y+j*ch],width=.5)
            Color(1,.25,.28,1); Ellipse(pos=(self.x+self.food[0]*cw+cw*.15,self.y+self.food[1]*ch+ch*.15),size=(cw*.7,ch*.7))
            for i,(sx,sy) in enumerate(self.snake):
                Color(.20,.95,.62,1) if i==0 else Color(.10,.65,.48,1)
                RoundedRectangle(pos=(self.x+sx*cw+2,self.y+sy*ch+2),size=(cw-4,ch-4),radius=[dp(4)])
            if self.dead:
                Color(0,0,0,.62); Rectangle(pos=self.pos,size=self.size)
                Color(1,1,1,1)
                # text overlay is supplied by the label below
        if self.dead:
            self.canvas.after.clear()
            with self.canvas.after:
                Color(1,1,1,1)
                # intentionally keep the board simple; restart with the button


class ReactionGame(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root=Backdrop(); self.add_widget(root)
        layout=BoxLayout(orientation="vertical", padding=dp(30), spacing=dp(18))
        top=BoxLayout(size_hint=(1,None),height=dp(50))
        top.add_widget(Label(text="REACTION TEST  •  Мини-игра",font_size="24sp",halign="left"))
        b=style_button("В меню",14); b.size_hint=(None,1); b.width=dp(120)
        b.bind(on_release=lambda *_: setattr(self.manager,"current","home"))
        top.add_widget(b); layout.add_widget(top)
        self.info=Label(text="Нажми «Старт», дождись зелёного сигнала\nи нажми большую кнопку как можно быстрее.",
                        font_size="20sp", halign="center")
        layout.add_widget(self.info)
        self.action=style_button("СТАРТ",24,(.10,.35,.68,1))
        self.action.bind(on_release=self.press)
        layout.add_widget(self.action)
        root.add_widget(layout)
        self.wait_event=None; self.started=None; self.ready=False; self.false_start=False

    def press(self,*_):
        if self.started is None and not self.ready:
            self.info.text="Жди зелёный сигнал…"
            self.action.text="ЖДИ"
            self.action.background_color=(.55,.28,.10,1)
            self.ready=False
            self.wait_event=Clock.schedule_once(self.go_green, random.uniform(1.5,4.0))
        elif self.ready:
            elapsed=(time.perf_counter()-self.started)*1000
            self.info.text=f"Твоя реакция: {elapsed:.0f} мс\nНажми «Старт», чтобы попробовать ещё раз."
            self.action.text="СТАРТ"
            self.action.background_color=(.10,.35,.68,1)
            self.ready=False; self.started=None
        else:
            if self.wait_event: self.wait_event.cancel()
            self.info.text="Слишком рано! Попробуй ещё раз."
            self.action.text="СТАРТ"
            self.action.background_color=(.10,.35,.68,1)
            self.ready=False; self.started=None

    def go_green(self,dt):
        self.ready=True; self.started=time.perf_counter()
        self.action.text="ЖМИ!"
        self.action.background_color=(.08,.62,.30,1)
        self.info.text="СЕЙЧАС!"


class ConsoleApp(App):
    def build(self):
        sm=ScreenManager(transition=FadeTransition(duration=.18))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(SnakeGame(name="snake"))
        sm.add_widget(ReactionGame(name="reaction"))
        sm.add_widget(SimplePage("Библиотека игр","Здесь собраны установленные мини-игры.\nВыбери Snake или Reaction на главном экране.",name="gamehub"))
        sm.add_widget(SimplePage("Медиа","Музыка, видео и приложения — демонстрационный раздел.",name="media"))
        Window.bind(on_keyboard=self.on_keyboard)
        return sm

    def on_keyboard(self, window, key, *args):
        sm=self.root
        if sm and sm.current=="snake":
            mapping={273:"up",274:"down",276:"left",275:"right"}
            if key in mapping:
                sm.get_screen("snake").board.command(mapping[key]); return True
            if key==27:
                sm.get_screen("snake").leave(); return True
        elif key==27 and sm:
            sm.current="home"; return True
        return False

if __name__ == "__main__":
    ConsoleApp().run()
