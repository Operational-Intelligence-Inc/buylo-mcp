CREATE TABLE coupon_report_daily (
    mode text NOT NULL CHECK (mode IN ('fixture','approved')),
    merchant_id bigint NOT NULL REFERENCES merchant(id),
    code_key text NOT NULL CHECK (length(code_key) BETWEEN 1 AND 256),
    reported_on date NOT NULL,
    worked_count bigint NOT NULL DEFAULT 0 CHECK (worked_count >= 0),
    failed_count bigint NOT NULL DEFAULT 0 CHECK (failed_count >= 0),
    PRIMARY KEY (mode, merchant_id, code_key, reported_on)
);

CREATE INDEX coupon_report_daily_reported_idx
  ON coupon_report_daily (reported_on DESC, mode);
