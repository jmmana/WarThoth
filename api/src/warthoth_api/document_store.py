"""SQLite storage of documents, revisions and decisions."""

import json
import os
import sqlite3
import threading
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from .api_error import ApiError

_SCHEMA_NUMBER = 1
_STATUSES = ("queued", "processing", "accepted", "needs_review", "failed", "approved", "returned")
_BLOCKING = ("contract_error", "missing_essential")
_SUMMARY = ("id", "file_name", "source", "status", "page_count", "created_at", "updated_at", "revision",
            "reason_count", "issuer_name", "number", "issue_date", "currency", "grand_total")
_SCHEMA = """
CREATE TABLE documents (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL UNIQUE, sha256 TEXT NOT NULL UNIQUE,
    file_name TEXT NOT NULL, source TEXT, status TEXT NOT NULL, page_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 0,
    reason_count INTEGER NOT NULL DEFAULT 0, issuer_name TEXT, number TEXT, issue_date TEXT, currency TEXT,
    grand_total TEXT, failure TEXT, metadata TEXT NOT NULL DEFAULT '{}');
CREATE TABLE revisions (
    document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE, number INTEGER NOT NULL,
    author TEXT NOT NULL, created_at TEXT NOT NULL, reason TEXT, document TEXT NOT NULL, checks TEXT NOT NULL,
    reasons TEXT NOT NULL, PRIMARY KEY (document_id, number));
CREATE TABLE decisions (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL, revision INTEGER NOT NULL,
    decision TEXT NOT NULL, reason TEXT, created_at TEXT NOT NULL,
    FOREIGN KEY (document_id, revision) REFERENCES revisions(document_id, number) ON DELETE CASCADE);
CREATE INDEX documents_by_status ON documents(status, seq);
"""


def _now() -> str:
    """Current instant in ISO 8601 UTC."""
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _read_text(document: dict, section: str, name: str) -> str | None:
    """Return a text field of a document, or None when it is not text."""
    part = document.get(section)
    value = part.get(name) if isinstance(part, dict) else None
    return value if isinstance(value, str) else None


