import json
import os
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.textinput import TextInput

BG = (0.10, 0.11, 0.15, 1)
PANEL = (0.16, 0.18, 0.24, 1)
ACCENT = (0.35, 0.75, 0.95, 1)
GOLD = (0.95, 0.78, 0.30, 1)
GREEN = (0.35, 0.80, 0.45, 1)
RED = (0.90, 0.35, 0.35, 1)
TEXT = (0.92, 0.94, 0.97, 1)
MUTED = (0.55, 0.60, 0.68, 1)


def default_state():
    return {
        "xp": 0,
        "level": 1,
        "quests": {
            "laptop": {
                "title": "Ноутбук",
                "unlocked": True,
                "tasks": [
                    {"text": "Открыть накопительный счёт", "done": False, "xp": 20,
                     "tip": "Заведи отдельную карту, куда откладываешь только на ноутбук."},
                    {"text": "Сделать 1-ю игру на телефоне", "done": False, "xp": 50,
                     "tip": "Начни с клона Flappy Bird или змейки. Цель - законченная игра."},
                    {"text": "Выложить игру на GitHub", "done": False, "xp": 30,
                     "tip": "Создай репозиторий, добавь README. Это твоё портфолио."},
                    {"text": "Накопить 15 000 руб", "done": False, "xp": 80,
                     "tip": "Откладывай 50-70% дохода. Заведи таблицу накоплений."},
                    {"text": "Накопить 30 000 руб", "done": False, "xp": 120,
                     "tip": "Параллельно бери мелкие заказы на фрилансе."},
                    {"text": "Накопить 50 000 руб", "done": False, "xp": 200,
                     "tip": "Можно брать б/у за 35-40 тыс. и купить раньше."},
                    {"text": "Купить ноутбук!", "done": False, "xp": 500,
                     "tip": "Проверь ОЗУ (16 ГБ минимум), SSD и батарею."},
                ],
            },
            "debts": {
                "title": "Узелки долгов",
                "unlocked": True,
                "tasks": [
                    {"text": "Узелок 1: Кредит - 100 000 руб", "done": False, "xp": 100,
                     "tip": "Узнай точную сумму и график. Составь план выплат."},
                    {"text": "Узелок 2: Комбат - 115 000 руб", "done": False, "xp": 100,
                     "tip": "Уточни, есть ли переплата и штрафы. Зафиксируй сумму."},
                    {"text": "Узелок 3: Займы - 50 000 руб", "done": False, "xp": 100,
                     "tip": "Сначала гаси самые дорогие по процентам."},
                    {"text": "Закрыть 1 узелок полностью", "done": False, "xp": 300,
                     "tip": "Не распыляйся - сначала один долг целиком."},
                    {"text": "Закрыть все узелки!", "done": False, "xp": 1000,
                     "tip": "Свобода от долгов - твой главный ресурс для роста."},
                ],
            },
            "upgrade": {
                "title": "Улучшение ноутбука",
                "unlocked": False,
                "tasks": [
                    {"text": "Накопить на ОЗУ 32 ГБ", "done": False, "xp": 150,
                     "tip": "32 ГБ - комфорт для Unity + эмулятор."},
                    {"text": "Накопить на SSD 1 ТБ", "done": False, "xp": 120,
                     "tip": "Быстрый SSD = быстрее сборка APK."},
                    {"text": "Накопить на мышь и подставку", "done": False, "xp": 60,
                     "tip": "Мелочи, но руки скажут спасибо."},
                    {"text": "Купить более мощный ноутбук!", "done": False, "xp": 700,
                     "tip": "Целься в 16+ ГБ ОЗУ, Ryzen 5 / i5 и выше."},
                ],
            },
            "work": {
                "title": "Работа: учиться программировать игры",
                "unlocked": True,
                "tasks": [
                    {"text": "Пройти основы GDScript / Python", "done": False, "xp": 80,
                     "tip": "1 час в день - через месяц будет результат."},
                    {"text": "Сделать 3 маленькие игры", "done": False, "xp": 150,
                     "tip": "Каждая - не больше недели. Законченное важнее идеального."},
                    {"text": "Оформить портфолио на GitHub", "done": False, "xp": 100,
                     "tip": "README, скриншоты, описание. Без этого заказов не дадут."},
                    {"text": "Взять первый заказ на фрилансе", "done": False, "xp": 300,
                     "tip": "Начни с мелкого: доработка UI, простой клон."},
                    {"text": "Получить первый доход с игр", "done": False, "xp": 400,
                     "tip": "AdMob или продажа. Даже 500 руб - это старт."},
                ],
            },
        },
        "local_quests": [],
    }


