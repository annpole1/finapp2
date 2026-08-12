from kivy.metrics import dp
from kivy.properties import ObjectProperty
from kivy.uix.scrollview import ScrollView
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.list import MDList, OneLineIconListItem, IconRightWidget
from kivymd.uix.button import MDFloatingActionButton, MDRaisedButton, MDTextButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.toast import toast

from ..api import ApiClient, ApiError

PERIODS = {"день": "day", "неделя": "week", "месяц": "month"}


class PlannerScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        self.info_label = MDLabel(
            text="Лимиты расходов",
            halign="center",
            font_style="H6",
            size_hint_y=None,
            height=dp(40),
        )
        self.list = MDList()
        self.empty_label = MDLabel(
            text="Бюджеты не заданы. Нажмите +",
            halign="center",
            size_hint_y=None,
            height=dp(60),
        )

        scroll = ScrollView()
        box = MDBoxLayout(orientation="vertical", padding=dp(8), spacing=dp(8))
        box.add_widget(self.info_label)
        box.add_widget(self.list)
        box.add_widget(self.empty_label)
        scroll.add_widget(box)
        self.add_widget(scroll)

        self.fab = MDFloatingActionButton(
            icon="plus",
            pos_hint={"center_x": 0.9, "center_y": 0.08},
            on_release=self._open_add_dialog,
        )
        self.add_widget(self.fab)

    def on_enter(self):
        self.refresh()

    def refresh(self):
        try:
            data = self.api.list_budgets()
        except ApiError as e:
            toast(str(e))
            return
        except Exception as e:
            toast(f"Ошибка сети: {e}")
            return

        self.list.clear_widgets()
        if not data:
            self.empty_label.opacity = 1
            return
        self.empty_label.opacity = 0

        for b in data:
            category = b.get("category") or "общий"
            period_ru = {"day": "день", "week": "неделя", "month": "месяц"}.get(b["period"], b["period"])
            item = OneLineIconListItem(text=f"{category} ({period_ru}): {b['limit_amount']:.2f} руб.")
            item.add_widget(IconRightWidget(icon="delete", on_release=lambda w, x=b: self._delete(x)))
            self.list.add_widget(item)

    def _delete(self, budget):
        try:
            self.api.delete_budget(budget["id"])
            toast("Бюджет удалён")
            self.refresh()
        except Exception as e:
            toast(str(e))

    def _open_add_dialog(self, *args):
        if not hasattr(self, "_dialog") or self._dialog is None:
            self.limit_field = MDTextField(hint_text="Сумма лимита", input_filter="float")
            self.period_field = MDTextField(hint_text="Период (день/неделя/месяц)")
            self.category_field = MDTextField(
                hint_text="Категория",
                helper_text="оставьте пустым для общего бюджета",
            )
            self._dialog = MDDialog(
                title="Новый бюджет",
                type="custom",
                content_cls=MDBoxLayout(
                    orientation="vertical",
                    spacing=dp(8),
                    size_hint_y=None,
                    height=dp(200),
                    children=[self.limit_field, self.period_field, self.category_field],
                ),
                buttons=[
                    MDRaisedButton(text="Сохранить", on_release=self._save),
                    MDTextButton(text="Отмена", on_release=lambda *x: self._dialog.dismiss()),
                ],
            )
        self._dialog.open()

    def _save(self, *args):
        try:
            limit = float(self.limit_field.text.replace(",", "."))
        except ValueError:
            toast("Введите корректную сумму")
            return
        period_raw = self.period_field.text.strip().lower() or "месяц"
        period = PERIODS.get(period_raw, period_raw)
        category = self.category_field.text.strip().lower() or None
        try:
            self.api.create_budget(period, category, limit)
            self._dialog.dismiss()
            toast("Бюджет сохранён")
            self.refresh()
        except ApiError as e:
            toast(str(e))
        except Exception as e:
            toast(f"Ошибка сети: {e}")
