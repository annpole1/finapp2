from kivy.metrics import dp
from kivy.properties import ObjectProperty
from kivy.uix.scrollview import ScrollView
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.toast import toast

from ..api import ApiClient, ApiError


class StatsScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def _build_ui(self):
        self.total_income_label = MDLabel(
            text="Доходы: --",
            halign="center",
            font_style="H6",
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(40),
        )
        self.total_expense_label = MDLabel(
            text="Расходы: --",
            halign="center",
            font_style="H6",
            theme_text_color="Error",
            size_hint_y=None,
            height=dp(40),
        )
        self.by_category_label = MDLabel(
            text="",
            halign="left",
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(300),
        )

        content = MDBoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        content.add_widget(self.total_income_label)
        content.add_widget(self.total_expense_label)
        content.add_widget(self.by_category_label)

        scroll = ScrollView()
        scroll.add_widget(content)
        self.add_widget(scroll)

    def on_enter(self):
        self._load()

    def _load(self):
        try:
            data = self.api.get_stats()
        except ApiError as e:
            toast(str(e))
            return
        except Exception as e:
            toast(f"Ошибка сети: {e}")
            return

        self.total_income_label.text = f"Доходы: {data['total_income']:.2f} руб."
        self.total_expense_label.text = f"Расходы: {data['total_expense']:.2f} руб."

        lines = ["Расходы по категориям:\n"]
        by_cat = data["by_category"]
        if not by_cat:
            lines.append("Пока нет данных")
        else:
            total = max(data["total_expense"], 1.0)
            for cat, amount in sorted(by_cat.items(), key=lambda x: -x[1]):
                percent = amount / total * 100
                lines.append(f"• {cat}: {amount:.2f} руб. ({percent:.0f}%)")
        self.by_category_label.text = "\n".join(lines)
