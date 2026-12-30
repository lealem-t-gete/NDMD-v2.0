CREATE EXTENSION IF NOT EXISTS timescaledb;

DO $$ BEGIN
    CREATE TYPE user_role AS ENUM ('admin', 'support', 'viewer');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE device_status AS ENUM ('online', 'unstable', 'offline', 'unknown');
EXCEPTION WHEN duplicate_object THEN null; END $$;

DO $$ BEGIN
    CREATE TYPE check_protocol AS ENUM ('icmp', 'tcp', 'http', 'snmp');
EXCEPTION WHEN duplicate_object THEN null; END $$;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role user_role NOT NULL DEFAULT 'viewer',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS devices (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    ip_address INET UNIQUE NOT NULL,
    mac_address VARCHAR(32),
    location VARCHAR(120),
    device_type VARCHAR(50) DEFAULT 'workstation',
    parent_device_id INT REFERENCES devices(id) ON DELETE SET NULL,
    protocol check_protocol NOT NULL DEFAULT 'icmp',
    port INT,
    status device_status NOT NULL DEFAULT 'unknown',
    last_latency_ms DOUBLE PRECISION,
    packet_loss DOUBLE PRECISION DEFAULT 0.0,
    consecutive_failures INT NOT NULL DEFAULT 0,
    last_checked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS device_metrics (
    time TIMESTAMPTZ NOT NULL,
    device_id INT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    status device_status NOT NULL,
    latency_ms DOUBLE PRECISION,
    packet_loss DOUBLE PRECISION DEFAULT 0.0
);

SELECT create_hypertable('device_metrics', 'time', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_metrics_device_time ON device_metrics (device_id, time DESC);

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    device_id INT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    severity VARCHAR(20) NOT NULL DEFAULT 'critical',
    message TEXT NOT NULL,
    acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS system_settings (
    key VARCHAR(64) PRIMARY KEY,
    value VARCHAR(255) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

INSERT INTO system_settings (key, value) VALUES
    ('poll_interval_seconds', '15'),
    ('latency_unstable_ms', '120'),
    ('failure_threshold', '3')
ON CONFLICT (key) DO NOTHING;

CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    target_device_id INT,
    details JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Seed 6 sample laboratory devices (matches acceptance test baseline)
INSERT INTO devices (name, ip_address, mac_address, location, device_type, protocol, port) VALUES
    ('Lab-Core-Router', '127.0.0.1', '00:1A:2B:3C:4D:01', 'Server Rack A', 'router', 'icmp', NULL),
    ('Lab-Switch-01', '127.0.0.2', '00:1A:2B:3C:4D:02', 'Server Rack A', 'switch', 'icmp', NULL),
    ('Lab-Web-Server', '127.0.0.3', '00:1A:2B:3C:4D:03', 'Server Rack B', 'server', 'http', 80),
    ('Lab-PC-01', '127.0.0.4', '00:1A:2B:3C:4D:04', 'Row 1 - Desk 1', 'workstation', 'icmp', NULL),
    ('Lab-PC-02', '127.0.0.5', '00:1A:2B:3C:4D:05', 'Row 1 - Desk 2', 'workstation', 'icmp', NULL),
    ('Lab-AP-North', '127.0.0.6', '00:1A:2B:3C:4D:06', 'Ceiling North', 'ap', 'icmp', NULL)
ON CONFLICT (ip_address) DO NOTHING;

-- Wire basic topology parent links
UPDATE devices SET parent_device_id = (SELECT id FROM devices WHERE name = 'Lab-Core-Router' LIMIT 1)
WHERE name IN ('Lab-Switch-01', 'Lab-AP-North') AND parent_device_id IS NULL;

UPDATE devices SET parent_device_id = (SELECT id FROM devices WHERE name = 'Lab-Switch-01' LIMIT 1)
WHERE name IN ('Lab-Web-Server', 'Lab-PC-01', 'Lab-PC-02') AND parent_device_id IS NULL;
