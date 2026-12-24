# Chic Sense

시각장애인이 혼자서 옷을 고를 수 있게 돕는 웹앱. **2023 AI Youth Challenge(제4회 전국 청소년 AI 창의 경진대회)** 에서 만들었고 **포스코DX 사장상**을 받았다. 팀 이름은 살려조.

- 카메라에 비친 옷의 **종류 · 색 · 무늬**를 알려 준다(TensorFlow/Keras).
- 오늘 **날씨**를 읽어 주고 어울리는 옷차림을 음성으로 권한다(OpenWeatherMap, gTTS).
- 옷을 찍으면 사람 사진에 **입혀 보여 준다**(가상 피팅, ACGPN).
- 잔여 시력에 맞게 글자색을 바꾸는 **고대비 화면**.

## 화면

| 첫 화면 | 색상 바꾸기 |
|---|---|
| <img src="docs/images/main-screen.png" width="260" alt="첫 화면: 내 옷 인식, 내 옷장, 날씨 확인"> | <img src="docs/images/main-screen-yellow-text.png" width="260" alt="노란 글자로 바꾼 첫 화면"> |

옷 인식 흐름:

![옷 사진에서 종류, 색, 무늬를 판별하는 흐름](docs/images/clothes-recognition-flow.png)

가상 피팅 흐름(대회 발표 자료. SQL 저장 부분은 이 저장소에 없다):

![입어보기를 누르면 OpenPose, U-2-Net, ACGPN을 거쳐 합성 사진이 나오는 흐름](docs/images/virtual-try-on-flow.png)

## 실행

Python **3.9 또는 3.10**이 필요하다(TensorFlow 2.10).

```bash
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # OPENWEATHER_API_KEY 채우기
set -a; source .env; set +a
python app.py
```

`http://localhost:8888`로 연다. 옷 인식 영상과 가상 피팅의 촬영은 **서버를 돌리는 컴퓨터의 카메라**를 쓴다. `app.py`는 `0.0.0.0`으로 열려 같은 망의 다른 기기에서도 접속된다.

## 가상 피팅 준비

ACGPN 추론은 **NVIDIA GPU(CUDA)** 가 있어야 한다. 옷 인식과 날씨는 이 준비 없이 돌아간다.

```bash
git submodule update --init
```

```bash
cd ACGPN
git clone https://github.com/levindabhi/U-2-Net.git
git clone https://github.com/levindabhi/Self-Correction-Human-Parsing-for-ACGPN.git
mkdir -p checkpoints pose U-2-Net/saved_models/u2netp
mkdir -p Data_preprocessing/{test_color,test_colormask,test_edge,test_img,test_label,test_mask,test_pose}
cd ..
pip install -r requirements-acgpn.txt
```

모델 파일은 저장소에 없다. 아래에서 받아 둔다(`gdown <ID> -O <위치>`).

| 파일 | Google Drive ID | 두는 곳(`ACGPN/` 기준) | 크기 |
|---|---|---|---|
| ACGPN 체크포인트(zip) | `1UWT6esQIU_d4tUm8cjxDKMhB8joQbrFx` | 풀어서 `checkpoints/label2city/` | 524MB |
| 사람 분할 `lip_final.pth` | `1k4dllHpu0bdx38J7H28rVVLpU-kOHmnH` | `lip_final.pth` | 267MB |
| 옷 마스크 `u2netp.pth` | `1rbSTGKAE-MTxBYHd-51l2hMOQPT_7EPy` | `U-2-Net/saved_models/u2netp/` | 약 5MB |
| 자세 `pose_iter_440000.caffemodel` | `1hOHMFHEjhoJuLEQY0Ndurn5hfiA9mwko` | `pose/` | — |

`/result`에 들어가면 `StartACGPN.py`가 `main.ipynb`를 처음부터 실행한다. 옷 사진은 `static/cloth/`, 사람 사진은 `static/img/`의 첫 파일을 쓴다.

## 구성

| 경로 | 내용 |
|---|---|
| `app.py` | Flask 서버: 화면, 옷 인식, 날씨, 촬영 |
| `main.ipynb`, `StartACGPN.py` | 가상 피팅 파이프라인과 실행기 |
| `ACGPN/` | 서브모듈 |
| `templates/`, `static/` | 화면, 음성, 그림, 분류 모델(`detection2.h5` 종류 · `color3.h5` 색 · `pattern2.h5` 무늬) |
| `검토필요/` | 지우지 않고 옮겨 둔 파일 |

## 알려진 한계

2023년 대회 시점의 시연용 코드이고 기능은 그대로 두었다.

- 색을 바꾼 첫 화면의 `내 옷장` 칸(`/index`)은 보여 줄 데이터가 연결돼 있지 않아 500 오류가 난다.
- `/cloth`, `/index3` 링크는 가리키는 화면이 없다.
- 화면이 부르는 음성 파일 중 `내옷인식` · `내옷장` · `날씨확인` · `커뮤니티` · `음음`(mp3)이 저장소에 없다.
- 가상 피팅은 2026-12 정리 때 다시 돌려 보지 못했다.

## 쓴 것과 라이선스

- [ACGPN](https://github.com/switchablenorms/DeepFashion_Try_On)(CVPR 2020, [kairess 수정본](https://github.com/kairess/ACGPN)) — **비상업 연구 · 교육 용도로만** 쓸 수 있다. 노트북 원작은 Levin Dabhi.
- [U-2-Net](https://github.com/xuebinqin/U-2-Net) — Apache-2.0
- [Self-Correction-Human-Parsing](https://github.com/GoGoDuck912/Self-Correction-Human-Parsing) — MIT
- [OpenPose](https://github.com/CMU-Perceptual-Computing-Lab/openpose) 자세 모델 — 비상업 용도 라이선스
- [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) — MIT
