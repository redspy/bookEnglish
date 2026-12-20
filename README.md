# BookEnglish

Godot 4.7로 만든 EPUB 리더입니다. 쉬운 영어책 26권과 LV.3의 한글판 10권이 들어 있습니다.

- LV.1 (11권, 각 10쪽): 그림책 5권, 글만 있는 첫걸음 책 1권, 전자잉크에 맞춘 흑백 그림의 옛이야기 5권
- LV.2 (5권, 각 15쪽): 과거형과 긴 문장으로 쓴 흑백 그림의 옛이야기
- LV.3 (10권, 각 20쪽): 관계절과 과거완료가 나오는 긴 문장의 흑백 옛이야기

## 실행과 빌드

- 실행: Godot 4.7에서 `project.godot`을 열고 F5
- Android: `GODOT=<godot 콘솔 실행 파일> bash tools/build_android.sh` (음량 단추 처리를 넣으려고 Gradle로 빌드하며 JDK 17과 Android SDK가 필요합니다. 서명 키는 `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER`, `_PASSWORD` 환경 변수로 지정)
- Windows: `godot --headless --path . --export-release Windows build/BookEnglish.exe`
- 테스트: `GODOT=<godot 콘솔 실행 파일> bash tests/run.sh <작업 폴더>`

서재의 지구본 단추(무료 책)에서 [Project Gutenberg](https://www.gutenberg.org)의 책을 찾아 바로 내려받을 수 있습니다.

## 크레마용 앱

`crema/`에는 전자잉크 단말기(크레마 사운드, Android 4.2 이상)에서 쓰는 앱이 따로 있습니다. Godot은 Android 7 이상에서만 돌기 때문에 Java로 새로 만들었고, EPUB을 읽고 쪽을 나누는 규칙은 같습니다. 책장 넘김 효과와 소리 내어 읽기는 없습니다.

서재의 ‘무료 책’에서 [Project Gutenberg](https://www.gutenberg.org)의 책을 찾아 바로 내려받을 수 있습니다(와이파이 필요). 오래된 Android는 요즘 사이트에 안전하게 연결하지 못해서, 앱이 [Conscrypt](https://github.com/google/conscrypt)(Apache 2.0, 처음 빌드할 때 약 4 MB를 내려받음)와 [Mozilla의 인증기관 목록](https://curl.se/docs/caextract.html)(`crema/cacert.pem`, MPL 2.0)을 함께 담고 있습니다.

- 빌드: `GODOT=<godot 콘솔 실행 파일> bash crema/build.sh` → `build/BookEnglish-Crema.apk` (JDK 17과 Android SDK가 필요하고, 서명 키는 위와 같은 환경 변수로 지정)
- 테스트: `GODOT=<godot 콘솔 실행 파일> bash crema/test.sh <작업 폴더>`

## 조작

| 동작 | 결과 |
| --- | --- |
| 좌우로 끌기, 화면 왼쪽/오른쪽 누르기, 방향키, 휠, 음량 단추 | 책장 넘기기 |
| 앞 카메라 앞에서 손을 좌우로 휘두르기 (보기 설정에서 켬, Android) | 책장 넘기기 |
| 화면 가운데 누르기 | 메뉴 |
| 낱말 길게 누르기 (끌면 문장 선택) | 한두 낱말의 뜻(앱 사전에 없으면 Wiktionary에서), 하이라이트, 메모, 듣기, 복사, 찾기, 웹 사전 |
| 왼쪽 가장자리에서 위아래로 끌기 | 밝기 |
| 두 손가락, Ctrl+휠 | 글자 크기 |
| 서재에서 책 길게 누르기, 점 세 개 단추 | 책 메뉴 (즐겨찾기, 정보, 삭제 등) |

보기 설정은 모든 책이 함께 쓰며, ‘이 책만 따로 설정’을 켜면 그 책만 다르게 볼 수 있습니다.

## 구조

- `scripts/epub_book.gd`, `chapter_parser.gd`, `css_rules.gd`, `markup.gd`: EPUB 2/3 읽기
- `scripts/chapter_layout.gd`: 줄과 쪽 나누기, `page_view.gd`: 쪽 그리기
- `scripts/flip_view.gd`, `shaders/page_flip.gdshader`: 책장 넘김 효과
- `scripts/reader_view.gd`, `reader_menu.gd`: 읽기 화면, `library_view.gd`: 서재, `store.gd`: 저장
- `tools/wave/`: 앞 카메라로 손짓을 찾는 Android 코드 (`Wave.java`는 `tests/WaveTest.java`로 PC에서 검사)
- `tools/build_books.py`: 기본 책 생성기. 글과 그림은 `tools/stories.py`와 `tools/tales.py`, `tales2.py`, `tales3.py`(흑백 옛이야기 LV.1~3), `tales4.py`(LV.3 다섯 권의 영어·한글 글), `tales3_ko.py`(LV.3 한글판, 낱말 난이도는 `check_korean.py`로 검사), 낱말 뜻은 `assets/dict.json`
- `scripts/free_books.gd`, `catalog.gd`: 무료 책 찾기와 내려받기
- `scripts/speaker.gd`: 소리 내어 읽기. Android 앱에는 인터넷 없이 쓰는 목소리가 들어 있고(`tools/voice`), Windows에서는 컴퓨터에 설치된 음성을 씁니다.

앱 안의 목소리는 [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) 모델(OpenRAIL-M, 사용 조건은 `tools/voice/LICENSE-model.txt`)과 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)(Apache 2.0)로 컴퓨터가 만든 음성입니다. 크기가 커서 저장소에는 넣지 않았으며, 처음 빌드할 때 약 170 MB를 내려받습니다.

글꼴(Andika, Literata, KoPub 바탕체, 나눔고딕)은 SIL OFL 1.1이며 사용 조건은 `assets/fonts`에 있습니다.
