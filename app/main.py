from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.properties import ObjectProperty
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.bottomnavigation import MDBottomNavigation, MDBottomNavigationItem
from kivymd.uix.boxlayout import MDBoxLayout

from .api import ApiClient
from .screens.login_screen import LoginScreen
from .screens.transactions_screen import TransactionsScreen
from .screens.stats_screen import StatsScreen
from .screens.planner_screen import PlannerScreen


class MainScreen(MDScreen):
    api: ApiClient = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        self.transactions = TransactionsScreen(api=self.api)
        self.planner = PlannerScreen(api=self.api)
        self.stats = StatsScreen(api=self.api)

        nav = MDBottomNavigation(panel_color=(0.95, 0.97, 1, 1))

        tab_transactions = MDBottomNavigationItem(name="transactions", text="Расходы", icon="wallet")
        tab_transactions.add_widget(self.transactions)
        nav.add_widget(tab_transactions)

        tab_planner = MDBottomNavigationItem(name="planner", text="Планер", icon="calendar-check")
        tab_planner.add_widget(self.planner)
        nav.add_widget(tab_planner)

        tab_stats = MDBottomNavigationItem(name="stats", text="Статистика", icon="chart-pie")
        tab_stats.add_widget(self.stats)
        nav.add_widget(tab_stats)

        nav.bind(current=self._on_nav)

        layout = MDBoxLayout(orientation="vertical")
        layout.add_widget(nav)
        self.add_widget(layout)

    def _on_nav(self, panel, current, *args):
        if current == "transactions":
            self.transactions.refresh()
        elif current == "planner":
            self.planner.refresh()
        elif current == "stats":
            self.stats._load()


class FinApp(MDApp):
    api = ObjectProperty(None)

    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Light"
        self.api = ApiClient()

        sm = ScreenManager()
        self.login_screen = LoginScreen(api=self.api, name="login")
        self.main_screen = MainScreen(api=self.api, name="main")
        sm.add_widget(self.login_screen)
        sm.add_widget(self.main_screen)
        return sm
