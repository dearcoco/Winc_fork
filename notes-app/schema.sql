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
