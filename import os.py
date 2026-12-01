import os
import json
import textwrap

import certifi
import arabic_reshaper
from bidi.algorithm import get_display

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.core.clipboard import Clipboard
from kivy.network.urlrequest import UrlRequest

API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
FONT = "Amiri-Regular.ttf"  # حط ملف الخط جنب main.py


def ar(text, width=35):
    lines = []
    for line in text.split("\n"):
        for part in textwrap.wrap(line, width) or [""]:
            lines.append(get_display(arabic_reshaper.reshape(part)))
    return "\n".join(lines)


class SmartAnswer(App):

    def build(self):
        self.raw_answer = ""
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)

        layout.add_widget(Label(
            text="SMART ANSWER", font_size="28sp", size_hint_y=0.1))

        self.question = TextInput(
            hint_text=ar("اكتب السؤال هنا..."),
            font_name=FONT, size_hint_y=0.25)
        layout.add_widget(self.question)

        scroll = ScrollView()
        self.answer = Label(
            text=ar("الإجابة هتظهر هنا"), font_name=FONT,
            size_hint_y=None, halign="right")
        self.answer.bind(
            width=lambda w, v: setattr(w, "text_size", (v, None)),
            texture_size=lambda w, v: setattr(w, "height", v[1]))
        scroll.add_widget(self.answer)
        layout.add_widget(scroll)

        self.solve_btn = Button(
            text=ar("حل السؤال"), font_name=FONT, size_hint_y=0.12)
        self.solve_btn.bind(on_release=self.solve)
        layout.add_widget(self.solve_btn)

        copy_btn = Button(
            text=ar("نسخ الإجابة"), font_name=FONT, size_hint_y=0.12)
        copy_btn.bind(on_release=self.copy_answer)
        layout.add_widget(copy_btn)

        return layout

    def solve(self, instance):
        question = self.question.text.strip()
        if not question:
            self.show("اكتب السؤال الأول")
            return
        if not API_KEY:
            self.show("مفتاح API مش موجود")
            return

        self.raw_answer = ""
        self.solve_btn.disabled = True
        self.show("جاري الحل...")

        body = json.dumps({
            "model": "claude-haiku-5-5",
            "max_tokens": 1024,
            "system": "جاوب على السؤال بوضوح واختصار وبنفس لغته.",
            "messages": [{"role": "user", "content": question}],
        })
        headers = {
            "x-api-key": API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        UrlRequest(
            "https://api.anthropic.com/v1/messages",
            req_body=body, req_headers=headers, method="POST",
            on_success=self.on_success,
            on_failure=self.on_failure,
            on_error=self.on_error,
            ca_file=certifi.where(), timeout=60)

    def on_success(self, request, result):
        self.solve_btn.disabled = False
        self.raw_answer = "".join(
            b["text"] for b in result["content"] if b["type"] == "text")
        self.show(self.raw_answer or "مفيش إجابة")

    def on_failure(self, request, result):
        self.solve_btn.disabled = False
        self.show(f"حصل خطأ من السيرفر: {request.resp_status}")

    def on_error(self, request, error):
        self.solve_btn.disabled = False
        self.show("مشكلة في الاتصال، اتأكد من الإنترنت")

    def show(self, text):
        self.answer.text = ar(text)

    def copy_answer(self, instance):
        if self.raw_answer:
            Clipboard.copy(self.raw_answer)


if __name__ == "__main__":
    SmartAnswer().run()