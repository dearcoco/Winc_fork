# 참고할 소스 위치

구현할 때 먼저 볼 파일입니다. winc는 커밋 `01eea4f`, Trilium은 커밋 `e55de20` 기준이며, 소스를 읽어 확인한 내용입니다.

## winc

경로는 `crates/` 아래입니다.

| 주제 | 위치 | 알아 둘 점 |
| --- | --- | --- |
| 파일 접근 | `winc-backend/src/fs.rs` | 문서의 파일 접근은 모두 이곳을 거칩니다. 경로를 보고 로컬과 원격을 나눕니다. |
| 연결 대상 | `winc-backend/src/target.rs` | `is_ssh()`는 모르는 접두사에도 참을 돌려줍니다. `db=notes`를 추가할 때 고쳐야 합니다. |
| 연결 만들기 | `winc-backend/src/remote.rs`의 `Connection::over()` | 앱 안의 스레드와 연결할 때 씁니다. |
| 연결 예시 | `winc-editor/src/test_util.rs`의 `loopback` | 프로세스 안에서 서버를 띄우는 테스트 코드입니다. |
| 프로토콜 | `winc-backend/src/remote/wire.rs` | crate 내부에만 공개되어 있어 `serve_store()`도 `winc-backend`에 둡니다. |
| 원격 열기 | `winc-app/src/app/remote.rs` | 상대 호스트에서 `sh`를 실행하므로 `db=notes`는 거치지 않아야 합니다. `remote.enabled` 설정을 확인하는 곳도 있습니다. |
| 탭 제목 | `winc-editor/src/lib.rs`의 `display_name()` | 호출하는 곳이 많아 여기서 제목으로 바꾸면 대부분 해결됩니다. |
| 사이드바 종류 | `winc-layout/src/workspace/sidebar.rs`의 `SidebarView` | 노트 트리를 추가할 곳입니다. |
| 트리 그리기 | `winc-app/src/view/workspace/sidebar/row.rs` | 플러그인 페이지의 트리도 함께 쓰는 행 그리기 코드입니다. |
| 트리 동작 | `winc-app/src/app/workspace/tree.rs`, `tree_drag.rs` | 이름 입력과 끌어서 옮기기의 참고용입니다. |
| 이미지 붙여넣기 | `winc-app/src/app/editor/paste.rs`의 `paste_image`, `winc-editor/src/editing/paste.rs` | 저장된 마크다운 문서에서만 됩니다. 클립보드에 글자도 있으면 글자가 우선합니다. |
| 이미지 복사 | `winc-app/src/app/preview/images/copy.rs` | 우클릭 메뉴에서 호출합니다. |
| 이미지 크기 조정 | `winc-app/src/app/preview/markdown/resize.rs` | 너비를 `<img width>`로 기록합니다. |
| 이미지 경로 | `winc-app/src/app/preview/markdown/targets.rs`의 `local_target` | 노트 경로를 기준으로 상대 경로를 풉니다. |
| 미저장 백업 | `winc-editor/src/backup.rs`의 `Backups::wanted` | 평문으로 저장합니다. 보호된 노트를 제외할 곳입니다. |
| 임시 파일 | `winc-editor/src/document/disk/load.rs`, `document/large.rs` | 큰 파일을 열 때 로컬에 만듭니다. |
| 비밀번호 입력란 | `winc-app/src/field.rs`의 `TextField::masked()` | |
| 명령 추가 | `winc-keymap/src/action.rs`의 `Action` | |
| 재시작 | `winc-app/src/relaunch.rs` | 백업을 복원할 때 씁니다. |
| 데이터 폴더 | `winc-config/src/files.rs` | 실행 파일 옆의 `data` 폴더를 우선합니다. |

## Trilium

| 주제 | 위치 | 알아 둘 점 |
| --- | --- | --- |
| DB 스키마 | `packages/trilium-core/src/assets/schema.sql` | `notes`, `branches`, `attachments`, `blobs` |
| 노트 보호 | `packages/trilium-core/src/services/notes.ts`의 `protectNoteRecursively`, `protectNote` | 첨부와 변경 이력도 함께 보호합니다. |
| 잠긴 제목 | `packages/trilium-core/src/becca/entities/bnote.ts`의 `getTitleOrProtected` | `[protected]`를 돌려줍니다. |
| 새 노트의 보호 | `apps/client/src/services/note_create.ts` | 잠긴 상태에서는 보호하지 않은 노트로 만듭니다. |
| 암호화 | `packages/trilium-core/src/services/encryption/` | scrypt(N=16384, r=8, p=1), AES-128-CBC, 데이터 키를 비밀번호 키로 암호화합니다. |
| 백업 | `apps/server/src/backup_provider.ts`, `sql_provider.ts` | SQLite 온라인 백업을 씁니다. 데스크톱 앱은 `customDbBackupDir`로 폴더를 지정합니다. |
| 복원 | `apps/server/src/services/database_restore.ts`, `restore_session.ts`, `routes/api/setup_restore.ts` | 앱을 재시작하고 현재 DB를 먼저 백업할지 묻습니다. |

## rusqlite

온라인 백업은 `backup` 기능을 켜야 쓸 수 있습니다. `rusqlite::backup::Backup::new()`로 만들고 `run_to_completion()`으로 실행합니다.
