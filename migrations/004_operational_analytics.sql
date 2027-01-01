ALTER TABLE coupon_query_event
  ADD COLUMN IF NOT EXISTS duration_ms integer CHECK (duration_ms IS NULL OR duration_ms >= 0),
  ADD COLUMN IF NOT EXISTS error_type text CHECK (error_type IS NULL OR length(error_type) <= 128);

ALTER TABLE coupon_query_event
  DROP CONSTRAINT IF EXISTS coupon_query_event_status_check,
  ADD CONSTRAINT coupon_query_event_status_check CHECK (
    status IN ('ok','partial','no_results','needs_clarification','out_of_scope','error')
  );

ALTER TABLE coupon_query_merchant
  DROP CONSTRAINT IF EXISTS coupon_query_merchant_resolution_check,
  ADD CONSTRAINT coupon_query_merchant_resolution_check CHECK (
    resolution IN ('matched','ambiguous','not_found','out_of_scope','error')
  );

CREATE INDEX IF NOT EXISTS coupon_query_event_status_created_idx
  ON coupon_query_event (status, created_at DESC);

CREATE INDEX IF NOT EXISTS coupon_query_merchant_requested_idx
  ON coupon_query_merchant (requested_merchant);
