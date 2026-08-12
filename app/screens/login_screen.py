import json
import os

from kivy.metrics import dp
from kivy.properties import ObjectProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDFillRoundFlatIconButton, MDTextButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.card import MDCard
from kivymd.uix.segmentedcontrol import MDSegmentedControl, MDSegmentedControlItem

from ..api import ApiClient, ApiError

APP_NAME = "Финкомпас"
SLOGAN = "Доходы, расходы и планы — в одном месте"


class LoginScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.mode = "login"
        self._build_ui()
        self._load_saved_username()

    def _config_path(self):
        return os.path.join(os.path.expanduser("~"), ".finapp_config.json")

    def _load_saved_username(self):
        try:
            with open(self._config_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
            self.username_field.text = data.get("username", "")
        except (OSError, ValueError):
            pass

    def _save_username(self):
        try:
            with open(self._config_path(), "w", encoding="utf-8") as f:
                json.dump({"username": self.username_field.text.strip()}, f)
        except OSError:
            pass

    def _build_ui(self):
        bg = FloatLayout()

        bg.add_widget(MDLabel(
            text=APP_NAME,
            halign="center",
            font_style="H3",
            bold=True,
            pos_hint={"center_x": 0.5, "center_y": 0.8},
        ))
        bg.add_widget(MDLabel(
            text=SLOGAN,
            halign="center",
            theme_text_color="Secondary",
            pos_hint={"center_x": 0.5, "center_y": 0.72},
        ))
        bg.add_widget(MDIcon(
            icon="compass",
            halign="center",
            font_size=dp(72),
            pos_hint={"center_x": 0.5, "center_y": 0.62},
        ))

        card = MDCard(
            size_hint=(0.88, None),
            height=dp(400),
            pos_hint={"center_x": 0.5, "center_y": 0.34},
            radius=[dp(16)],
            elevation=2,
        )
        card_content = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))

        self.segmented = MDSegmentedControl(
            size_hint=(1, None),
            height=dp(44),
            on_active=self._on_mode_change,
        )
        self.segmented.add_widget(MDSegmentedControlItem(text="Вход"))
        self.segmented.add_widget(MDSegmentedControlItem(text="Регистрация"))
        card_content.add_widget(self.segmented)

        self.username_field = MDTextField(
            hint_text="Логин",
            mode="fill",
            size_hint=(1, None),
            height=dp(48),
        )
        self.password_box = BoxLayout(orientation="vertical", size_hint=(1, None), height=dp(48))
        self.password_field = MDTextField(
            hint_text="Пароль",
            mode="fill",
            password=True,
            size_hint=(1, None),
            height=dp(48),
        )
        self.eye_btn = MDIconButton(
            icon="eye-off",
            pos_hint={"right": 0.99, "center_y": 0.55},
            on_release=self._toggle_password,
        )
        self.password_box.add_widget(self.password_field)
        self.password_box.add_widget(self.eye_btn)

        self.confirm_field = MDTextField(
            hint_text="Повторите пароль",
            mode="fill",
            password=True,
            size_hint=(1, None),
            height=dp(48),
        )

        self.email_field = MDTextField(
            hint_text="Email",
            mode="fill",
            size_hint=(1, None),
            height=dp(48),
        )

        self.error_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Error",
            size_hint_y=None,
            height=dp(24),
        )

        self.submit_btn = MDFillRoundFlatIconButton(
            text="Войти",
            icon="login",
            pos_hint={"center_x": 0.5},
            size_hint=(1, None),
            height=dp(48),
            on_release=self._on_submit,
        )

        card_content.add_widget(self.username_field)
        card_content.add_widget(self.password_box)
        card_content.add_widget(self.email_field)
        card_content.add_widget(self.confirm_field)
        card_content.add_widget(self.error_label)
        card_content.add_widget(self.submit_btn)

        card.add_widget(card_content)
        bg.add_widget(card)
        self.add_widget(bg)

        self._set_mode("login")

    def _on_mode_change(self, segmented, *args):
        active = segmented.current_active_segment
        if active:
            self._set_mode("login" if active.text == "Вход" else "register")

    def _set_mode(self, mode: str):
        self.mode = mode
        is_register = mode == "register"
        self.email_field.opacity = 1 if is_register else 0
        self.confirm_field.opacity = 1 if is_register else 0
        self.email_field.disabled = not is_register
        self.confirm_field.disabled = not is_register
        self.submit_btn.text = "Зарегистрироваться" if is_register else "Войти"
        self.submit_btn.icon = "account-plus" if is_register else "login"
        self.error_label.text = ""

    def _toggle_password(self, *args):
        show = not self.password_field.password
        self.password_field.password = show
        self.eye_btn.icon = "eye" if show else "eye-off"

    def _on_submit(self, *args):
        username = self.username_field.text.strip()
        password = self.password_field.text
        email = self.email_field.text.strip()

        if not username or not password:
            self.error_label.text = "Заполните логин и пароль"
            return

        try:
            if self.mode == "login":
                data = self.api.login(username, password)
            else:
                if not email:
                    self.error_label.text = "Укажите email"
                    return
                if not password == self.confirm_field.text:
                    self.error_label.text = "Пароли не совпадают"
                    return
                if len(password) < 6:
                    self.error_label.text = "Пароль должен быть не короче 6 символов"
                    return
                data = self.api.register(email, username, password)

            self.api.token = data["access_token"]
            self.api.user = data["user"]
            self._save_username()
            self.error_label.text = ""
            self.manager.current = "main"
        except ApiError as e:
            self.error_label.text = str(e)
        except Exception as e:
            self.error_label.text = f"Ошибка сети: {e}"
