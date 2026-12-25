# Chic Sense

시각장애인이 혼자 옷을 고르도록 돕는 웹앱입니다. 2023 AI Youth Challenge(제4회 전국 청소년 AI 창의 경진대회)에서 만들어 **포스코DX 사장상**을 받았습니다.

| 첫 화면 | 색상 바꾸기 | 옷 인식 결과 |
|---|---|---|
| <img src="docs/images/main-screen.png" width="220" alt="첫 화면: 내 옷 인식, 내 옷장, 날씨 확인"> | <img src="docs/images/main-screen-yellow-text.png" width="220" alt="노란 글자로 바꾼 첫 화면"> | <img src="docs/images/recognition-result.png" width="220" alt="흰 셔츠를 Shirt, White, Plain으로 판별한 화면"> |

## 푼 문제

발표를 준비하며 들은 시각장애인의 의생활 문제입니다.

- 옷의 색과 무늬를 알 수 없어 맞춰 입기 어렵다.
- 옷장을 볼 수 없어 기억에 의존하느라 오래 걸린다.
- 날씨에 맞지 않는 옷을 입고 나가 곤란했다.

## 주요 기능

| 기능 | 하는 일 |
|---|---|
| 옷 인식 | 사진에서 옷의 종류, 색, 무늬를 세 모델로 판별 |
| 날씨와 옷차림 | OpenWeatherMap 날씨를 읽고 옷차림을 음성(gTTS)으로 권함 |
| 가상 피팅 | 옷 사진을 전신 사진에 입혀 합성(U-2-Net, OpenPose, ACGPN) |
| 색상 바꾸기 | 잔여 시력에 맞게 고대비 글자색 선택 |

## 구조

```mermaid
flowchart LR
  B[브라우저] --> F[Flask app.py]
  F --> C["분류 모델 3개<br/>종류 · 색 · 무늬"]
  F --> W[OpenWeatherMap] 
  F --> T[gTTS 음성]
  F --> N["main.ipynb<br/>U-2-Net → 사람 분할 → OpenPose → ACGPN"]
```

## 기술과 고른 까닭

- **Flask, Bootstrap**: 웹앱 서버와 화면.
- **TensorFlow/Keras**: 옷 종류는 Fashion-MNIST 10종으로, 색과 무늬는 직접 모은 사진으로 학습.
- **ACGPN**: 매번 전신 사진을 찍기 어렵다는 점 때문에, 저장해 둔 사진 한 장에 여러 옷을 입혀 보는 방식을 택함.
- **고대비 화면**: 시각장애는 후천적인 경우가 많아 색을 알고 있는 사용자가 많다고 보고 색을 고를 수 있게 함.

## 실행

