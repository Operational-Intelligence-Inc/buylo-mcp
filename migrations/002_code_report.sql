-- Daily counts of reported coupon results. Counters rather than one row per
-- report: nothing about who reported is stored, and an unauthenticated caller
-- cannot grow the table beyond one row per known code per day.
CREATE TABLE code_report_daily (
    mode text NOT NULL CHECK (mode IN ('fixture','approved')),
    merchant_id bigint NOT NULL REFERENCES merchant(id),
    code_key text NOT NULL CHECK (length(code_key) BETWEEN 1 AND 256),
    reported_on date NOT NULL,
    worked_count bigint NOT NULL DEFAULT 0 CHECK (worked_count >= 0),
    failed_count bigint NOT NULL DEFAULT 0 CHECK (failed_count >= 0),
    PRIMARY KEY (mode, merchant_id, code_key, reported_on)
);

DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'savings_reader') THEN
        GRANT SELECT, INSERT, UPDATE ON code_report_daily TO savings_reader;
    END IF;
END
$$;
