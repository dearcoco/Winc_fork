"""schema.sql을 임시 폴더의 SQLite DB로 검증한다. 실행: python check_schema.py

보호 검사는 실제 암호화 대신 임의의 바이트를 써서, 보호 후 평문이 남는지만 본다.
"""
import hashlib
import os
import sqlite3
import tempfile
from pathlib import Path

SCHEMA = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
GC = """DELETE FROM blobs WHERE blob_id NOT IN
        (SELECT blob_id FROM notes UNION SELECT blob_id FROM attachments)"""
SUBTREE = """WITH RECURSIVE t(id) AS (VALUES(?) UNION
             SELECT note_id FROM branches JOIN t ON parent_id = id) SELECT id FROM t"""


def run(folder: Path) -> None:
    db = sqlite3.connect(folder / "notes.db")
    db.executescript(SCHEMA)

    def blob(data, encrypted=0, key=None):
        key = key or hashlib.sha256(data).hexdigest()
        db.execute("INSERT OR IGNORE INTO blobs VALUES (?,?,?,?)", (key, len(data), encrypted, data))
        return key

    def note(note_id, title, parent, position, body):
        db.execute("INSERT INTO notes VALUES (?,?,0,?,1,1)", (note_id, title, blob(body)))
        db.execute("INSERT INTO branches VALUES (?,?,?,0)", (parent, note_id, position))

    def rejected(sql):
        try:
            db.execute(sql)
        except sqlite3.IntegrityError:
            db.rollback()
            return True
        db.rollback()
        return False

    body, title, image = b"SECRET-BODY-" * 40, "SECRET-TITLE", b"SECRET-IMAGE" * 9
    note("A", title, "root", 20, b"folder body")
    note("B", "first", "root", 10, b"b")
    note("C", "child", "A", 10, body)
    for owner in "AC":
        db.execute("INSERT INTO attachments VALUES (?,?,?,0,?,1)", ("at" + owner, owner, "x.png", blob(image)))
    db.commit()

    order = [r[0] for r in db.execute(
        "SELECT note_id FROM branches WHERE parent_id = 'root' ORDER BY position")]
    assert order == ["B", "A"], order
    assert db.execute("SELECT count(*) FROM blobs WHERE content = ?", (image,)).fetchone() == (1,)
    assert rejected("INSERT INTO branches VALUES ('A','A',1,0)")
    assert rejected("INSERT INTO branches VALUES ('A','C',1,0)")
    assert rejected(f"DELETE FROM blobs WHERE blob_id = '{hashlib.sha256(image).hexdigest()}'")

    # 하위 트리 보호: 제목, 본문, 첨부를 바꾸고 평문이 파일에 남지 않는지 본다.
    for note_id in [r[0] for r in db.execute(SUBTREE, ("A",))]:
        for table, column in (("notes", "title"), ("attachments", "name")):
            db.execute(f"UPDATE {table} SET is_protected = 1, {column} = ?, blob_id = ? WHERE note_id = ?",
                       (os.urandom(16).hex(), blob(os.urandom(64), 1, os.urandom(32).hex()), note_id))
    db.execute(GC)
    db.commit()
    db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
    raw = b"".join(p.read_bytes() for p in folder.glob("notes.db*"))
    assert not any(s in raw for s in (b"SECRET-BODY", b"SECRET-TITLE", b"SECRET-IMAGE"))

    # 실행 중 백업과 삭제
    copy = sqlite3.connect(folder / "backup.db")
    db.backup(copy)
    assert copy.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    assert copy.execute("SELECT count(*) FROM notes").fetchone() == (4,)
    copy.close()
    db.execute("DELETE FROM notes WHERE note_id = 'C'")
    db.execute(GC)
    db.commit()
    assert db.execute("SELECT count(*) FROM attachments").fetchone() == (1,)
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    db.close()


with tempfile.TemporaryDirectory() as folder:
    run(Path(folder))
print("schema.sql: 모든 검사 통과")
