-- Migration 001: Core Tables
-- Engineering Colleges Database Schema
--
-- Idempotent: CREATE TABLE IF NOT EXISTS only — safe to re-run when tables are missing.
--
-- Timezone: The application sets `time_zone = '+00:00'` on every MySQL connection,
-- so CURRENT_TIMESTAMP and UTC_TIMESTAMP() both return UTC. All DATETIME columns
-- store UTC; the frontend converts to the user's local timezone for display.
--
-- Table creation order respects FK dependencies:
--   states → institutions → users → college_courses → reviews → review_verifications

-- ============================================================================
-- STATES TABLE
-- ============================================================================
-- Indian states (no FK dependencies)

CREATE TABLE IF NOT EXISTS states (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    name                VARCHAR(50)  UNIQUE NOT NULL COMMENT 'State name',
    state_code          VARCHAR(2)   UNIQUE NOT NULL COMMENT 'ISO 3166-2 state code',
    region              VARCHAR(50)  NULL COMMENT 'Region (North, South, East, West, Northeast)',

    is_active           BOOLEAN      DEFAULT TRUE,
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_state_code (state_code),
    INDEX idx_region (region)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- COURSES TABLE
-- ============================================================================
-- Engineering courses (no FK dependencies)

CREATE TABLE IF NOT EXISTS courses (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    name                VARCHAR(100) NOT NULL COMMENT 'Course name (e.g., Computer Science & Engineering)',
    code                VARCHAR(10)  UNIQUE NOT NULL COMMENT 'Course code (e.g., CSE)',
    description         TEXT         NULL COMMENT 'Course description',

    is_active           BOOLEAN      DEFAULT TRUE,
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_courses_name (name),
    INDEX idx_code (code),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- INSTITUTIONS TABLE
-- ============================================================================
-- Engineering colleges in India (FK → states)

CREATE TABLE IF NOT EXISTS institutions (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    name                VARCHAR(255) NOT NULL COMMENT 'College name',
    acronym             VARCHAR(50)  NULL COMMENT 'College acronym (e.g., IIT, NIT)',

    -- Location & Details
    state_id            VARCHAR(36)  NOT NULL COMMENT 'FK to states.id',
    district            VARCHAR(100) NOT NULL COMMENT 'District name',
    city                VARCHAR(100) NOT NULL COMMENT 'City name',
    established_year    INT          NOT NULL COMMENT 'Year of establishment (YYYY)',
    website             VARCHAR(255) NULL COMMENT 'Official college website',

    -- Ranking Information
    ranking_score       DECIMAL(5,2) NOT NULL DEFAULT 0.0 COMMENT 'Ranking score (0-100)',
    rank_position       INT          NOT NULL DEFAULT 999999 COMMENT 'Overall rank position',
    nirf_ranking        INT          NULL COMMENT 'NIRF ranking if available',

    -- Type & Category
    college_type        ENUM('Government', 'Private', 'Deemed', 'Central') NOT NULL DEFAULT 'Private',
    affiliation         VARCHAR(100) NULL COMMENT 'University/Board affiliation',

    -- Statistics
    placement_rate      DECIMAL(5,2) NULL COMMENT 'Placement rate percentage',
    average_package     DECIMAL(8,2) NULL COMMENT 'Average package (LPA)',
    student_count       INT          NULL COMMENT 'Total student count',
    faculty_count       INT          NULL COMMENT 'Faculty count',

    -- Denormalized counts for performance
    course_count        INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Number of courses offered',
    review_count        INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Total reviews count',
    verified_review_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Verified reviews count',

    -- Average ratings (denormalized for performance)
    avg_rating          DECIMAL(3,2) DEFAULT 0.0 COMMENT 'Average review rating (0-5)',

    -- Status
    is_active           BOOLEAN      DEFAULT TRUE,
    deleted_at          DATETIME     NULL COMMENT 'Soft delete marker',

    -- Timestamps
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Indexes
    INDEX idx_state_id              (state_id),
    INDEX idx_rank_position         (rank_position),
    INDEX idx_college_type          (college_type),
    INDEX idx_ranking_score         (ranking_score DESC),
    INDEX idx_avg_rating            (avg_rating DESC),
    INDEX idx_placement_rate        (placement_rate DESC),
    INDEX idx_district              (district),
    INDEX idx_name                  (name),
    INDEX idx_established_year      (established_year),
    INDEX idx_active_deleted        (is_active, deleted_at),

    FULLTEXT KEY idx_name_ft (name, acronym),

    FOREIGN KEY (state_id) REFERENCES states(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- USERS TABLE
-- ============================================================================
-- User accounts with password hashing (bcrypt) (FK → institutions)

CREATE TABLE IF NOT EXISTS users (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    email               VARCHAR(255) UNIQUE NOT NULL COMMENT 'User email address',
    password_hash       TEXT         NOT NULL COMMENT 'Bcrypt hashed password',
    full_name           VARCHAR(100) NOT NULL COMMENT 'User full name',

    -- User profile (for verified reviews)
    college_id          VARCHAR(36)  NULL COMMENT 'FK to institutions.id - for verified reviews',
    graduation_year     INT          NULL COMMENT 'Year of graduation (YYYY)',
    degree_type         ENUM('B.Tech', 'M.Tech', 'B.E', 'ME', 'Diploma', 'Other') NULL COMMENT 'Degree pursued/completed',

    -- Account status
    is_active           BOOLEAN      DEFAULT TRUE COMMENT 'Soft-delete flag',
    email_verified      BOOLEAN      DEFAULT FALSE COMMENT 'Email verification status',

    -- Timestamps
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP COMMENT 'UTC timestamp',
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'UTC timestamp',

    INDEX idx_email             (email),
    INDEX idx_college_id        (college_id),
    INDEX idx_is_active         (is_active),
    INDEX idx_created_at        (created_at),

    FOREIGN KEY (college_id) REFERENCES institutions(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- COLLEGE_COURSES TABLE (M2M)
-- ============================================================================
-- Many-to-many relationship between institutions and courses
-- (FK → institutions, courses)

CREATE TABLE IF NOT EXISTS college_courses (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    college_id          VARCHAR(36)  NOT NULL COMMENT 'FK to institutions.id',
    course_id           VARCHAR(36)  NOT NULL COMMENT 'FK to courses.id',

    -- Ranking specific to this college + course combo
    course_rank_score   DECIMAL(5,2) NOT NULL DEFAULT 0.0 COMMENT 'Rank score for this course',
    placement_rate      DECIMAL(5,2) NULL COMMENT 'Placement rate for this course',
    average_package     DECIMAL(8,2) NULL COMMENT 'Average package for this course',

    is_active           BOOLEAN      DEFAULT TRUE,
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    UNIQUE KEY uq_college_course (college_id, course_id),
    INDEX idx_college_id (college_id),
    INDEX idx_course_id (course_id),
    INDEX idx_course_rank_score (course_rank_score DESC),

    FOREIGN KEY (college_id) REFERENCES institutions(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- REVIEWS TABLE
-- ============================================================================
-- User reviews for institutions (verified and anonymous)
-- (FK → institutions, users, courses)

CREATE TABLE IF NOT EXISTS reviews (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    college_id          VARCHAR(36)  NOT NULL COMMENT 'FK to institutions.id',

    -- Author info
    user_id             VARCHAR(36)  NULL COMMENT 'FK to users.id (NULL for anonymous reviews)',
    is_anonymous        BOOLEAN      NOT NULL DEFAULT FALSE COMMENT 'TRUE for anonymous reviews',
    is_verified         BOOLEAN      NOT NULL DEFAULT FALSE COMMENT 'TRUE if user identity verified',

    -- Review content
    title               VARCHAR(200) NOT NULL COMMENT 'Review title',
    content             TEXT         NOT NULL COMMENT 'Review content',
    rating              DECIMAL(3,2) NOT NULL COMMENT 'Rating from 1.0 to 5.0',

    -- Categories for structured reviews
    academics_rating    DECIMAL(3,2) NULL COMMENT 'Academics quality (1-5)',
    infrastructure_rating DECIMAL(3,2) NULL COMMENT 'Infrastructure quality (1-5)',
    placement_rating    DECIMAL(3,2) NULL COMMENT 'Placement opportunities (1-5)',
    campus_life_rating  DECIMAL(3,2) NULL COMMENT 'Campus life & culture (1-5)',
    fees_rating         DECIMAL(3,2) NULL COMMENT 'Value for fees (1-5)',

    -- Review metadata
    course_id           VARCHAR(36)  NULL COMMENT 'FK to courses.id (course reviewed)',
    batch_year          INT          NULL COMMENT 'Year of review (YYYY)',
    helpful_count       INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Helpful votes count',

    -- Status & Moderation
    status              ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'approved' COMMENT 'Review moderation status',
    rejection_reason    TEXT         NULL COMMENT 'If rejected, reason why',

    -- Soft delete
    is_deleted          BOOLEAN      DEFAULT FALSE,
    deleted_at          DATETIME     NULL,

    -- Timestamps
    created_at          DATETIME(6)  DEFAULT CURRENT_TIMESTAMP(6),
    updated_at          DATETIME(6)  DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

    -- Indexes
    INDEX idx_college_id            (college_id),
    INDEX idx_user_id               (user_id),
    INDEX idx_is_verified           (is_verified),
    INDEX idx_is_anonymous          (is_anonymous),
    INDEX idx_rating                (rating DESC),
    INDEX idx_status                (status),
    INDEX idx_course_id             (course_id),
    INDEX idx_batch_year            (batch_year),
    INDEX idx_created_at            (created_at DESC),
    INDEX idx_college_status_created (college_id, status, created_at DESC),

    FOREIGN KEY (college_id) REFERENCES institutions(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- REVIEW_VERIFICATIONS TABLE
-- ============================================================================
-- Document verification for verified reviews
-- (FK → reviews, users)

CREATE TABLE IF NOT EXISTS review_verifications (
    id                  VARCHAR(36)  PRIMARY KEY COMMENT 'UUID v4',
    review_id           VARCHAR(36)  NOT NULL UNIQUE COMMENT 'FK to reviews.id',
    user_id             VARCHAR(36)  NOT NULL COMMENT 'FK to users.id',

    -- Document info
    document_type       ENUM('ID_Card', 'Admit_Card', 'Degree_Certificate', 'Mark_Sheet', 'Official_Letter') NOT NULL,
    document_url        VARCHAR(500) NOT NULL COMMENT 'URL to uploaded document image',

    -- Verification status
    verification_status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending',
    verified_by_admin   VARCHAR(36)  NULL COMMENT 'Admin user ID who verified',
    verification_date   DATETIME     NULL COMMENT 'When verification was completed',

    -- Rejection info
    rejection_reason    TEXT         NULL COMMENT 'Reason for rejection',

    -- Timestamps
    created_at          DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Indexes
    INDEX idx_review_id             (review_id),
    INDEX idx_user_id               (user_id),
    INDEX idx_verification_status   (verification_status),
    INDEX idx_created_at            (created_at DESC),

    FOREIGN KEY (review_id) REFERENCES reviews(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- CREATE DATABASE INDEXES FOR PERFORMANCE
-- ============================================================================

-- Composite indexes for common queries
ALTER TABLE institutions ADD INDEX idx_state_rank (state_id, rank_position);
ALTER TABLE institutions ADD INDEX idx_type_rank (college_type, rank_position);
ALTER TABLE reviews ADD INDEX idx_user_verified_created (user_id, is_verified, created_at DESC);
ALTER TABLE reviews ADD INDEX idx_college_rating_created (college_id, rating DESC, created_at DESC);

-- ============================================================================
-- SET DEFAULT TIME_ZONE FOR ALL CONNECTIONS
-- ============================================================================

SET time_zone = '+00:00';
