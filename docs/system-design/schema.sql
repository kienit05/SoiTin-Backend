-- ============================================================
-- PROJECT  : SoiTin
-- DATABASE : PostgreSQL 16
-- EXTENSION: pgvector
-- FILE     : schema.sql
-- VERSION  : 1.0
-- ============================================================
-- Mục đích
-- Khởi tạo cấu trúc cơ sở dữ liệu cho hệ thống
-- hỗ trợ kiểm chứng thông tin tiếng Việt SoiTin.
-- ============================================================


-- ============================================================
-- 01. EXTENSIONS
-- ============================================================

CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- 02. TABLE: sources
-- Quản lý thông tin các nguồn báo chí
-- ============================================================

CREATE TABLE IF NOT EXISTS sources (
    id BIGINT GENERATED ALWAYS AS IDENTITY,

    name VARCHAR(255) NOT NULL,

    website_url TEXT NOT NULL,

    feed_url TEXT,

    policy_url TEXT,

    enabled BOOLEAN NOT NULL DEFAULT FALSE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Primary Key
    CONSTRAINT pk_sources
        PRIMARY KEY (id),

    -- Unique Constraints
    CONSTRAINT uq_sources_website_url
        UNIQUE (website_url),

    CONSTRAINT uq_sources_feed_url
        UNIQUE (feed_url),

    -- Check Constraints
    CONSTRAINT chk_sources_name_not_blank
        CHECK (name ~ '[^[:space:]]'),

    CONSTRAINT chk_sources_website_url_not_blank
        CHECK (website_url ~ '[^[:space:]]'),

    CONSTRAINT chk_sources_enabled_requires_feed
        CHECK (
            NOT enabled
            OR (
                feed_url IS NOT NULL
                AND feed_url ~ '[^[:space:]]'
            )
        )
);

-- ============================================================
-- 03. TABLE: articles
-- Quản lý bài báo và các phiên bản nội dung
-- ============================================================

CREATE TABLE IF NOT EXISTS articles (
    id BIGINT GENERATED ALWAYS AS IDENTITY,

    source_id BIGINT NOT NULL,

    title TEXT,

    canonical_url TEXT NOT NULL,

    content TEXT,

    topic VARCHAR(100),

    published_at TIMESTAMPTZ,

    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    content_hash VARCHAR(64) NOT NULL,

    source_group_id VARCHAR(100),

    is_current BOOLEAN NOT NULL DEFAULT TRUE,

    -- Primary Key
    CONSTRAINT pk_articles
        PRIMARY KEY (id),

    -- Foreign Key
    CONSTRAINT fk_articles_source_id
        FOREIGN KEY (source_id)
        REFERENCES sources (id)
        ON DELETE RESTRICT,

    -- Unique Constraints
    CONSTRAINT uq_articles_url_hash
        UNIQUE (canonical_url, content_hash),

    -- Check Constraints
    CONSTRAINT chk_articles_canonical_url_not_blank
        CHECK (canonical_url ~ '[^[:space:]]'),

    CONSTRAINT chk_articles_content_hash_format
        CHECK (content_hash ~ '^[0-9a-f]{64}$')
);


-- Partial Unique Index
-- Mỗi URL chỉ có tối đa một phiên bản hiện hành

CREATE UNIQUE INDEX IF NOT EXISTS uq_articles_current_url
    ON articles (canonical_url)
    WHERE is_current = TRUE;

-- ============================================================
-- 04. TABLE: chunks
-- Quản lý các đoạn văn bản được chia từ bài báo
-- ============================================================

CREATE TABLE IF NOT EXISTS chunks (
    id BIGINT GENERATED ALWAYS AS IDENTITY,

    article_id BIGINT NOT NULL,

    chunk_index INTEGER NOT NULL,

    content TEXT NOT NULL,

    token_count INTEGER NOT NULL,

    chunk_version VARCHAR(50) NOT NULL DEFAULT 'v1',

    search_vector TSVECTOR GENERATED ALWAYS AS (
        to_tsvector('pg_catalog.simple'::regconfig, content)
    ) STORED,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    -- Primary Key
    CONSTRAINT pk_chunks
        PRIMARY KEY (id),

    -- Foreign Key
    CONSTRAINT fk_chunks_article_id
        FOREIGN KEY (article_id)
        REFERENCES articles (id)
        ON DELETE RESTRICT,

    -- Unique Constraints
    CONSTRAINT uq_chunks_article_version_index
        UNIQUE (article_id, chunk_version, chunk_index),

    -- Check Constraints
    CONSTRAINT chk_chunks_index_nonnegative
        CHECK (chunk_index >= 0),

    CONSTRAINT chk_chunks_content_not_blank
        CHECK (content ~ '[^[:space:]]'),

    CONSTRAINT chk_chunks_token_count_positive
        CHECK (token_count > 0),

    CONSTRAINT chk_chunks_version_not_blank
        CHECK (chunk_version ~ '[^[:space:]]')
);

