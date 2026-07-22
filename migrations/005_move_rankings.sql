-- Migration 005: Extract rankings into a dedicated table
--
-- Moves `nirf_ranking` out of `institutions` and into a new `institution_rankings`
-- table that also supports QS World and TOI rankings per year.
--
-- `ranking_score` and `rank_position` remain on `institutions` (internal platform rankings).

-- ============================================================================
-- 1. INSTITUTIONS — drop nirf_ranking
-- ============================================================================

ALTER TABLE institutions
    DROP COLUMN nirf_ranking;

-- ============================================================================
-- 2. INSTITUTION_RANKINGS — new table
-- ============================================================================

CREATE TABLE IF NOT EXISTS institution_rankings (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    institution_id      VARCHAR(36)  NOT NULL COMMENT 'FK to institutions.id',
    year                INT          NOT NULL COMMENT 'Ranking year (YYYY)',

    -- External rankings (NULL = not ranked in this source for this year)
    nirf_ranking        INT          NULL COMMENT 'NIRF ranking',
    qs_world_ranking    INT          NULL COMMENT 'QS World University ranking',
    toi_ranking         INT          NULL COMMENT 'Times of India ranking',

    -- Status
    is_active           BOOLEAN      DEFAULT TRUE,

    -- Timestamps
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Constraints
    UNIQUE KEY uq_institution_year (institution_id, year),
    INDEX idx_institution_id (institution_id),
    INDEX idx_year (year),
    INDEX idx_nirf (nirf_ranking),
    INDEX idx_qs_world (qs_world_ranking),

    FOREIGN KEY (institution_id) REFERENCES institutions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
