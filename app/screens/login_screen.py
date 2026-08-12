from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDRectangleFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivy.metrics import dp
from kivy.properties import ObjectProperty

from ..api import ApiClient, ApiError


class LoginScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        self.add_widget(MDLabel(
            text="FinApp",
            halign="center",
            font_style="H4",
            bold=True,
            pos_hint={"center_x": 0.5, "top": 0.95},
        ))

        self.username_field = MDTextField(
            hint_text="Логин",
            size_hint=(0.8, None),
            height=dp(48),
            pos_hint={"center_x": 0.5, "center_y": 0.62},
        )
        self.password_field = MDTextField(
            hint_text="Пароль",
            password=True,
            size_hint=(0.8, None),
            height=dp(48),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
        )
        self.email_field = MDTextField(
            hint_text="Email (для регистрации)",
            size_hint=(0.8, None),
            height=dp(48),
            pos_hint={"center_x": 0.5, "center_y": 0.38},
            helper_text="Заполните, если создаёте аккаунт",
            helper_text_mode="on_focus",
        )
        self.error_label = MDLabel(
            text="",
            halign="center",
            theme_text_color="Error",
            size_hint=(0.9, None),
            height=dp(30),
            pos_hint={"center_x": 0.5, "center_y": 0.29},
        )

        self.login_btn = MDRectangleFlatButton(
            text="Войти",
            pos_hint={"center_x": 0.5, "center_y": 0.22},
            on_release=self._on_login,
        )
        self.register_btn = MDRectangleFlatButton(
            text="Зарегистрироваться",
            pos_hint={"center_x": 0.5, "center_y": 0.15},
            on_release=self._on_register,
        )

        for w in (self.username_field, self.password_field, self.email_field,
                  self.error_label, self.login_btn, self.register_btn):
            self.add_widget(w)

    def _on_login(self, *args):
        self._submit(login=True)

    def _on_register(self, *args):
        self._submit(login=False)

    def _submit(self, login: bool):
        username = self.username_field.text.strip()
        password = self.password_field.text
        email = self.email_field.text.strip()

        if not username or not password:
            self.error_label.text = "Заполните логин и пароль"
            return

        try:
            if login:
                data = self.api.login(username, password)
            else:
                if not email:
                    self.error_label.text = "Укажите email для регистрации"
                    return
                data = self.api.register(email, username, password)

            self.api.token = data["access_token"]
            self.api.user = data["user"]
            self.error_label.text = ""
            self.manager.current = "main"
        except ApiError as e:
            self.error_label.text = str(e)
        except Exception as e:
            self.error_label.text = f"Ошибка сети: {e}"