class DocumentStore:
    """One connection shared under a lock; every multi-step write is one transaction."""

    def __init__(self, path: Path) -> None:
        """Open or create the database and check its schema version."""
        os.close(os.open(path, os.O_WRONLY | os.O_CREAT, 0o600))
        path.chmod(0o600)
        self.lock = threading.RLock()
        self._db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        self._db.create_function("fold", 1, lambda text: (text or "").casefold(), deterministic=True)
        for pragma in ("journal_mode=WAL", "foreign_keys=ON", "secure_delete=ON"):
            self._db.execute(f"PRAGMA {pragma}")
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            self._db.executescript(f"BEGIN;{_SCHEMA}PRAGMA user_version={_SCHEMA_NUMBER};COMMIT;")
        elif version != _SCHEMA_NUMBER:
            raise RuntimeError(f"Unknown database schema version {version}.")

    def close(self) -> None:
        """Close the database."""
        with self.lock:
            self._db.close()

    @contextmanager
    def _transaction(self):
        """Commit every statement of the block or none."""
        with self.lock:
            self._db.execute("BEGIN IMMEDIATE")
            try:
                yield self._db
                self._db.execute("COMMIT")
            except BaseException:
                self._db.execute("ROLLBACK")
                raise

    def _query(self, sql: str, values: tuple = ()) -> list[sqlite3.Row]:
        """Read rows with bound parameters."""
        with self.lock:
            return self._db.execute(sql, values).fetchall()

    def _get_row(self, document_id: str) -> sqlite3.Row:
        """Return the row of an existing document."""
        rows = self._query("SELECT * FROM documents WHERE id = ?", (document_id,))
        if not rows:
            raise ApiError(404, "not_found", "El documento no existe.")
        return rows[0]

    def list_ids(self) -> set[str]:
        """Ids of every stored document."""
        return {row["id"] for row in self._query("SELECT id FROM documents")}

    def get_summary(self, document_id: str) -> dict:
        """Summary of one document."""
        row = self._get_row(document_id)
        return {name: row[name] for name in _SUMMARY}

    def find_by_hash(self, sha256: str) -> str | None:
        """Id of the document with the same content, if any."""
        rows = self._query("SELECT id FROM documents WHERE sha256 = ?", (sha256,))
        return rows[0]["id"] if rows else None

    def add_document(self, document_id: str, sha256: str, file_name: str) -> None:
        """Put a new document in the queue."""
        now = _now()
        with self._transaction() as db:
            db.execute("INSERT INTO documents (id, sha256, file_name, status, created_at, updated_at) "
                       "VALUES (?, ?, ?, 'queued', ?, ?)", (document_id, sha256, file_name, now, now))

    def list_documents(self, status: str | None, search: str | None, cursor: int | None, limit: int) -> dict:
        """One page of summaries, newest first, with the count of every status."""
        clauses, values = [], []
        if status:
            clauses.append("status = ?")
            values.append(status)
        if search:
            needle = search.casefold()
            clauses.append("(instr(fold(file_name), ?) OR instr(fold(issuer_name), ?) OR instr(fold(number), ?))")
            values += [needle] * 3
        if cursor is not None:
            clauses.append("seq < ?")
            values.append(cursor)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._query(f"SELECT * FROM documents {where} ORDER BY seq DESC LIMIT ?", (*values, limit + 1))
        counts = dict.fromkeys(_STATUSES, 0)
        counts.update(self._query("SELECT status, COUNT(*) FROM documents GROUP BY status"))
        return {"items": [{name: row[name] for name in _SUMMARY} for row in rows[:limit]],
                "next_cursor": str(rows[limit - 1]["seq"]) if len(rows) > limit else None, "counts": counts}

    def get_detail(self, document_id: str) -> dict:
        """Summary plus failure, revisions, decisions and metadata."""
        with self.lock:
            row = self._get_row(document_id)
            revisions = self._query("SELECT * FROM revisions WHERE document_id = ? ORDER BY number", (document_id,))
            decisions = self._query("SELECT revision, decision, reason, created_at FROM decisions "
                                    "WHERE document_id = ? ORDER BY seq", (document_id,))
        return {name: row[name] for name in _SUMMARY} | {
            "failure": json.loads(row["failure"]) if row["failure"] else None,
            "revisions": [{"number": item["number"], "author": item["author"], "created_at": item["created_at"],
                           "reason": item["reason"], "document": json.loads(item["document"]),
                           "checks": json.loads(item["checks"]), "reasons": json.loads(item["reasons"])}
                          for item in revisions],
            "decisions": [dict(item) for item in decisions],
            "metadata": json.loads(row["metadata"])}

    def update_interrupted(self) -> None:
        """Put back the documents a stopped server left in process."""
        with self._transaction() as db:
            db.execute("UPDATE documents SET status = 'queued', updated_at = ? WHERE status = 'processing'", (_now(),))

    def take_next(self) -> str | None:
        """Take the oldest queued document."""
        with self._transaction() as db:
            row = db.execute("SELECT id FROM documents WHERE status = 'queued' ORDER BY seq LIMIT 1").fetchone()
            if row is None:
                return None
            db.execute("UPDATE documents SET status = 'processing', updated_at = ? WHERE id = ?", (_now(), row["id"]))
            return row["id"]

    def save_reading(self, document_id: str, result: dict, source: str | None, page_count: int) -> None:
        """Keep the Engine result: revision 1, or the failure."""
        failure, document = result["failure"], result["document"]
        status = "failed" if failure else result["decision"]
        with self._transaction() as db:
            db.execute("UPDATE documents SET status = ?, source = ?, page_count = ?, updated_at = ?, failure = ?, "
                       "metadata = ? WHERE id = ?",
                       (status, source, page_count, _now(), json.dumps(failure) if failure else None,
                        json.dumps(result["metadata"]), document_id))
            if not failure:
                self._add_revision_row(db, document_id, 1, "engine", None, document, result["checks"],
                                      result["reasons"])

    def retry(self, document_id: str) -> None:
        """Queue a failed document again."""
        with self._transaction() as db:
            if self._get_row(document_id)["status"] != "failed":
                raise ApiError(409, "not_failed", "Solo se puede repetir un documento fallido.")
            db.execute("UPDATE documents SET status = 'queued', failure = NULL, updated_at = ? WHERE id = ?",
                       (_now(), document_id))

    def add_revision(self, document_id: str, expected: int, document: dict, reason: str, checks: dict,
                     reasons: list[dict]) -> None:
        """Keep a correction; it cancels any earlier decision's effect."""
        with self._transaction() as db:
            self._check_expected(document_id, expected)
            self._add_revision_row(db, document_id, expected + 1, "user", reason, document, checks, reasons)
            db.execute("UPDATE documents SET status = ?, updated_at = ? WHERE id = ?",
                       ("needs_review" if reasons else "accepted", _now(), document_id))

    def add_decision(self, document_id: str, expected: int, decision: str, reason: str | None) -> None:
        """Approve or return one exact revision."""
        with self._transaction() as db:
            self._check_expected(document_id, expected)
            if decision == "approved":
                stored = db.execute("SELECT reasons FROM revisions WHERE document_id = ? AND number = ?",
                                    (document_id, expected)).fetchone()
                reasons = json.loads(stored["reasons"])
                if any(item["code"] in _BLOCKING for item in reasons):
                    raise ApiError(422, "has_blocking_reasons",
                                   "Hay errores de contrato o faltan datos esenciales.")
                if reasons and not reason:
                    raise ApiError(422, "reason_required", "Aprobar con avisos exige un motivo.")
            now = _now()
            db.execute("INSERT INTO decisions (document_id, revision, decision, reason, created_at) "
                       "VALUES (?, ?, ?, ?, ?)", (document_id, expected, decision, reason, now))
            db.execute("UPDATE documents SET status = ?, updated_at = ? WHERE id = ?", (decision, now, document_id))

    def delete(self, document_id: str) -> None:
        """Forget a document with its revisions and decisions."""
        with self._transaction() as db:
            self._get_row(document_id)
            db.execute("DELETE FROM documents WHERE id = ?", (document_id,))

    def list_approved(self, document_id: str | None = None) -> list[dict]:
        """Approved documents with the approved revision, oldest first."""
        sql = ("SELECT d.id, d.file_name, d.metadata, r.number, r.document, c.created_at AS approved_at, c.reason "
               "FROM documents d JOIN revisions r ON r.document_id = d.id AND r.number = d.revision "
               "JOIN decisions c ON c.seq = (SELECT MAX(seq) FROM decisions WHERE document_id = d.id) "
               "WHERE d.status = 'approved'")
        rows = (self._query(sql + " AND d.id = ?", (document_id,)) if document_id
                else self._query(sql + " ORDER BY d.seq"))
        return [{"id": row["id"], "file_name": row["file_name"], "revision": row["number"],
                 "approved_at": row["approved_at"], "approval_reason": row["reason"],
                 "document": json.loads(row["document"]), "metadata": json.loads(row["metadata"])} for row in rows]

    def _check_expected(self, document_id: str, expected: int) -> None:
        """Refuse a write made over another revision or before there is one."""
        row = self._get_row(document_id)
        if row["status"] in ("queued", "processing", "failed"):
            raise ApiError(409, "no_revision", "El documento aún no tiene una lectura.")
        if row["revision"] != expected:
            raise ApiError(409, "revision_conflict", "El documento cambió; vuelva a cargarlo.")

    def _add_revision_row(self, db, document_id: str, number: int, author: str, reason: str | None, document: dict,
                         checks: dict, reasons: list[dict]) -> None:
        """Store one revision and refresh the fields shown in the list."""
        db.execute("INSERT INTO revisions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (document_id, number, author, _now(), reason, json.dumps(document, ensure_ascii=False),
                    json.dumps(checks, ensure_ascii=False), json.dumps(reasons, ensure_ascii=False)))
        db.execute("UPDATE documents SET revision = ?, reason_count = ?, issuer_name = ?, number = ?, "
                   "issue_date = ?, currency = ?, grand_total = ? WHERE id = ?",
                   (number, len(reasons), _read_text(document, "issuer", "name"),
                    _read_text(document, "header", "number"), _read_text(document, "header", "issue_date"),
                    _read_text(document, "header", "currency"), _read_text(document, "totals", "grand_total"),
                    document_id))
