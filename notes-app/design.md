# winc + SQLite 노트 저장소: 구성안과 진행 절차 (초안)

2026년 12월 27일

[Trilium](https://github.com/TriliumNext/Trilium)의 기능을 참고해 만드는 개인용 노트 앱입니다. [winc](https://github.com/DEEIX-AI/winc)에서는 마크다운 에디터와 뷰어만 쓰고, 노트와 이미지는 모두 SQLite 파일 하나(`notes.db`)에 저장합니다.

Trilium은 TypeScript 웹 앱이라 코드를 옮기지 않습니다. 동작과 저장 구조를 참고해 Rust로 새로 작성합니다.

## 가져올 기능과 검토 결과

7가지 기능 모두 구현할 수 있습니다. 이미지 기능은 winc에 이미 있고, 노트 트리와 암호화에 작업이 가장 많이 듭니다.

| 가져올 기능 | Trilium의 방식 | winc의 현재 상태 | 필요한 작업 | 단계 |
| --- | --- | --- | --- | --- |
| DB 기반 관리 | `notes`, `attachments`가 `blobs`를 참조 | 없음 | 새로 구현 | 2\~3 |
| 트리뷰 | 폴더가 따로 없고, 노트가 본문과 하위 노트를 함께 가짐 | 파일 트리만 있음 | 노트 트리를 새로 구현 | 4 |
| 이미지 복사·붙여넣기 | 노트의 첨부로 저장 | 있음 | 첨부로 저장되게 연결 | 5 |
| 이미지 크기 조정 | 에디터에서 표시 크기 조정 | 있음. 끌어서 조정하거나 25·50·75·100% 선택 | 동작 확인 | 5 |
| 지금 백업 | 실행 중인 DB를 지정한 폴더에 복사 | 없음 | 새로 구현 | 6 |
| 백업 복원 | 재시작 후 현재 DB를 백업할지 묻고 교체 | 없음 | 새로 구현 | 6 |
| 트리 노드 암호화 | 제목, 본문, 첨부를 비밀번호로 보호 | 없음. 비밀번호 입력란은 있음 | 새로 구현 | 7 |

- **이후로 미룸:** 전체 검색, 변경 이력, 삭제한 노트 되살리기, 한 노트를 여러 곳에 두기(복제), Trilium 노트 가져오기
- **쓰지 않음:** winc의 파일 트리, Git, 터미널, LSP, 디버그, 플러그인

노트 형식은 마크다운입니다. 이미지 크기 조정은 화면에 보이는 너비만 바꾸며, 저장된 원본의 용량은 줄지 않습니다.

기준 소스는 winc 0.4.0(`dev` 브랜치, 커밋 `01eea4f`)과 Trilium 커밋 `e55de20`입니다. 설계는 소스를 읽고 작성했으며, 지금까지 1단계(원본 빌드와 실행)를 확인했습니다. 라이선스는 winc가 GPL-3.0-or-later, Trilium이 AGPL-3.0입니다. 혼자 수정해 쓰는 동안에는 소스 공개 의무가 없고, 다른 사람에게 배포하면 생깁니다.

## 구성안

winc를 포크해 사이드바를 노트 트리로 바꾸고, 에디터와 뷰어는 그대로 둡니다. 마크다운 편집 코드가 winc 앱 본체(`winc-app`)와 묶여 있어, 에디터만 떼어 새 앱에 넣는 것보다 이 방법이 작업이 적습니다.

![전체 구조: 새로 만드는 노트 관리와 그대로 쓰는 winc 에디터](architecture.svg)

노트 화면은 DB를 직접 다루고, 에디터는 지금처럼 파일을 여닫는다고 여깁니다. 에디터에는 제목 대신 노트 ID로 만든 경로를 넘깁니다.

| 대상 | 에디터가 보는 경로 |
| --- | --- |
| 노트 본문 | `/<노트 ID>.md` |
| 노트의 이미지 | `/<노트 ID>/<이미지 이름>` |

- **제목을 바꾸거나 노트를 옮겨도 경로는 그대로입니다.** 열린 탭과 이미지 링크가 끊기지 않습니다.
- **제목이 경로에 들어가지 않습니다.** 보호된 노트의 제목이 winc의 최근 파일 목록이나 상태 파일에 남지 않습니다.
- **제목에 제한이 없습니다.** 같은 제목을 여러 번 쓰거나 `/`, `?` 같은 문자를 넣을 수 있습니다.

바꿀 코드는 다음과 같습니다.

| 위치 | 변경 | 내용 |
| --- | --- | --- |
| `crates/winc-notes` | 신규 | SQLite 접근, 트리, 암호화, 백업과 복원 |
| `winc-backend/src/remote/store.rs` | 신규 | `serve_store()`: 에디터의 파일 요청을 노트 요청으로 변환 |
| `winc-app`의 노트 모듈 | 신규 | 노트 트리, 메뉴, 비밀번호 창, 백업 목록 |
| `winc-layout`의 `SidebarView` | 수정 | 노트 트리 화면을 추가하고 기본으로 표시 |
| `winc-backend/src/target.rs` | 수정 | `db=notes` 연결 대상 추가 |
| `winc-editor`의 `display_name()` | 수정 | 탭에 노트 ID 대신 제목 표시 |
| `winc-editor/src/backup.rs` | 수정 | 보호된 노트를 미저장 백업에서 제외 |

winc는 SSH·WSL·Docker의 파일을 가상 경로와 자체 프로토콜로 읽고 씁니다. `db=notes`는 이 구조에 추가하는 대상이며, 앱 안의 스레드가 응답하므로 네트워크를 쓰지 않습니다.

쓰지 않는 winc 기능은 설정으로 끄고 화면에서 숨깁니다. 코드는 지우지 않아야 원본 업데이트를 합치기 쉽습니다.

## DB 스키마

Trilium처럼 노트(`notes`), 트리에서의 위치(`branches`), 첨부(`attachments`), 내용(`blobs`)을 나눕니다. 폴더라는 종류는 없고, 하위 노트가 있는 노트가 폴더 역할을 합니다.

```sql
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;
PRAGMA secure_delete = ON;        -- 지운 내용을 0으로 덮어씀
PRAGMA user_version = 1;          -- 스키마 버전

-- 암호화 설정: salt, scrypt 매개변수, 비밀번호로 감싼 데이터 키
CREATE TABLE meta (
  key    TEXT PRIMARY KEY,
  value  BLOB NOT NULL
);

CREATE TABLE blobs (
  blob_id   TEXT PRIMARY KEY,     -- 평문은 SHA-256, 보호된 내용은 HMAC-SHA-256
  size      INTEGER NOT NULL,     -- 원래 내용의 크기
  encrypted INTEGER NOT NULL DEFAULT 0,
  content   BLOB NOT NULL
);

CREATE TABLE notes (
  note_id      TEXT PRIMARY KEY,  -- 임의의 ID
  title        TEXT NOT NULL,     -- 보호된 노트는 암호문
  is_protected INTEGER NOT NULL DEFAULT 0,
  blob_id      TEXT NOT NULL REFERENCES blobs(blob_id),
  created_ns   INTEGER NOT NULL,
  mtime_ns     INTEGER NOT NULL   -- winc가 외부 변경을 판단하는 값
);

CREATE TABLE branches (
  parent_id   TEXT NOT NULL REFERENCES notes(note_id) ON DELETE CASCADE,
  note_id     TEXT NOT NULL REFERENCES notes(note_id) ON DELETE CASCADE,
  position    INTEGER NOT NULL,   -- 형제 노트 사이의 순서
  is_expanded INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (parent_id, note_id),
  CHECK (parent_id <> note_id)
);

CREATE TABLE attachments (
  attachment_id TEXT PRIMARY KEY,
  note_id       TEXT NOT NULL REFERENCES notes(note_id) ON DELETE CASCADE,
  name          TEXT NOT NULL,    -- 보호된 노트는 암호문
  is_protected  INTEGER NOT NULL DEFAULT 0,
  blob_id       TEXT NOT NULL REFERENCES blobs(blob_id),
  mtime_ns      INTEGER NOT NULL,
  UNIQUE (note_id, name)
);

CREATE INDEX branches_note ON branches(note_id);
CREATE INDEX notes_blob ON notes(blob_id);
CREATE INDEX attachments_blob ON attachments(blob_id);

-- 트리의 최상위. 내용은 빈 blob이다.
INSERT INTO blobs VALUES
  ('e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 0, 0, x'');
INSERT INTO notes VALUES
  ('root', 'root', 0,
   'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 0, 0);
```

- **같은 이미지는 한 번만 저장합니다.** 내용의 해시가 `blob_id`이므로 여러 노트가 같은 blob을 가리킵니다.
- **노트를 지우면 첨부와 위치도 지워집니다.** 하위 노트와 아무도 참조하지 않는 blob은 같은 트랜잭션에서 프로그램이 정리합니다.
- **순환은 프로그램이 막습니다.** 노트를 자신의 하위로 옮기는 것은 스키마만으로 막을 수 없습니다.
- **암호화용 열은 처음부터 넣습니다.** 7단계에서 이미 쌓인 노트의 스키마를 바꾸지 않기 위해서입니다.

## 노트 트리

트리의 동작은 Trilium을 따르고, 행의 모양은 winc 파일 트리의 그리기 코드를 활용합니다.

- 노트를 누르면 본문이 에디터에 열리고, 화살표를 누르면 하위 노트가 펼쳐집니다.
- 새 노트, 하위 노트, 제목 변경, 삭제를 우클릭 메뉴와 단축키로 제공합니다.
- 끌어서 다른 노트 아래로 옮기거나, 형제 노트 사이의 순서를 바꿉니다.
- 펼침 상태는 DB에 저장해 재시작 후에도 유지합니다.
- 삭제는 하위 노트 수를 알리고 확인을 받은 뒤 바로 지웁니다.

## 백업과 복원

백업은 지정한 폴더에 최근 3개를 남기고, 복원은 앱을 재시작하면서 처리합니다. 백업 폴더는 설정 화면에서 고릅니다. Trilium 데스크톱 앱도 백업 폴더를 지정할 수 있습니다.

### 지금 백업

1. 저장하지 않은 노트가 있으면 먼저 저장할지 묻습니다. 저장하지 않은 내용은 백업에 들어가지 않습니다.
2. SQLite의 온라인 백업 기능으로 백업 폴더의 임시 파일에 복사합니다.
3. 복사본에 `PRAGMA integrity_check`를 실행하고, 정상이면 `notes-20261227-153000.db` 같은 이름으로 바꿉니다.
4. 새 백업이 완성된 뒤 가장 오래된 것부터 지워 3개만 남깁니다. 위와 같은 형식의 이름만 지우므로 폴더에 있는 다른 파일은 건드리지 않습니다.

백업 폴더에 쓸 수 없으면 오류를 표시합니다. 다른 곳에 대신 저장하지 않습니다.

### 백업 복원

1. 백업 목록에서 파일을 고르면 무결성과 스키마 버전을 검사합니다. 더 새로운 버전의 백업은 거부합니다.
2. 확인을 받은 뒤 현재 DB를 `notes-before-restore.db`로 백업합니다. 이 파일은 3개에 포함하지 않아, 복원하려는 백업이 밀려서 지워지는 일이 없습니다.
3. 앱을 재시작하고, DB를 열기 전에 파일을 교체합니다. 이때 남은 `notes.db-wal`과 `notes.db-shm`도 지웁니다.
4. 새 DB를 열지 못하면 이전 DB로 되돌립니다.

재시작할 때 이전 DB의 탭과 미저장 내용은 복구하지 않습니다. 복구하면 복원한 노트를 이전 내용으로 덮어쓸 수 있습니다.

## 트리 노드 암호화

보호한 노트는 제목, 본문, 첨부를 모두 암호화하고, 잠긴 동안 트리에 `[protected]`로만 표시합니다. 하위 노트가 있어 폴더처럼 쓰는 노트도 같습니다. 트리의 구조, 순서, 날짜는 Trilium과 마찬가지로 암호화하지 않습니다.

| 항목 | Trilium | 이 구성안 |
| --- | --- | --- |
| 보호 범위 | 노트 하나 또는 하위 트리 전체 | 같음 |
| 제목 | 암호화. 잠기면 `[protected]` 표시 | 같음 |
| 비밀번호에서 키 만들기 | scrypt | 같음 |
| 데이터 키 | 임의로 만들어 비밀번호 키로 암호화 | 같음. 비밀번호를 바꿔도 노트를 다시 암호화하지 않음 |
| 자동 잠금 | 10분 동안 쓰지 않으면 잠금 | 같음 |
| 내용 암호화 | AES-128-CBC와 짧은 체크섬 | AES-256-GCM. 변조를 검출할 수 있음 |
| 잠긴 상태에서 보호된 노트 아래에 새 노트 만들기 | 암호화하지 않은 노트로 만듦 | 비밀번호를 먼저 물음 |

- **보호된 노트의 새 하위 노트와 이미지는 자동으로 보호합니다.**
- **잠글 때는 먼저 저장하고 해당 탭을 닫습니다.** 메모리의 데이터 키, 제목, 미리보기 이미지도 지웁니다.
- **보호를 해제할 때는 확인을 받습니다.** 하위 트리를 포함할지도 고릅니다.

암호화한 뒤에도 평문이 남을 수 있는 곳은 네 군데입니다.

| 남는 곳 | 대응 |
| --- | --- |
| `notes.db`의 빈 공간과 `notes.db-wal` | `secure_delete`를 켜고, 보호 직후 `wal_checkpoint(TRUNCATE)` 실행 |
| winc의 미저장 백업 파일 | 보호된 노트는 백업 대상에서 제외 |
| 큰 파일을 열 때 만드는 임시 파일 | 보호된 큰 파일은 열지 않음 |
| 보호하기 전에 만든 백업 | 보호할 때 알리고, 삭제는 직접 결정 |

비밀번호를 잊으면 보호된 노트는 복구할 수 없습니다. 복원한 백업은 그 백업을 만들 당시의 비밀번호로 열립니다.

## 진행 절차

각 단계는 완료 기준을 확인한 뒤 다음으로 넘어갑니다. 0단계에서 편집 화면이 마음에 들지 않으면 개발을 시작하지 않습니다.

### 0단계. 편집 화면 확인

1. `winget install DEEIX-AI.Winc`로 배포판을 설치합니다.
2. 평소 쓰는 형식의 마크다운 노트를 만들어 표, 목록, 이미지, 한글 입력을 시험합니다.

**완료 기준:** Trilium 에디터 대신 쓰고 싶은지 결정했습니다.

### 1단계. 소스 준비와 원본 빌드

```powershell
git clone -b sqlite-notes https://github.com/dearcoco/Winc_fork.git
cd Winc_fork
cargo build --locked
New-Item -ItemType Directory -Force target\debug\data
cargo run
```

`winc.exe` 옆에 `data` 폴더가 있으면 winc는 설정과 상태를 그 안에 둡니다. 설치한 배포판과 설정이 섞이지 않게 하려는 준비입니다. 이 폴더가 비어 있으면 첫 실행 때 기존 `config.json`과 `state.json`을 이 폴더로 복사해 옵니다.

`target\debug\data\config.json`에는 다음을 넣습니다. 자동 업데이트 확인과 사용 통계를 끄는 설정입니다.

```json
{
  "update": { "autoCheck": false },
  "telemetry": { "enabled": false }
}
```

**완료 기준:** 수정하지 않은 winc가 빌드되고, 일반 폴더를 열어 편집할 수 있습니다. 2026-12-27에 확인했습니다.

### 2단계. DB 계층 (`winc-notes`)

1. `crates/winc-notes`를 만들고 `rusqlite`를 `bundled`와 `backup` 기능으로 추가합니다. SQLite를 따로 설치하지 않아도 됩니다.
2. 스키마 생성, 노트와 첨부의 읽기·저장, 트리의 추가·이동·순서·삭제를 구현합니다.
3. 화면 없이 단위 테스트로 검증합니다.

**완료 기준:** 저장한 노트와 트리가 DB를 닫았다 열어도 그대로이고, 같은 이미지를 두 번 넣어도 blob은 하나입니다.

### 3단계. 에디터 연결

1. `db=notes` 대상을 추가합니다. winc가 이 대상을 SSH로 여기지 않도록 `is_ssh()`를 쓰는 곳을 점검합니다.
2. `serve_store()`에 파일 정보, 읽기, 저장, 새 파일 요청을 구현합니다. 나머지 요청은 `Unsupported` 오류로 답해 화면이 응답을 기다리며 멈추지 않게 합니다.
3. 저장은 한 트랜잭션으로 처리하고 새 수정 시각을 돌려줍니다.
4. 탭에 노트 제목을 표시합니다.
5. 쓰지 않는 기능을 끄고, 이미지가 노트별 경로에 저장되도록 다음 설정을 넣습니다.

```json
{
  "git": { "enabled": false },
  "terminal": { "enabled": false },
  "lsp": { "enabled": false },
  "markdown": {
    "imageFolder": "${filename}",
    "imageName": "${date}"
  }
}
```

**완료 기준:** 테스트용 노트를 열고 고쳐 저장한 뒤 재시작해도 내용이 남아 있고, 디스크에 `.md` 파일이 생기지 않습니다.

### 4단계. 노트 트리

1. 사이드바에 노트 트리를 추가하고 파일 트리 대신 표시합니다.
2. 새 노트, 하위 노트, 제목 변경, 삭제를 연결합니다.
3. 끌어서 옮기기와 순서 바꾸기를 구현합니다.

**완료 기준:** 본문과 하위 노트를 함께 가진 노트를 만들 수 있고, 순서와 펼침 상태가 재시작 후에도 유지됩니다.

### 5단계. 이미지

1. 클립보드 이미지를 노트에 붙여넣고, 미리보기와 재시작 후 표시를 확인합니다.
2. 노트의 이미지를 우클릭해 복사하고, 다른 노트와 다른 프로그램에 붙여넣습니다.
3. 이미지를 끌어서 크기를 바꿉니다. winc는 너비를 `<img width="…">`로 노트에 기록합니다.

**완료 기준:** 이미지가 `attachments`와 `blobs`에만 있고, 바꾼 크기가 재시작 후에도 유지됩니다. 여기까지가 1차 시제품입니다.

### 6단계. 백업과 복원

1. 설정에 DB 위치와 백업 폴더를 추가합니다.
2. “지금 백업”, “백업 복원” 명령과 백업 목록을 추가합니다.
3. 최근 3개만 남기는 정리를 구현합니다.
4. 재시작할 때 DB를 교체하고, 실패하면 되돌리는 과정을 구현합니다.

**완료 기준:** 네 번 백업하면 최근 3개만 남습니다. 백업한 뒤 노트를 고치고 지워도 복원하면 백업 시점으로 돌아가고, 손상된 백업을 고르면 현재 DB는 바뀌지 않습니다.

### 7단계. 트리 노드 암호화

1. 미저장 백업과 임시 파일에 보호된 내용이 남지 않게 먼저 막습니다.
2. 비밀번호 설정, 데이터 키, 암호화와 복호화를 `winc-notes`에 구현합니다.
3. 트리 메뉴에 “노트 보호”, “하위 트리 보호”, “보호 해제”, “지금 잠그기”를 추가합니다.
4. 비밀번호 창과 자동 잠금을 연결합니다.

**완료 기준:** 잠긴 상태에서 보호된 노트의 제목이 모두 `[protected]`로 보이고 본문이 열리지 않습니다. 보호한 노트의 제목과 문장을 `notes.db`, `notes.db-wal`, winc의 `data` 폴더에서 검색해도 나오지 않습니다.

### 8단계. 평가

1주일 정도 테스트용 노트로 써 보고 계속할지 정합니다. 계속한다면 전체 검색, 변경 이력, Trilium 노트 가져오기 순으로 진행합니다.

## 테스트와 데이터 보호

8단계까지는 테스트용 노트만 쓰고, 원본은 Trilium에 그대로 둡니다.

| 구분 | 확인할 내용 |
| --- | --- |
| 단위 테스트 (`winc-notes`) | 같은 제목, 특수 문자 제목, 순서 바꾸기, 자신의 하위로 이동 거부, 저장 도중 오류가 나면 이전 내용 유지 |
| 연결 테스트 (`winc-backend`) | 열기, 읽기, 저장 왕복. 1MiB를 넘는 이미지 포함 |
| 백업과 복원 | 저장 중 백업, 3개 유지, 다른 파일 보존, 손상된 파일과 더 새로운 버전의 백업 거부, 교체 도중 실패하면 이전 DB로 복귀 |
| 암호화 | 틀린 비밀번호, 변조된 내용 거부, 비밀번호 변경, 잠긴 상태의 제목 표시, 평문 잔존 검사 |
| 직접 확인 | 저장 직후 강제 종료, 재시작 후 내용 비교 |
| 기존 기능 | `cargo test --workspace --locked --no-fail-fast`를 수정 전후로 실행해 결과 비교 |

DB 상태는 다음 쿼리로 점검합니다. 첫 줄은 `ok`, 나머지 둘은 결과가 없어야 정상입니다.

```sql
PRAGMA integrity_check;
PRAGMA foreign_key_check;
SELECT blob_id FROM blobs
 WHERE blob_id NOT IN (SELECT blob_id FROM notes
                       UNION SELECT blob_id FROM attachments);
```

`notes.db`는 OneDrive 같은 동기화 폴더에 두지 않습니다. 실행 중에는 최근 변경이 `notes.db-wal`에 남아 있어, `notes.db`만 복사되면 내용이 빠질 수 있습니다. 완성된 백업 파일은 이런 폴더에 두어도 됩니다.

## 위험 요소

가장 불확실한 부분은 3단계입니다. winc가 DB를 원격 호스트로 취급하면서 Git 탐색이나 셸 감지 같은 명령을 함께 보낼 수 있기 때문입니다.

| 위험 | 영향 | 대응 |
| --- | --- | --- |
| 원격 연결에 딸린 명령 | 오류 알림이 반복되거나 여는 속도가 느려짐 | `db=notes`에서는 해당 기능을 건너뜀 |
| 노트 ID가 화면에 그대로 보임 | 탭, 알림, 최근 목록을 알아보기 어려움 | `display_name()`에서 제목으로 바꾸고, 빠진 곳을 화면에서 점검 |
| 이미지 링크가 들어 있는 본문을 다른 노트로 복사 | 원래 노트를 지우면 복사한 쪽의 이미지도 사라짐 | 시제품에서는 허용. 이후 붙여넣을 때 첨부도 복사 |
| 미저장 내용이 로컬 백업 파일에 평문으로 남음 | 모든 데이터를 DB에 둔다는 목표와 어긋남 | 6단계까지는 허용. 7단계에서 보호된 노트를 제외 |
| 암호화 구현 실수나 비밀번호 분실 | 보호된 노트를 영구히 잃음 | 백업과 복원을 먼저 완성하고, 검증된 암호 라이브러리만 사용 |
| 원본 winc의 잦은 변경 | 업데이트를 합칠 때 충돌 | 커밋을 고정하고, 새 코드는 별도 파일과 crate에 둠 |

## 결정할 사항

- [ ] DB 파일 위치: 저장소 밖의 어느 폴더에 둘지. `target` 폴더 안은 `cargo clean`을 실행하면 함께 지워지므로 피합니다.
- [ ] Trilium 노트: 계속 쓰기로 하면 HTML을 마크다운으로 변환해 가져올지