-- ============================================================
-- 05. TABLE: embeddings
-- Vector ngữ nghĩa của từng đoạn theo phiên bản mô hình
-- ============================================================

CREATE TABLE IF NOT EXISTS embeddings (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    chunk_id BIGINT NOT NULL,
    model_name VARCHAR(255) NOT NULL,
    model_revision VARCHAR(100) NOT NULL,
    embedding VECTOR(384) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_embeddings
        PRIMARY KEY (id),

    CONSTRAINT fk_embeddings_chunk_id
        FOREIGN KEY (chunk_id) REFERENCES chunks (id)
        ON DELETE CASCADE,

    CONSTRAINT uq_embeddings_chunk_model_revision
        UNIQUE (chunk_id, model_name, model_revision),

    CONSTRAINT chk_embeddings_model_name_not_blank
        CHECK (model_name ~ '[^[:space:]]'),

    CONSTRAINT chk_embeddings_model_revision_not_blank
        CHECK (model_revision ~ '[^[:space:]]'),

    CONSTRAINT chk_embeddings_nonzero
        CHECK (vector_norm(embedding) > 0)
);


-- ============================================================
-- 06. TABLE: pipeline_runs
-- Lịch sử thu thập RSS theo từng nguồn
-- ============================================================

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    source_id BIGINT NOT NULL,
    trigger_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'RUNNING',
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    received_count INTEGER NOT NULL DEFAULT 0,
    inserted_count INTEGER NOT NULL DEFAULT 0,
    updated_count INTEGER NOT NULL DEFAULT 0,
    duplicate_count INTEGER NOT NULL DEFAULT 0,
    skipped_count INTEGER NOT NULL DEFAULT 0,
    error_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,

    CONSTRAINT pk_pipeline_runs
        PRIMARY KEY (id),

    CONSTRAINT fk_pipeline_runs_source_id
        FOREIGN KEY (source_id) REFERENCES sources (id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_pipeline_runs_trigger_type
        CHECK (trigger_type IN ('MANUAL', 'SCHEDULED', 'RETRY')),

    CONSTRAINT chk_pipeline_runs_status
        CHECK (status IN ('RUNNING', 'SUCCESS', 'PARTIAL', 'FAILED')),

    CONSTRAINT chk_pipeline_runs_timestamps
        CHECK (
            (status = 'RUNNING' AND finished_at IS NULL)
            OR (status <> 'RUNNING' AND finished_at IS NOT NULL
                AND finished_at >= started_at)
        ),

    CONSTRAINT chk_pipeline_runs_nonnegative_counts
        CHECK (
            received_count >= 0 AND inserted_count >= 0
            AND updated_count >= 0 AND duplicate_count >= 0
            AND skipped_count >= 0 AND error_count >= 0
        ),

    -- Cho phép lượt bị gián đoạn còn mục tin chưa xử lý.
    CONSTRAINT chk_pipeline_runs_total
        CHECK (
            inserted_count::BIGINT + updated_count + duplicate_count
                + skipped_count + error_count <= received_count
        ),

    CONSTRAINT chk_pipeline_runs_result
        CHECK (
            (status <> 'SUCCESS' OR (
                error_count = 0 AND received_count =
                    inserted_count::BIGINT + updated_count + duplicate_count + skipped_count
            ))
            AND (status <> 'PARTIAL' OR
                (error_count > 0 AND error_count < received_count))
        )
);


-- ============================================================
-- 07. TABLE: requests
-- Kết quả kiểm chứng và cấu hình được sử dụng
-- ============================================================

CREATE TABLE IF NOT EXISTS requests (
    request_id VARCHAR(64) NOT NULL,
    mode VARCHAR(32) NOT NULL,
    verdict VARCHAR(32) NOT NULL,
    reason_code VARCHAR(64) NOT NULL,
    supporting_sources INTEGER NOT NULL DEFAULT 0,
    refuting_sources INTEGER NOT NULL DEFAULT 0,
    latency_ms NUMERIC(12,2) NOT NULL,
    corpus_version VARCHAR(100),
    retrieval_version VARCHAR(100),
    classifier_version VARCHAR(255),
    policy_version VARCHAR(50) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_requests
        PRIMARY KEY (request_id),

    CONSTRAINT chk_requests_required_text
        CHECK (
            request_id ~ '[^[:space:]]' AND mode ~ '[^[:space:]]'
            AND reason_code ~ '[^[:space:]]' AND policy_version ~ '[^[:space:]]'
        ),

    -- Backend đối chiếu reason_code và số nhóm nguồn theo policy_version.
    CONSTRAINT chk_requests_verdict
        CHECK (verdict IN (
            'SUPPORTED', 'REFUTED', 'INSUFFICIENT',
            'CONFLICTING', 'UNVERIFIED_INPUT', 'SYSTEM_ERROR'
        )),

    CONSTRAINT chk_requests_source_counts
        CHECK (supporting_sources >= 0 AND refuting_sources >= 0),

    CONSTRAINT chk_requests_latency_ms
        CHECK (latency_ms >= 0 AND latency_ms <> 'NaN'::NUMERIC)
);


