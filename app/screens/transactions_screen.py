from kivy.metrics import dp
from kivy.properties import ObjectProperty
from kivy.uix.scrollview import ScrollView
from kivy.uix.floatlayout import FloatLayout
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.tab import MDTabs, MDTabsBase
from kivymd.uix.list import MDList, OneLineAvatarIconListItem, IconLeftWidget, IconRightWidget
from kivymd.uix.button import MDFloatingActionButton, MDRaisedButton, MDTextButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.toast import toast

from ..api import ApiClient, ApiError

CATEGORIES = ["Все", "Покупки", "Аптеки", "Коммунальные", "Еда", "Транспорт", "Развлечения", "Прочее"]
CATEGORY_MAP = {
    "Покупки": "покупки",
    "Аптеки": "аптеки",
    "Коммунальные": "коммунальные",
    "Еда": "еда",
    "Транспорт": "транспорт",
    "Развлечения": "развлечения",
    "Прочее": "прочее",
}


class CategoryTab(FloatLayout, MDTabsBase):
    pass


class TransactionsScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_tab = "Все"
        self._build_ui()

    def _build_ui(self):
        self.tabs = MDTabs(background_color=(0.16, 0.45, 0.85, 1), text_color_normal=(1, 1, 1, 0.8))
        for name in CATEGORIES:
            self.tabs.add_widget(CategoryTab(title=name))
        self.tabs.bind(on_tab_switch=self._on_tab_switch)

        self.list = MDList()
        self.scroll = ScrollView()
        self.scroll.add_widget(self.list)
        self.empty_label = MDLabel(
            text="Нет записей в этой категории",
            halign="center",
            size_hint_y=None,
            height=dp(60),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
        )
        self.empty_label.opacity = 0

        layout = FloatLayout()
        layout.add_widget(self.tabs)
        layout.add_widget(self.scroll)
        layout.add_widget(self.empty_label)
        self.add_widget(layout)

        self.fab = MDFloatingActionButton(
            icon="plus",
            pos_hint={"center_x": 0.9, "center_y": 0.08},
            on_release=self._open_add_dialog,
        )
        self.add_widget(self.fab)

    def on_enter(self):
        self.refresh()

    def _on_tab_switch(self, instance_tabs, instance_tab, *args):
        self.current_tab = instance_tab.title
        self.refresh()

    def refresh(self):
        try:
            if self.current_tab == "Все":
                data = self.api.list_transactions()
            else:
                data = self.api.list_transactions(category=CATEGORY_MAP[self.current_tab])
        except ApiError as e:
            toast(str(e))
            return
        except Exception as e:
            toast(f"Ошибка сети: {e}")
            return

        self.list.clear_widgets()
        if not data:
            self.empty_label.text = "Нет записей в этой категории"
            self.empty_label.opacity = 1
            return
        self.empty_label.opacity = 0

        for tx in data:
            icon = "arrow-up" if tx["kind"] == "income" else "arrow-down"
            color = (0.2, 0.8, 0.3, 1) if tx["kind"] == "income" else (0.9, 0.3, 0.3, 1)
            text = f"{tx['category']}: {tx['amount']:.2f} руб."
            if tx["description"]:
                text += f"  ({tx['description']})"
            item = OneLineAvatarIconListItem(text=text)
            item.add_widget(IconLeftWidget(icon=icon, theme_text_color="Custom", text_color=color))
            item.add_widget(IconRightWidget(icon="delete", on_release=lambda w, t=tx: self._delete(t)))
            self.list.add_widget(item)

    def _delete(self, tx):
        try:
            self.api.delete_transaction(tx["id"])
            toast("Запись удалена")
            self.refresh()
        except Exception as e:
            toast(str(e))

    def _open_add_dialog(self, *args):
        if not hasattr(self, "_dialog") or self._dialog is None:
            self.amount_field = MDTextField(hint_text="Сумма", input_filter="float")
            self.desc_field = MDTextField(hint_text="Описание")
            self.cat_field = MDTextField(
                hint_text="Категория",
                helper_text="покупки/аптеки/коммунальные/еда/транспорт/развлечения/прочее",
            )
            self._dialog = MDDialog(
                title="Новая запись (расход)",
                type="custom",
                content_cls=MDBoxLayout(
                    orientation="vertical",
                    spacing=dp(8),
                    size_hint_y=None,
                    height=dp(200),
                    children=[self.amount_field, self.desc_field, self.cat_field],
                ),
                buttons=[
                    MDRaisedButton(text="Добавить", on_release=self._save_tx),
                    MDTextButton(text="Отмена", on_release=lambda *x: self._dialog.dismiss()),
                ],
            )
        self._dialog.open()

    def _save_tx(self, *args):
        try:
            amount = float(self.amount_field.text.replace(",", "."))
        except ValueError:
            toast("Введите корректную сумму")
            return
        category = self.cat_field.text.strip().lower() or "прочее"
        try:
            self.api.create_transaction(
                kind="expense", category=category, amount=amount, description=self.desc_field.text.strip()
            )
            self._dialog.dismiss()
            toast("Запись добавлена")
            self.refresh()
        except ApiError as e:
            toast(str(e))
        except Exception as e:
            toast(f"Ошибка сети: {e}")