class Storage:
    def __init__(self, path="questlog_save.json"):
        self.path = path
        self.data = self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                base = default_state()
                base.update(saved)
                return base
            except Exception:
                return default_state()
        return default_state()

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Save error:", e)


def xp_for_level(level):
    return 100 * level


def show_popup(title, body, button="Ок"):
    popup = Popup(
        title=title,
        title_color=GOLD,
        title_size=dp(18),
        size_hint=(0.9, 0.75),
        background="",
        background_color=BG,
        separator_color=GOLD,
    )
    box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
    label = Label(
        text=body,
        halign="left",
        valign="top",
        color=TEXT,
        font_size=dp(15),
    )
    label.bind(size=lambda inst, *_: setattr(inst, "text_size", (inst.width, None)))
    btn = Button(
        text=button,
        size_hint_y=None,
        height=dp(48),
        background_color=ACCENT,
        color=TEXT,
    )
    btn.bind(on_release=lambda *_: popup.dismiss())
    box.add_widget(label)
    box.add_widget(btn)
    popup.content = box
    popup.open()


def show_tip_and_motivation(quest_title, task_text, tip, old_level, new_level, next_text):
    body = "Задание выполнено: " + task_text + "\n\n"
    body += "Совет: " + tip + "\n\n"
    if new_level > old_level:
        body += "Уровень повышен! " + str(old_level) + " -> " + str(new_level) + "\n\n"
    if next_text != "":
        body += "Следующее задание: " + next_text + "\n\n"
        body += "Ты становишься ближе к цели. Не останавливайся - один шаг сегодня = огромная разница через месяц!"
    else:
        body += "Квест полностью пройден! Ты молодец!\n"
        body += "Пора браться за следующий квест - там новые вершины."
    show_popup("Квест: " + quest_title, body, button="Вперёд!")


class HomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        self.header = Label(
            text="",
            font_size=dp(20),
            bold=True,
            color=GOLD,
            size_hint_y=None,
            height=dp(40),
        )
        self.root_box.add_widget(self.header)

        self.xp_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(24))
        self.root_box.add_widget(self.xp_bar)

        self.xp_label = Label(
            text="",
            font_size=dp(13),
            color=MUTED,
            size_hint_y=None,
            height=dp(20),
        )
        self.root_box.add_widget(self.xp_label)

        add_btn = Button(
            text="Добавить локальный квест",
            size_hint_y=None,
            height=dp(42),
            background_color=GREEN,
            color=TEXT,
        )
        add_btn.bind(on_release=lambda *_: self.open_add_quest())
        self.root_box.add_widget(add_btn)

        scroll = ScrollView(size_hint=(1, 1))
        self.quest_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(8),
            padding=dp(4),
        )
        self.quest_list.bind(minimum_height=self.quest_list.setter("height"))
        scroll.add_widget(self.quest_list)
        self.root_box.add_widget(scroll)

        self.add_widget(self.root_box)

    def refresh(self):
        app = App.get_running_app()
        st = app.store.data
        need = xp_for_level(st["level"])

        self.header.text = "Уровень " + str(st["level"])
        self.xp_bar.max = need
        self.xp_bar.value = st["xp"]
        self.xp_label.text = "Опыт: " + str(st["xp"]) + " / " + str(need)

        self.quest_list.clear_widgets()

        keys = list(st["quests"].keys())
        for key in keys:
            self.add_quest_card(key, st["quests"][key], False)

        for i in range(len(st["local_quests"])):
            self.add_quest_card(i, st["local_quests"][i], True)

    def add_quest_card(self, key, quest, local):
        card = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(10),
            spacing=dp(6),
        )
        card.bind(minimum_height=card.setter("height"))

        done_count = 0
        for t in quest["tasks"]:
            if t["done"]:
                done_count += 1
        total = len(quest["tasks"])
        locked = not quest.get("unlocked", True)

        title = quest["title"]
        if locked:
            title = title + " (заблокировано)"
        title = title + "  " + str(done_count) + "/" + str(total)

        title_lbl = Label(
            text=title,
            font_size=dp(16),
            bold=True,
            color=GOLD if not locked else MUTED,
            size_hint_y=None,
            height=dp(26),
            halign="left",
            text_size=(dp(300), None),
        )
        card.add_widget(title_lbl)

        if locked:
            hint = Label(
                text="Откроется после прохождения квеста Ноутбук",
                font_size=dp(12),
                color=MUTED,
                size_hint_y=None,
                height=dp(20),
            )
            card.add_widget(hint)
        else:
            btn = Button(
                text="Открыть квест",
                size_hint_y=None,
                height=dp(38),
                background_color=ACCENT,
                color=TEXT,
            )
            btn.bind(on_release=lambda *_, k=key, l=local: self.open_quest(k, l))
            card.add_widget(btn)

        self.quest_list.add_widget(card)

    def open_quest(self, key, local):
        app = App.get_running_app()
        app.current_quest = (key, local)
        app.sm.current = "quest"
        app.quest.refresh()

    def open_add_quest(self):
        content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        title_input = TextInput(
            hint_text="Название квеста",
            multiline=False,
            size_hint_y=None,
            height=dp(44),
        )
        tasks_input = TextInput(hint_text="Задания (по одному в строке)", multiline=True)
        content.add_widget(title_input)
        content.add_widget(tasks_input)

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        ok = Button(text="Создать", background_color=GREEN, color=TEXT)
        cancel = Button(text="Отмена", background_color=RED, color=TEXT)
        row.add_widget(ok)
        row.add_widget(cancel)
        content.add_widget(row)

        popup = Popup(
            title="Новый локальный квест",
            title_color=GOLD,
            title_size=dp(16),
            content=content,
            size_hint=(0.92, 0.75),
            background_color=BG,
            separator_color=GOLD,
        )

        def create(*_):
            title = title_input.text.strip()
            lines = []
            for line in tasks_input.text.splitlines():
                if line.strip() != "":
                    lines.append(line.strip())
            if title == "" or len(lines) == 0:
                show_popup("Ошибка", "Введите название и хотя бы одно задание.")
                return
            tasks = []
            for line in lines:
                tasks.append({
                    "text": line,
                    "done": False,
                    "xp": 30,
                    "tip": "Выполняй по одному шагу в день.",
                })
            app = App.get_running_app()
            app.store.data["local_quests"].append({
                "title": title,
                "unlocked": True,
                "tasks": tasks,
            })
            app.store.save()
            popup.dismiss()
            self.refresh()

        ok.bind(on_release=create)
        cancel.bind(on_release=lambda *_: popup.dismiss())
        popup.open()


class QuestScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.root_box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        top = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        back = Button(text="Назад", background_color=PANEL, color=TEXT)
        back.bind(on_release=lambda *_: self.go_home())
        top.add_widget(back)
        self.title_lbl = Label(text="", font_size=dp(16), color=GOLD, bold=True)
        top.add_widget(self.title_lbl)
        self.root_box.add_widget(top)

        scroll = ScrollView()
        self.task_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=dp(6),
            padding=dp(4),
        )
        self.task_list.bind(minimum_height=self.task_list.setter("height"))
        scroll.add_widget(self.task_list)
        self.root_box.add_widget(scroll)

        self.add_widget(self.root_box)

    def go_home(self):
        App.get_running_app().sm.current = "home"

    def refresh(self):
        app = App.get_running_app()
        key, local = app.current_quest
        st = app.store.data
        if key is None:
            return
        if local:
            quest = st["local_quests"][key]
        else:
            quest = st["quests"][key]
        self.title_lbl.text = quest["title"]
        self.task_list.clear_widgets()

        for idx in range(len(quest["tasks"])):
            task = quest["tasks"][idx]
            done = task["done"]
            mark = "V  " if done else "O  "
            btn_text = mark + task["text"] + "   (+" + str(task["xp"]) + " XP)"
            btn = Button(
                text=btn_text,
                size_hint_y=None,
                height=dp(60),
                background_color=GREEN if done else PANEL,
                color=TEXT,
                halign="left",
                text_size=(dp(320), None),
            )
            btn.bind(on_release=lambda *_, i=idx: self.toggle(i))
            self.task_list.add_widget(btn)

        if local:
            del_btn = Button(
                text="Удалить квест",
                size_hint_y=None,
                height=dp(48),
                background_color=RED,
                color=TEXT,
            )
            del_btn.bind(on_release=lambda *_: self.delete_local())
            self.task_list.add_widget(del_btn)

    def toggle(self, idx):
        app = App.get_running_app()
        key, local = app.current_quest
        st = app.store.data
        if local:
            quest = st["local_quests"][key]
        else:
            quest = st["quests"][key]
        task = quest["tasks"][idx]

        if task["done"]:
            task["done"] = False
            st["xp"] = max(0, st["xp"] - task["xp"])
            app.store.save()
            self.refresh()
            return

        task["done"] = True
        old_level = st["level"]
        st["xp"] += task["xp"]
        while st["xp"] >= xp_for_level(st["level"]):
            st["xp"] -= xp_for_level(st["level"])
            st["level"] += 1
        new_level = st["level"]

        all_done = True
        for t in quest["tasks"]:
            if not t["done"]:
                all_done = False
                break

        if all_done and not local and key == "laptop":
            st["quests"]["upgrade"]["unlocked"] = True

        next_text = ""
        for t in quest["tasks"]:
            if not t["done"]:
                next_text = t["text"]
                break

        app.store.save()

        show_tip_and_motivation(
            quest["title"],
            task["text"],
            task["tip"],
            old_level,
            new_level,
            next_text,
        )
        self.refresh()

    def delete_local(self):
        app = App.get_running_app()
        key, local = app.current_quest
        if not local:
            return
        del app.store.data["local_quests"][key]
        app.store.save()
        app.sm.current = "home"
        app.home.refresh()


class Notifier:
    def __init__(self, app):
        self.app = app
        self.fired_today = set()
        self.last_date = None
        Clock.schedule_interval(self.tick, 30)

    def tick(self, dt):
        now = datetime.now()
        today = now.date()
        if self.last_date != today:
            self.last_date = today
            self.fired_today = set()

        h = now.hour
        m = now.minute

        if h == 6 and m == 0 and "morning" not in self.fired_today:
            self.fired_today.add("morning")
            self.show_notification("morning")

        if h == 21 and m == 30 and "evening" not in self.fired_today:
            self.fired_today.add("evening")
            self.show_notification("evening")

    def show_notification(self, tag):
        st = self.app.store.data
        active = []
        for key in st["quests"]:
            q = st["quests"][key]
            if not q.get("unlocked", True):
                continue
            for t in q["tasks"]:
                if not t["done"]:
                    active.append("- " + t["text"] + " (" + q["title"] + ")")
        for q in st["local_quests"]:
            for t in q["tasks"]:
                if not t["done"]:
                    active.append("- " + t["text"] + " (" + q["title"] + ")")

        if len(active) == 0:
            body = "Все задания выполнены! Ты сегодня молодец."
        else:
            if tag == "morning":
                header = "Доброе утро!"
            else:
                header = "Вечерний чек-ин!"
            body = header + "\n\nСейчас активны задания:\n\n"
            limit = 15
            if len(active) > limit:
                body = body + "\n".join(active[:limit])
                body = body + "\n...и ещё " + str(len(active) - limit)
            else:
                body = body + "\n".join(active)

        show_popup("Напоминание о квестах", body, button="Принято")


class QuestLogApp(App):
    current_quest = (None, None)

    def build(self):
        Window.clearcolor = BG
        self.store = Storage()
        self.sm = ScreenManager()
        self.home = HomeScreen(name="home")
        self.quest = QuestScreen(name="quest")
        self.sm.add_widget(self.home)
        self.sm.add_widget(self.quest)
        self.notifier = Notifier(self)
        Clock.schedule_once(lambda dt: self.home.refresh(), 0)
        return self.sm

    def on_start(self):
        self.home.refresh()


if __name__ == "__main__":
    QuestLogApp().run()