-- ============================================================
-- 08. TABLE: evidence
-- Kết quả truy xuất và phân loại từng cặp yêu cầu và đoạn văn
-- ============================================================

CREATE TABLE IF NOT EXISTS evidence (
    request_id VARCHAR(64) NOT NULL,
    chunk_id BIGINT NOT NULL,
    retrieval_rank INTEGER NOT NULL,
    fts_rank INTEGER,
    vector_rank INTEGER,
    source_group_id VARCHAR(100),
    relation VARCHAR(20) NOT NULL,
    confidence DOUBLE PRECISION NOT NULL,

    CONSTRAINT pk_evidence
        PRIMARY KEY (request_id, chunk_id),

    CONSTRAINT fk_evidence_request_id
        FOREIGN KEY (request_id) REFERENCES requests (request_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_evidence_chunk_id
        FOREIGN KEY (chunk_id) REFERENCES chunks (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_evidence_request_rank
        UNIQUE (request_id, retrieval_rank),

    CONSTRAINT chk_evidence_ranks
        CHECK (
            retrieval_rank >= 1
            AND (fts_rank IS NULL OR fts_rank >= 1)
            AND (vector_rank IS NULL OR vector_rank >= 1)
            AND (fts_rank IS NOT NULL OR vector_rank IS NOT NULL)
        ),

    CONSTRAINT chk_evidence_relation
        CHECK (relation IN ('SUPPORT', 'REFUTE', 'NEUTRAL')),

    CONSTRAINT chk_evidence_confidence
        CHECK (confidence BETWEEN 0 AND 1)
);


-- ============================================================
-- 09. TABLE: feedback
-- Lịch sử phản hồi theo yêu cầu kiểm chứng
-- ============================================================

CREATE TABLE IF NOT EXISTS feedback (
    id BIGINT GENERATED ALWAYS AS IDENTITY,
    request_id VARCHAR(64) NOT NULL,
    rating VARCHAR(20) NOT NULL,
    consent BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_feedback
        PRIMARY KEY (id),

    CONSTRAINT fk_feedback_request_id
        FOREIGN KEY (request_id) REFERENCES requests (request_id)
        ON DELETE CASCADE,

    CONSTRAINT chk_feedback_rating
        CHECK (rating IN ('helpful', 'inaccurate'))
);


-- ============================================================
-- 10. INDEXES
-- Chỉ mục bổ sung cho truy xuất và thống kê
-- ============================================================

CREATE INDEX IF NOT EXISTS idx_articles_source_id
    ON articles (source_id);

CREATE INDEX IF NOT EXISTS idx_articles_published_at
    ON articles (published_at);

CREATE INDEX IF NOT EXISTS idx_articles_content_hash
    ON articles (content_hash);

CREATE INDEX IF NOT EXISTS idx_articles_source_group_id
    ON articles (source_group_id);

CREATE INDEX IF NOT EXISTS idx_chunks_search_vector
    ON chunks USING GIN (search_vector);

-- Đo Exact Search trước khi thử nghiệm HNSW theo mục 5.4.11.
-- CREATE INDEX IF NOT EXISTS idx_embeddings_hnsw
--     ON embeddings USING HNSW (embedding vector_cosine_ops);

CREATE INDEX IF NOT EXISTS idx_pipeline_runs_source_started
    ON pipeline_runs (source_id, started_at DESC);

CREATE INDEX IF NOT EXISTS idx_pipeline_runs_status_started
    ON pipeline_runs (status, started_at DESC);

CREATE INDEX IF NOT EXISTS idx_requests_created_at
    ON requests (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_requests_verdict_created
    ON requests (verdict, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_evidence_chunk_id
    ON evidence (chunk_id);

CREATE INDEX IF NOT EXISTS idx_feedback_request_created
    ON feedback (request_id, created_at DESC, id DESC);

CREATE INDEX IF NOT EXISTS idx_feedback_created_at
    ON feedback (created_at DESC);
