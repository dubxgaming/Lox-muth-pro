from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.properties import StringProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.utils import platform
from kivy.core.text import LabelBase
from pathlib import Path
from core.calculator import calculate
from core.formatting import format_result
from engines.algebra import solve_equation
from engines.calculus import derivative, indefinite_integral

# Bundle the English Lato typeface so the app does not depend on system fonts.
BASE_DIR = Path(__file__).resolve().parent
FONT_DIR = BASE_DIR / "fonts"
LabelBase.register(
    name="LuxeLato",
    fn_regular=str(FONT_DIR / "Lato-Regular.ttf"),
    fn_bold=str(FONT_DIR / "Lato-Bold.ttf"),
)

KV = r"""
<LuxeButton@Button>:
    background_normal: ''
    background_down: ''
    background_color: (0.20, 0.18, 0.14, 1) if not self.state == 'down' else (0.42, 0.32, 0.16, 1)
    color: (0.91, 0.77, 0.45, 1)
    font_size: '18sp'
    bold: True
    size_hint_y: None
    height: dp(54)

<LuxeRoot>:
    orientation: 'vertical'
    spacing: dp(8)
    padding: dp(12)
    canvas.before:
        Color:
            rgba: (0.045, 0.045, 0.05, 1)
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: dp(48)
        Label:
            text: 'LUXE'
            color: (0.91, 0.77, 0.45, 1)
            bold: True
            font_size: '25sp'
            halign: 'left'
            text_size: self.size
        Label:
            text: 'MATH PRO'
            color: (0.92, 0.92, 0.92, 1)
            font_size: '16sp'
            halign: 'right'
            text_size: self.size

    Label:
        text: root.subtitle
        size_hint_y: None
        height: dp(24)
        color: (0.68, 0.68, 0.68, 1)
        font_size: '12sp'

    TextInput:
        id: expression
        hint_text: 'Enter expression, e.g. 2+3*4 or sin(pi/2)'
        multiline: False
        size_hint_y: None
        height: dp(64)
        font_size: '22sp'
        foreground_color: (1, 1, 1, 1)
        hint_text_color: (0.55, 0.55, 0.55, 1)
        cursor_color: (0.91, 0.77, 0.45, 1)
        background_normal: ''
        background_active: ''
        background_color: (0.12, 0.12, 0.13, 1)
        padding: dp(12), dp(16)
        on_text_validate: root.evaluate()

    BoxLayout:
        size_hint_y: None
        height: dp(42)
        spacing: dp(8)
        LuxeButton:
            text: 'Calculate'
            on_release: root.evaluate()
        LuxeButton:
            text: 'Clear'
            on_release: root.clear_input()
        LuxeButton:
            text: '⌫'
            on_release: root.backspace()

    GridLayout:
        id: keypad
        cols: 4
        spacing: dp(6)
        size_hint_y: None
        height: self.minimum_height
        row_default_height: dp(52)
        row_force_default: True

    Label:
        text: 'RESULT'
        size_hint_y: None
        height: dp(22)
        color: (0.91, 0.77, 0.45, 1)
        bold: True
        halign: 'left'
        text_size: self.size

    ScrollView:
        do_scroll_x: False
        bar_width: dp(3)
        Label:
            id: output
            text: root.result_text
            size_hint_y: None
            height: max(self.texture_size[1] + dp(24), dp(95))
            text_size: self.width - dp(12), None
            halign: 'left'
            valign: 'top'
            color: (0.94, 0.94, 0.94, 1)
            font_size: '16sp'
            padding: dp(8), dp(8)

    BoxLayout:
        size_hint_y: None
        height: dp(50)
        spacing: dp(6)
        LuxeButton:
            text: 'Solve equation'
            on_release: root.solve()
        LuxeButton:
            text: 'Derivative'
            on_release: root.do_derivative()
        LuxeButton:
            text: 'Integral'
            on_release: root.do_integral()

    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(6)
        LuxeButton:
            text: 'History'
            on_release: root.show_history()
        LuxeButton:
            text: 'Language: EN'
            on_release: root.toggle_language()
        LuxeButton:
            text: 'About'
            on_release: root.about()
"""

