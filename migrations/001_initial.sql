CREATE TABLE IF NOT EXISTS schema_migration (
    version text PRIMARY KEY,
    checksum char(64) NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE dataset_snapshot (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    mode text NOT NULL CHECK (mode IN ('fixture','approved')),
    origin text NOT NULL,
    revision text NOT NULL,
    generated_on date NOT NULL,
    manifest_sha256 char(64) NOT NULL,
    content_sha256 char(64) NOT NULL,
    source_policy_sha256 char(64) NOT NULL,
    merchant_policy_sha256 char(64) NOT NULL,
    status text NOT NULL CHECK (status IN ('staging','ready','failed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    reported_stores integer CHECK (reported_stores >= 0),
    reported_codes integer CHECK (reported_codes >= 0),
    imported_stores integer CHECK (imported_stores >= 0),
    imported_codes integer CHECK (imported_codes >= 0),
    UNIQUE (mode, origin, revision, content_sha256,
            source_policy_sha256, merchant_policy_sha256)
);

CREATE TABLE active_dataset (
    mode text PRIMARY KEY CHECK (mode IN ('fixture','approved')),
    snapshot_id bigint NOT NULL REFERENCES dataset_snapshot(id),
    activated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE merchant (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    domain text NOT NULL UNIQUE CHECK (length(domain) BETWEEN 1 AND 253),
    display_name text NOT NULL,
    CHECK (domain = lower(domain))
);

CREATE TABLE merchant_alias (
    alias_normalized text NOT NULL,
    merchant_id bigint NOT NULL REFERENCES merchant(id),
    PRIMARY KEY (alias_normalized, merchant_id)
);

CREATE TABLE coupon (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    snapshot_id bigint NOT NULL REFERENCES dataset_snapshot(id) ON DELETE CASCADE,
    merchant_id bigint NOT NULL REFERENCES merchant(id),
    code text NOT NULL CHECK (length(code) BETWEEN 1 AND 128),
    code_key text NOT NULL CHECK (length(code_key) BETWEEN 1 AND 256),
    description text CHECK (length(description) <= 1000),
    source_ids text[] NOT NULL CHECK (cardinality(source_ids) > 0),
    last_seen date,
    expires_on date,
    verified_at timestamptz,
    verification_status text NOT NULL DEFAULT 'unverified'
      CHECK (verification_status IN ('unverified','verified','invalid')),
    UNIQUE (snapshot_id, merchant_id, code_key)
);

CREATE INDEX coupon_lookup_idx
    ON coupon (snapshot_id, merchant_id, last_seen DESC NULLS LAST, id);
CREATE INDEX coupon_sources_idx ON coupon USING gin(source_ids);

DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'savings_reader')
       AND EXISTS (SELECT FROM pg_roles WHERE rolname = current_user AND rolcreaterole) THEN
        CREATE ROLE savings_reader LOGIN PASSWORD 'savings_reader';
    END IF;
END
$$;

DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'savings_reader') THEN
        EXECUTE format('GRANT CONNECT ON DATABASE %I TO savings_reader', current_database());
        GRANT USAGE ON SCHEMA public TO savings_reader;
        GRANT SELECT ON dataset_snapshot, active_dataset, merchant, merchant_alias, coupon
          TO savings_reader;
    END IF;
END
$$;
