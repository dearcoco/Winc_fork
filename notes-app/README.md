# 노트 앱 작업 안내

Trilium의 기능을 참고해 만드는 개인용 노트 앱의 작업 문서입니다. winc에서는 마크다운 에디터와 뷰어만 쓰고, 노트와 이미지는 SQLite 파일 하나에 저장합니다.

| 파일 | 내용 |
| --- | --- |
| [design.md](design.md) | 구성안, DB 스키마, 단계별 절차와 완료 기준, 위험 요소 |
| [references.md](references.md) | 구현할 때 볼 winc와 Trilium의 소스 위치 |
| [schema.sql](schema.sql) | DB 스키마 |
| [check_schema.py](check_schema.py) | 스키마 검증 스크립트 |
| [architecture.svg](architecture.svg) | 구조도 |

## 현재 상태 (2026-12-27)

- **1단계(원본 빌드와 실행)까지 끝났습니다.** 수정하지 않은 winc를 빌드해 노트 열기, 미리보기, 미리보기 화면에서의 편집과 저장을 확인했습니다.
- **다음은 2단계입니다.** `crates/winc-notes`를 만들고 단위 테스트로 검증합니다.
- winc의 소스 코드는 아직 고치지 않았습니다. 작업 브랜치는 `sqlite-notes`이고, 기준 커밋은 `01eea4f`입니다.
- 한글 입력, 이미지 붙여넣기, 이미지 크기 조정은 아직 시험하지 않았습니다.

## 다른 컴퓨터에서 시작하기

git, [rustup](https://rustup.rs), Visual Studio의 “C++를 사용한 데스크톱 개발” 구성 요소가 필요합니다. Rust 1.99.1은 `rust-toolchain.toml`에 따라 자동으로 설치됩니다.

```powershell
git clone -b sqlite-notes https://github.com/dearcoco/Winc_fork.git
cd Winc_fork
cargo build --locked
```

개발용 winc의 설정이 설치된 winc와 섞이지 않도록, 처음 실행하기 전에 데이터 폴더를 만듭니다. `target`은 git에 올라가지 않으므로 컴퓨터마다 해야 합니다.

```powershell
New-Item -ItemType Directory -Force target\debug\data
Set-Content target\debug\data\config.json '{ "update": { "autoCheck": false }, "telemetry": { "enabled": false } }'
target\debug\winc.exe --new-instance
```

12코어 PC에서 처음 빌드에 약 4분이 걸렸고, `target` 폴더는 3.8GB였습니다.

## 정한 것

- 모든 노트는 마크다운입니다. 이미지는 노트의 첨부로 저장합니다.
- 동작이 분명하지 않으면 Trilium의 소스를 보고 따릅니다. 코드는 복사하지 않고 Rust로 새로 작성합니다.
- 보호된 노트는 제목까지 암호화합니다. 하위 노트가 있어 폴더처럼 쓰는 노트도 같으며, 잠긴 동안에는 `[protected]`로 표시합니다.
- 백업은 최근 3개를 남기고, 백업 폴더는 사용자가 지정합니다.

## 아직 정하지 않은 것

- `notes.db`를 둘 위치
- 기존 Trilium 노트(HTML)를 마크다운으로 변환해 가져올지