class LuxeRoot(BoxLayout):
    result_text = StringProperty("Your answer will appear here.")
    subtitle = StringProperty("MATHEMATICAL & SCIENTIFIC WORKSPACE")
    history = ListProperty([])
    language_fa = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_keypad()

    def _build_keypad(self):
        buttons = [
            ("7", "8", "9", "/"),
            ("4", "5", "6", "*"),
            ("1", "2", "3", "-"),
            ("0", ".", "(", "+"),
            ("^", ")", "pi", "sqrt("),
            ("sin(", "cos(", "tan(", "log("),
        ]
        grid = self.ids.keypad
        for row in buttons:
            for value in row:
                btn = Button(
                    text=value,
                    size_hint_y=None,
                    height=dp(52),
                    background_normal="",
                    background_down="",
                    background_color=(0.15, 0.15, 0.16, 1),
                    color=(0.91, 0.77, 0.45, 1),
                    font_size="17sp",
                )
                btn.bind(on_release=lambda instance, v=value: self.insert_text(v))
                grid.add_widget(btn)

    def insert_text(self, value):
        field = self.ids.expression
        field.text = field.text + value
        field.focus = True
        field.cursor = (len(field.text), 0)

    def clear_input(self):
        self.ids.expression.text = ""
        self.result_text = "Input cleared."

    def backspace(self):
        field = self.ids.expression
        field.text = field.text[:-1]
        field.focus = True

    def _get_expression(self):
        expression = self.ids.expression.text.strip()
        if not expression:
            raise ValueError("Please enter a mathematical expression.")
        return expression

    def evaluate(self):
        try:
            expression = self._get_expression()
            result = calculate(expression)
            self.result_text = format_result(result)
            self.history.insert(0, expression + " = " + str(result["exact"]))
            self.history = self.history[:50]
        except Exception as exc:
            self.result_text = "Could not calculate:\n" + str(exc)

    def solve(self):
        try:
            expression = self._get_expression()
            result = solve_equation(expression)
            lines = ["Solutions for " + expression + " = 0"]
            if not result["solutions"]:
                lines.append("No solutions found by the symbolic solver.")
            for item in result["solutions"]:
                lines.append("x = " + str(item["value"]) + "  | verified: " + str(item["verified"]))
            self.result_text = "\n".join(lines)
            self.history.insert(0, "Solve: " + expression)
            self.history = self.history[:50]
        except Exception as exc:
            self.result_text = "Equation solver error:\n" + str(exc)

    def do_derivative(self):
        try:
            expression = self._get_expression()
            answer = derivative(expression)
            self.result_text = "First derivative:\n d/dx (" + expression + ") =\n" + str(answer)
            self.history.insert(0, "Derivative: " + expression)
            self.history = self.history[:50]
        except Exception as exc:
            self.result_text = "Derivative error:\n" + str(exc)

    def do_integral(self):
        try:
            expression = self._get_expression()
            answer = indefinite_integral(expression)
            self.result_text = "Indefinite integral:\n ∫ (" + expression + ") dx =\n" + str(answer)
            self.history.insert(0, "Integral: " + expression)
            self.history = self.history[:50]
        except Exception as exc:
            self.result_text = "Integral error:\n" + str(exc)

    def show_history(self):
        content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        scroll = ScrollView()
        listing = Label(
            text="\n\n".join(self.history) if self.history else "No calculations yet.",
            size_hint_y=None, halign="left", valign="top",
            color=(1, 1, 1, 1), text_size=(None, None)
        )
        listing.bind(texture_size=lambda obj, size: setattr(obj, "height", size[1] + dp(20)))
        scroll.add_widget(listing)
        content.add_widget(scroll)
        close = Button(text="Close", size_hint_y=None, height=dp(46))
        content.add_widget(close)
        popup = Popup(title="Calculation history", content=content, size_hint=(0.9, 0.8))
        close.bind(on_release=popup.dismiss)
        popup.open()

    def toggle_language(self):
        self.language_fa = not self.language_fa
        if self.language_fa:
            self.subtitle = "محیط محاسبات ریاضی و علمی"
            self.result_text = "زبان فارسی انتخاب شد. برای ورود فرمول از نمادهای انگلیسی استفاده کنید."
            # Full Persian localization and RTL typography will be added after selecting an embedded font.
            for child in self.children:
                pass
        else:
            self.subtitle = "MATHEMATICAL & SCIENTIFIC WORKSPACE"
            self.result_text = "English interface selected."

    def about(self):
        Popup(
            title="About LUXE MATH PRO",
            content=Label(
                text="LUXE MATH PRO\nStarter graphical Android interface\nPowered by Python and SymPy\n\nThis is an early development build.",
                halign="center"
            ),
            size_hint=(0.85, 0.45)
        ).open()

class LuxeMathApp(App):
    title = "LUXE MATH PRO"

    def build(self):
        Window.clearcolor = (0.045, 0.045, 0.05, 1)
        Builder.load_string(KV)
        return LuxeRoot()

if __name__ == "__main__":
    LuxeMathApp().run()
