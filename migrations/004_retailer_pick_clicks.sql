-- Additive fields and aggregate click tracking for published retailer picks.
ALTER TABLE retailer_deal_candidates
    ADD COLUMN IF NOT EXISTS category TEXT NOT NULL DEFAULT 'Shopping';

CREATE TABLE IF NOT EXISTS retailer_pick_clicks (
    id BIGSERIAL PRIMARY KEY,
    candidate_id BIGINT NOT NULL REFERENCES retailer_deal_candidates(id),
    clicked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_retailer_pick_clicks_candidate_time
    ON retailer_pick_clicks(candidate_id, clicked_at);
