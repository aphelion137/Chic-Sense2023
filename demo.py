"""데모 모드: API 키, 카메라, GPU, 가상 피팅 모델 없이 웹앱을 둘러본다.

app.py는 고치지 않는다. 앱을 .demo-run/에 복사해 띄우고 바깥에 닿는 곳만 바꿔 끼운다.
- 카메라  → demo/samples/의 옷 사진
- 날씨    → 아래 SAMPLE_WEATHER (데모 자료)
- 가상 피팅 → 2023년 노트북 출력에서 꺼낸 중간 결과를 보여 준다
옷 인식은 저장소의 모델이 실제로 계산한다.
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(ROOT, ".demo-run")
SAMPLES = os.path.join(ROOT, "demo", "samples")
RECORDED = os.path.join(ROOT, "demo", "recorded")
SAMPLE_NAMES = {
    "white-shirt.jpg": "흰 셔츠",
    "striped-tshirt.jpg": "줄무늬 반팔",
    "black-polo.jpg": "검은 카라티",
    "black-sweatshirt.jpg": "검은 맨투맨",
}
SAMPLE_WEATHER = {
    "cod": 200,
    "weather": [{"id": 800, "description": "맑음"}],
    "main": {"temp": 22, "humidity": 40},
}

# 원래 앱은 static/에 촬영본과 음성을 덮어쓰므로 사본에서 돌린다.
shutil.rmtree(RUN, ignore_errors=True)
os.makedirs(RUN)
for name in ("app.py", "StartACGPN.py"):
    shutil.copy(os.path.join(ROOT, name), RUN)
for name in ("templates", "static"):
    shutil.copytree(os.path.join(ROOT, name), os.path.join(RUN, name))
os.chdir(RUN)
sys.path.insert(0, RUN)
sys.dont_write_bytecode = True

import cv2
import gtts
import requests

SAMPLE_FRAME = cv2.imread(os.path.join(SAMPLES, "black-sweatshirt.jpg"))


class SampleCamera:
    """장치 대신 예시 사진 한 장을 돌려준다. 영상 스트림이 끝없이 돌지 않게 한 번만."""

    def __init__(self, *args):
        self.done = False

    def read(self):
        if self.done:
            return False, None
        self.done = True
        return True, SAMPLE_FRAME.copy()

    def release(self):
        pass


class SampleResponse:
    def json(self):
        return SAMPLE_WEATHER


class OptionalTTS(gtts.gTTS):
    """gTTS는 인터넷이 필요하다. 안 되면 저장소에 든 음성 파일을 그대로 둔다."""

    def save(self, path):
        try:
            super().save(path + ".new")
            os.replace(path + ".new", path)
        except Exception as error:
            print("음성 생성 실패, 저장된 파일을 씁니다:", error)


real_get = requests.get


def sample_get(url, *args, **kwargs):
    if url.startswith("https://api.openweathermap.org/"):
        return SampleResponse()
    return real_get(url, *args, **kwargs)


cv2.VideoCapture = SampleCamera
requests.get = sample_get
gtts.gTTS = OptionalTTS

import app as chic
from flask import abort, redirect, render_template_string, send_from_directory

PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chic Sense 데모</title>
<style>
 body{background:#000;color:#fff;font-family:sans-serif;margin:0 auto;max-width:520px;padding:16px 16px 80px}
 a{color:#ff0} img{width:100%;border-radius:6px;background:#fff}
 .grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
 figure{margin:0} figcaption{text-align:center;padding:6px}
</style></head><body>{{ body|safe }}</body></html>"""

BANNER = (
    '<div style="position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#fff;color:#000;'
    'font:14px sans-serif;text-align:center;padding:10px;border-top:3px solid #000">'
    '데모 자료: 날씨와 카메라 사진은 예시입니다 · <a href="/demo" style="color:#0645ad">예시 옷으로 해 보기</a></div>'
)


def page(body):
    return render_template_string(PAGE, body=body)


@chic.app.route("/demo")
def demo_home():
    cards = "".join(
        f'<figure><a href="/demo/recognize/{name}"><img src="/demo/sample/{name}" alt="{label}"></a>'
        f"<figcaption>{label}</figcaption></figure>"
        for name, label in SAMPLE_NAMES.items()
    )
    return page(
        "<h1>Chic Sense 데모</h1><p>옷 사진을 누르면 저장소의 모델이 종류, 색, 무늬를 판별합니다. 2023년 모델이라 틀리는 경우도 있습니다.</p>"
        f'<div class="grid">{cards}</div>'
        '<p><a href="/">첫 화면</a> · <a href="/weather">날씨</a> · <a href="/ACGPN">가상 피팅</a></p>'
    )


@chic.app.route("/demo/sample/<name>")
def demo_sample(name):
    return send_from_directory(SAMPLES, name)


@chic.app.route("/demo/recorded/<name>")
def demo_recorded(name):
    return send_from_directory(RECORDED, name)


@chic.app.route("/demo/recognize/<name>")
def demo_recognize(name):
    if name not in SAMPLE_NAMES:
        abort(404)
    shutil.copy(os.path.join(SAMPLES, name), os.path.join("static", "captured_image.jpg"))
    return redirect("/image")


def demo_try_on():
    return page(
        "<h1>가상 피팅</h1>"
        "<p>실제 합성에는 NVIDIA GPU와 별도 모델 파일이 필요해 데모에서는 돌리지 않습니다.</p>"
        "<p>아래는 2023년 실행 기록에서 꺼낸 중간 결과입니다. U-2-Net이 옷 사진에서 옷 영역을 분리합니다.</p>"
        '<div class="grid">'
        '<figure><img src="/demo/recorded/cloth.png" alt="입력 옷 사진"><figcaption>입력</figcaption></figure>'
        '<figure><img src="/demo/recorded/cloth-mask.png" alt="옷 영역 마스크"><figcaption>옷 마스크</figcaption></figure>'
        "</div>"
        '<p><a href="/demo">돌아가기</a></p>'
    )


chic.app.view_functions["ACGPN"] = demo_try_on
chic.app.view_functions["result"] = demo_try_on


@chic.app.after_request
def add_banner(response):
    if response.mimetype == "text/html" and not response.is_streamed:
        html = response.get_data(as_text=True)
        if "</body>" in html:
            response.set_data(html.replace("</body>", BANNER + "</body>", 1))
    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8888"))
    print(f"\n  데모: http://127.0.0.1:{port}/demo\n", flush=True)
    chic.app.run(host="127.0.0.1", port=port)
