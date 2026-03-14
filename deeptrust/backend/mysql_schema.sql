CREATE DATABASE IF NOT EXISTS deeptrust_db;
USE deeptrust_db;

CREATE TABLE IF NOT EXISTS media_scans (
    id VARCHAR(36) PRIMARY KEY,
    session_id VARCHAR(255),
    trust_score INT NOT NULL,
    risk_level VARCHAR(50) NOT NULL,
    files_analyzed JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS analysis_results (
    id VARCHAR(36) PRIMARY KEY,
    scan_id VARCHAR(36),
    media_type ENUM('image', 'video', 'audio') NOT NULL,
    file_name VARCHAR(255),
    verdict VARCHAR(50) NOT NULL,
    confidence DECIMAL(5, 2) NOT NULL,
    fake_probability DECIMAL(5, 4),
    model_used VARCHAR(100),
    anomalies JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scan_id) REFERENCES media_scans(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS strategies (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    trust_score INT,
    risk_level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
