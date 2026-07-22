-- Migration 004: Add cutoff rounds, JEE Main cutoff, and university name
--
-- 1. institutions.university_name  — parent/granting university
-- 2. college_courses.jee_main_cutoff — general JEE Main rank cutoff
-- 3. college_courses.year           — admission year (makes the unique key year-aware)
-- 4. cutoff_rounds                  — round-wise JEE Main cutoff per college+course+year
--    Rounding is variable: some colleges have 1 round, others 5+.
--    NULL rank means the college does not participate in that round.

-- ============================================================================
-- 1. INSTITUTIONS — add university_name
-- ============================================================================

ALTER TABLE institutions
    ADD COLUMN university_name VARCHAR(255) NULL COMMENT 'Parent/granting university name'
    AFTER affiliation;

-- ============================================================================
-- 2. COLLEGE_COURSES — add jee_main_cutoff and year
-- ============================================================================

ALTER TABLE college_courses
    ADD COLUMN jee_main_cutoff INT NULL COMMENT 'General JEE Main rank cutoff (most recent / all-India)',
    ADD COLUMN year INT NULL COMMENT 'Admission year (YYYY)';

-- Update unique constraint to include year (drop old, add new)
ALTER TABLE college_courses
    DROP INDEX uq_college_course;

ALTER TABLE college_courses
    ADD UNIQUE KEY uq_college_course_year (college_id, course_id, year);

-- Index for fast cutoff lookups
ALTER TABLE college_courses
    ADD INDEX idx_jee_main_cutoff (jee_main_cutoff);

-- ============================================================================
-- 3. CUTOFF_ROUNDS — round-wise JEE Main cutoff
-- ============================================================================
-- Each row = one round for one college+course+year.
-- rank_open / rank_close give the range; NULLs mean "not available".
-- Columns after round_name are nullable: a college may only have e.g.
-- Round 1 + Round 2 and never touch CSAB or Spot rounds.

CREATE TABLE IF NOT EXISTS cutoff_rounds (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    college_course_id   VARCHAR(36)  NOT NULL COMMENT 'FK to college_courses.id',
    year                INT          NOT NULL COMMENT 'Admission year (YYYY)',

    -- Round identification
    round_number        INT          NOT NULL COMMENT 'Round sequence (1, 2, 3 …)',
    round_name          VARCHAR(50)  NOT NULL COMMENT 'Human-readable name (e.g. Round 1, CSAB Special Round)',

    -- Cutoff ranks for this round
    rank_open           INT          NULL COMMENT 'Opening rank (lower = more competitive)',
    rank_close          INT          NULL COMMENT 'Closing rank',

    -- Optional category-wise cutoffs (NULL = not available for this round)
    rank_open_general   INT          NULL COMMENT 'General category opening rank',
    rank_close_general  INT          NULL COMMENT 'General category closing rank',
    rank_open_obc       INT          NULL COMMENT 'OBC category opening rank',
    rank_close_obc      INT          NULL COMMENT 'OBC category closing rank',
    rank_open_sc        INT          NULL COMMENT 'SC category opening rank',
    rank_close_sc       INT          NULL COMMENT 'SC category closing rank',
    rank_open_st        INT          NULL COMMENT 'ST category opening rank',
    rank_close_st       INT          NULL COMMENT 'ST category closing rank',
    rank_open_ews       INT          NULL COMMENT 'EWS category opening rank',
    rank_close_ews      INT          NULL COMMENT 'EWS category closing rank',

    -- Source metadata
    source              VARCHAR(100) NULL COMMENT 'Data source (e.g. JoSAA, CSAB, College Website)',
    last_verified_at    DATETIME     NULL COMMENT 'When this row was last verified',

    -- Status
    is_active           BOOLEAN      DEFAULT TRUE,

    -- Timestamps
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Constraints
    UNIQUE KEY uq_cc_round (college_course_id, year, round_number),
    INDEX idx_college_course_id (college_course_id),
    INDEX idx_year (year),
    INDEX idx_round_number (round_number),

    FOREIGN KEY (college_course_id) REFERENCES college_courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
