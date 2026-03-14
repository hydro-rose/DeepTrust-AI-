-- DeepTrust AI: Multimodal Deepfake Detection Database Schema
-- Use the Supabase SQL Editor to run this script.

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table for User Management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);

-- Table for high-level scan summaries
CREATE TABLE media_scans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    session_id VARCHAR(255),
    trust_score INTEGER NOT NULL CHECK (trust_score >= 0 AND trust_score <= 100),
    risk_level VARCHAR(50) NOT NULL,
    files_analyzed JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Table for granular analysis results per media file
CREATE TABLE analysis_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scan_id UUID REFERENCES media_scans(id) ON DELETE CASCADE,
    media_type VARCHAR(50) NOT NULL CHECK (media_type IN ('image', 'video', 'audio')),
    file_name VARCHAR(255),
    verdict VARCHAR(50) NOT NULL,
    confidence NUMERIC(5, 2) NOT NULL,
    fake_probability NUMERIC(5, 4),
    model_used VARCHAR(100),
    anomalies JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Performance Indexes
CREATE INDEX idx_media_scans_user_id ON media_scans(user_id);
CREATE INDEX idx_analysis_results_scan_id ON analysis_results(scan_id);
CREATE INDEX idx_media_scans_created_at ON media_scans(created_at DESC);
