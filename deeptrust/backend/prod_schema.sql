-- DeepTrust AI: Production-Ready Database Schema
-- Focuses on media provenance, manipulation signals, and trust assessments.

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Table for User Management (Reference)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- 2. Media Uploads: Tracking the lifecycle of the media
CREATE TABLE IF NOT EXISTS media_uploads (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    file_name VARCHAR(255) NOT NULL,
    file_type VARCHAR(100) NOT NULL, -- image/video/audio
    file_size BIGINT,
    file_hash VARCHAR(64), -- SHA-256 hash for integrity
    storage_path TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Authenticity Reports: High-level findings
CREATE TABLE IF NOT EXISTS authenticity_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    upload_id UUID REFERENCES media_uploads(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    trust_score INTEGER NOT NULL CHECK (trust_score >= 0 AND trust_score <= 100),
    risk_level VARCHAR(50) NOT NULL, -- Low, Medium, High, Critical
    summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 4. Manipulation Signals: Granular artifact detections
CREATE TABLE IF NOT EXISTS manipulation_signals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID REFERENCES authenticity_reports(id) ON DELETE CASCADE,
    signal_type VARCHAR(100) NOT NULL, -- e.g., 'GAN_ARTIFACT', 'TEMPORAL_FLICKER'
    severity NUMERIC(3, 2), -- 0.0 to 1.0
    description TEXT,
    confidence NUMERIC(5, 2),
    model_version VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. Provenance History: Metadata and encoding history
CREATE TABLE IF NOT EXISTS provenance_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    upload_id UUID REFERENCES media_uploads(id) ON DELETE CASCADE,
    exif_data JSONB,
    capture_device VARCHAR(255),
    compression_history TEXT[],
    encoding_signature VARCHAR(255),
    provenance_strength INTEGER CHECK (provenance_strength >= 0 AND provenance_strength <= 100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Risk Assessments: Detailed breakdown of the score factors
CREATE TABLE IF NOT EXISTS risk_assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    report_id UUID REFERENCES authenticity_reports(id) ON DELETE CASCADE,
    metadata_integrity_score INTEGER,
    artifact_detection_score INTEGER,
    temporal_consistency_score INTEGER,
    cross_modal_consistency_score INTEGER,
    overall_confidence NUMERIC(5, 2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Performance Indexes
CREATE INDEX IF NOT EXISTS idx_media_uploads_user_id ON media_uploads(user_id);
CREATE INDEX IF NOT EXISTS idx_authenticity_reports_user_id ON authenticity_reports(user_id);
CREATE INDEX IF NOT EXISTS idx_manipulation_signals_report_id ON manipulation_signals(report_id);
CREATE INDEX IF NOT EXISTS idx_risk_assessments_report_id ON risk_assessments(report_id);
