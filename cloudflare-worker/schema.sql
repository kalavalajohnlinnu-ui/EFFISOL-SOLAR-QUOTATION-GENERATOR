-- EffiSol Solar Proposal Studio — Cloudflare D1 (SQLite) Schema
-- Run via: wrangler d1 execute effisol-db --remote --file=./schema.sql

CREATE TABLE IF NOT EXISTS staff (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    google_sub TEXT UNIQUE,
    name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('owner', 'manager', 'rep')),
    discount_cap REAL NOT NULL DEFAULT 5.0,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    staff_id TEXT NOT NULL,
    email TEXT NOT NULL,
    role TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_staff_id ON sessions(staff_id);

CREATE TABLE IF NOT EXISTS auth_rate_limits (
    ip TEXT PRIMARY KEY,
    window_start INTEGER NOT NULL,
    count INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS pricing_rules (
    system_type TEXT PRIMARY KEY CHECK (system_type IN ('ongrid', 'offgrid', 'hybrid')),
    base_rate_per_kw REAL NOT NULL,
    cost_floor_per_kw REAL NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote_no TEXT UNIQUE NOT NULL,
    verify_code TEXT UNIQUE NOT NULL,
    idempotency_key TEXT UNIQUE,
    staff_email TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    masked_customer TEXT,
    customer_phone TEXT,
    masked_phone TEXT,
    city TEXT,
    system_type TEXT NOT NULL,
    capacity_kw REAL NOT NULL,
    components_summary TEXT,
    gross_amount REAL NOT NULL,
    discount_amount REAL NOT NULL,
    discount_pct REAL NOT NULL,
    net_amount REAL NOT NULL,
    valid_until TEXT,
    status TEXT NOT NULL CHECK (status IN ('approved', 'pending_approval', 'rejected', 'cancelled')),
    client_ip TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- Insert-only, HMAC-SHA256 hash-chained audit trail
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prev_hash TEXT NOT NULL,
    row_hash TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    actor_email TEXT NOT NULL,
    client_ip TEXT NOT NULL,
    action TEXT NOT NULL,
    details_json TEXT NOT NULL,
    risk TEXT NOT NULL DEFAULT 'LOW'
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_audit_prev_hash ON audit_log(prev_hash);

CREATE TRIGGER IF NOT EXISTS trg_audit_no_update
BEFORE UPDATE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit_log is append-only: UPDATE forbidden');
END;

CREATE TRIGGER IF NOT EXISTS trg_audit_no_delete
BEFORE DELETE ON audit_log
BEGIN
    SELECT RAISE(ABORT, 'audit_log is append-only: DELETE forbidden');
END;

-- Enforce quote immutability
CREATE TRIGGER IF NOT EXISTS trg_quotes_no_delete
BEFORE DELETE ON quotes
BEGIN
    SELECT RAISE(ABORT, 'quotes are immutable: DELETE forbidden');
END;

-- Seed default pricing floors
INSERT OR IGNORE INTO pricing_rules (system_type, base_rate_per_kw, cost_floor_per_kw, updated_at) VALUES
    ('ongrid', 55000, 46000, datetime('now')),
    ('offgrid', 75000, 63000, datetime('now')),
    ('hybrid', 85000, 72000, datetime('now'));

-- Seed initial Owner account (google_sub binds automatically on first Google Sign-In)
INSERT OR IGNORE INTO staff (id, email, name, role, discount_cap, active, created_at, updated_at) VALUES
    ('staff-owner-1', 'admin@effisol.in', 'Owner Admin', 'owner', 100.0, 1, datetime('now'), datetime('now')),
    ('staff-owner-2', 'kalavalajohnlinnu@gmail.com', 'Primary Owner', 'owner', 100.0, 1, datetime('now'), datetime('now'));
