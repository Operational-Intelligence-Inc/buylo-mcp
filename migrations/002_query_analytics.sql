CREATE TABLE coupon_query_event (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at timestamptz NOT NULL DEFAULT now(),
    data_mode text NOT NULL CHECK (data_mode IN ('fixture','approved')),
    snapshot_id bigint REFERENCES dataset_snapshot(id),
    status text NOT NULL CHECK (
        status IN ('ok','partial','no_results','needs_clarification','out_of_scope')
    ),
    product_category text CHECK (length(product_category) <= 100),
    country char(2),
    merchant_count integer NOT NULL CHECK (merchant_count BETWEEN 0 AND 5),
    total_offer_count integer NOT NULL CHECK (total_offer_count >= 0),
    source text NOT NULL DEFAULT 'mcp' CHECK (length(source) BETWEEN 1 AND 32)
);

CREATE TABLE coupon_query_merchant (
    event_id bigint NOT NULL REFERENCES coupon_query_event(id) ON DELETE CASCADE,
    position smallint NOT NULL CHECK (position >= 0),
    requested_merchant text CHECK (length(requested_merchant) <= 253),
    resolution text NOT NULL CHECK (
        resolution IN ('matched','ambiguous','not_found','out_of_scope')
    ),
    resolved_domain text CHECK (length(resolved_domain) <= 253),
    resolved_name text CHECK (length(resolved_name) <= 253),
    reason text CHECK (length(reason) <= 64),
    offer_count integer NOT NULL CHECK (offer_count >= 0),
    PRIMARY KEY (event_id, position)
);

CREATE INDEX coupon_query_event_created_idx ON coupon_query_event (created_at DESC);
CREATE INDEX coupon_query_merchant_domain_idx ON coupon_query_merchant (resolved_domain);
CREATE INDEX coupon_query_event_category_idx ON coupon_query_event (product_category);