필요한 것: git, Python 3.9 또는 3.10(없으면 [uv](https://docs.astral.sh/uv/)), 인터넷. 의존성 설치에 디스크가 1GB 넘게 필요하고 처음에는 몇 분 걸립니다.

```bash
git clone https://github.com/aphelion137/chic-sense-2023.git
cd chic-sense-2023
./run.sh
```

`http://127.0.0.1:8888/demo`를 열고 흰 셔츠를 눌러 `Shirt / White / Plain`이 나오면 된 것입니다.

**데모 모드**는 API 키, 카메라, GPU 없이 돕니다. 날씨와 카메라 사진은 데모 자료이고 옷 인식은 실제 모델이 계산합니다. 가상 피팅은 2023년 실행 기록의 중간 결과만 보여 줍니다.

### 원래 앱

서버를 돌리는 컴퓨터에 카메라가 있어야 합니다.

```bash
cp .env.example .env
```

`.env`의 `OPENWEATHER_API_KEY`에 [OpenWeatherMap](https://openweathermap.org/api) 키를 넣고 실행한 뒤 `http://localhost:8888`을 엽니다.

```bash
./run.sh app
```

원래 앱은 `0.0.0.0`으로 열려 같은 망의 다른 기기에서도 접속됩니다.

### Windows

`run.sh` 대신 아래처럼 실행합니다. Windows에서는 직접 돌려 보지 않았습니다.

```bash
py -3.10 -m venv .venv
.venv\Scripts\pip install -r requirements.lock
.venv\Scripts\python demo.py
```

### 안 될 때

- `Python 3.9 또는 3.10이 필요합니다`: TensorFlow 2.10은 3.11 이상을 지원하지 않습니다.
- 8888 포트가 사용 중: `PORT=8890 ./run.sh` (데모 모드만).
- 화면 모양이 깨짐: Bootstrap을 CDN에서 받으므로 인터넷이 필요합니다.
- 설치가 중간에 끊김: `.venv` 폴더를 지우고 다시 실행합니다.

## 가상 피팅까지 돌리기

ACGPN 추론은 **NVIDIA GPU(CUDA)** 가 있어야 합니다.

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
.venv/bin/pip install -r requirements-acgpn.txt
```

모델 파일은 저장소에 없습니다. `gdown <ID> -O <위치>`로 받습니다.

| 파일 | Google Drive ID | 두는 곳(`ACGPN/` 기준) | 크기 |
|---|---|---|---|
| ACGPN 체크포인트(zip) | `1UWT6esQIU_d4tUm8cjxDKMhB8joQbrFx` | 풀어서 `checkpoints/label2city/` | 524MB |
| 사람 분할 `lip_final.pth` | `1k4dllHpu0bdx38J7H28rVVLpU-kOHmnH` | `lip_final.pth` | 267MB |
| 옷 마스크 `u2netp.pth` | `1rbSTGKAE-MTxBYHd-51l2hMOQPT_7EPy` | `U-2-Net/saved_models/u2netp/` | 약 5MB |
| 자세 `pose_iter_440000.caffemodel` | `1hOHMFHEjhoJuLEQY0Ndurn5hfiA9mwko` | `pose/` | — |

`/result`에 들어가면 `StartACGPN.py`가 `main.ipynb`를 처음부터 실행합니다. 옷 사진은 `static/cloth/`, 사람 사진은 `static/img/`의 첫 파일을 씁니다.

## 팀과 맡은 일

팀 살려조, 고등학생 3명: 팀장(PM), 조사 · 발표, 개발.

**내가 맡은 일: 조사 · 발표**

- 팀에서 Researcher & Presenter를 맡았습니다.
- 부산광역시장애인종합복지관을 방문했습니다.

2023년 코드는 팀원 계정(`ncs01060`)으로 올라왔고, 2025-03의 실행 환경 수정은 `lukehan42` 계정의 커밋입니다. 2026-12에 버그 수정, 데모 모드, 문서를 더했습니다.

## 결과

- 본선 7팀 가운데 **포스코DX 사장상**(전국 2등상), 상금 300만원.
- 상금 일부를 부산광역시장애인종합복지관에 후원했습니다.

## 가져온 것과 만든 것

| 가져온 것 | 라이선스 |
|---|---|
| [ACGPN](https://github.com/switchablenorms/DeepFashion_Try_On)(CVPR 2020, [kairess 수정본](https://github.com/kairess/ACGPN)을 서브모듈로) | **비상업 연구 · 교육 용도만** |
| [U-2-Net](https://github.com/xuebinqin/U-2-Net) | Apache-2.0 |
| [Self-Correction-Human-Parsing](https://github.com/GoGoDuck912/Self-Correction-Human-Parsing) | MIT |
| [OpenPose](https://github.com/CMU-Perceptual-Computing-Lab/openpose) 자세 모델 | 비상업 용도 |
| [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) 데이터 | MIT |
| 추론 노트북 `main.ipynb`의 원작(Levin Dabhi) | ACGPN을 따름 |

팀이 만든 것: Flask 웹앱(`app.py`, `templates/`), 분류 모델 세 개의 학습(`static/*.h5`), 노트북을 웹앱에 잇는 부분(`StartACGPN.py`, `main.ipynb` 수정).

## 문서

- [문제 해결 기록](docs/TROUBLESHOOTING.md)
- [구조와 결정, 아쉬운 점](docs/ARCHITECTURE.md)
