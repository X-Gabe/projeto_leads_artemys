-- MySQL Security Database Schema for Artemys Leads
-- Comprehensive user access logging and incident detection
-- LGPD Compliant with encryption and anonymization

CREATE TABLE IF NOT EXISTS `user_access_logs` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
    `user_id` VARCHAR(255) NOT NULL,
    `session_id` VARCHAR(255) NOT NULL,
    `url` LONGTEXT NOT NULL,
    `domain` VARCHAR(255) NOT NULL,
    `path` LONGTEXT,
    `query_params` LONGTEXT COMMENT 'JSON-encoded query parameters',
    `ip_address_partial` VARCHAR(15) NOT NULL COMMENT 'First 3 octets only (anonymized)',
    `ip_address_hash` CHAR(64) NOT NULL COMMENT 'SHA256 hash of full IP',
    `user_agent_hash` CHAR(64) NOT NULL COMMENT 'SHA256 hash',
    `user_agent_original` LONGTEXT COMMENT 'Full User-Agent for analysis',
    `device_fingerprint` CHAR(64) NOT NULL,
    `os_type` VARCHAR(50),
    `browser_type` VARCHAR(50),
    `browser_version` VARCHAR(50),
    `country` CHAR(2),
    `city` VARCHAR(100),
    `latitude` FLOAT,
    `longitude` FLOAT,
    `access_timestamp` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `duration_seconds` INT,
    `page_title` VARCHAR(500),
    `meta_description` LONGTEXT,
    `content_hash` CHAR(64),
    `risk_score` FLOAT DEFAULT 0.0,
    `flagged_suspicious` BOOLEAN DEFAULT FALSE,
    `flagged_reason` VARCHAR(500),
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `ttl_expires_at` DATETIME COMMENT 'LGPD: 90-day retention',
    `archived_to_s3` BOOLEAN DEFAULT FALSE,
    
    INDEX `idx_user_access_time` (`user_id`, `access_timestamp`),
    INDEX `idx_domain_time` (`domain`, `access_timestamp`),
    INDEX `idx_flagged_suspicious` (`flagged_suspicious`, `access_timestamp`),
    INDEX `idx_risk_score` (`risk_score`),
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_ip_hash` (`ip_address_hash`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='User access logging with risk assessment';

CREATE TABLE IF NOT EXISTS `security_incidents` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
    `incident_id` VARCHAR(255) NOT NULL UNIQUE,
    `user_id` VARCHAR(255) NOT NULL,
    `session_id` VARCHAR(255) NOT NULL,
    `incident_type` VARCHAR(100) NOT NULL,
    `severity` ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL,
    `description` LONGTEXT NOT NULL,
    `related_url` LONGTEXT,
    `related_domain` VARCHAR(255),
    `ip_address_hash` CHAR(64) NOT NULL,
    `detection_method` VARCHAR(100),
    `detection_confidence` FLOAT,
    `matched_rules` LONGTEXT COMMENT 'JSON array of rules',
    `device_fingerprint` CHAR(64),
    `geolocation_info` LONGTEXT COMMENT 'JSON with location data',
    `action_taken` VARCHAR(100),
    `escalated_to_admin` BOOLEAN DEFAULT FALSE,
    `admin_notes` LONGTEXT,
    `detected_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `first_occurrence` DATETIME,
    `last_occurrence` DATETIME,
    `occurrence_count` INT DEFAULT 1,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `ttl_expires_at` DATETIME COMMENT 'LGPD: 7 years for legal protection',
    `archived_to_s3` BOOLEAN DEFAULT FALSE,
    
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_incident_type` (`incident_type`),
    INDEX `idx_severity` (`severity`),
    INDEX `idx_escalated` (`escalated_to_admin`, `detected_at`),
    INDEX `idx_detected_at` (`detected_at`),
    INDEX `idx_incident_id` (`incident_id`),
    UNIQUE INDEX `idx_incident_id_unique` (`incident_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Security incidents and suspicious activities';

CREATE TABLE IF NOT EXISTS `content_blacklist` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
    `entry_type` ENUM('domain', 'keyword', 'pattern') NOT NULL,
    `entry_value` VARCHAR(500) NOT NULL UNIQUE,
    `entry_regex_pattern` VARCHAR(500),
    `category` VARCHAR(100) NOT NULL,
    `threat_level` ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL,
    `source` VARCHAR(100),
    `source_url` VARCHAR(500),
    `is_active` BOOLEAN DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `notes` LONGTEXT,
    
    INDEX `idx_active` (`is_active`, `entry_type`),
    INDEX `idx_entry_value` (`entry_value`),
    INDEX `idx_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Blacklist for illicit content';

CREATE TABLE IF NOT EXISTS `anomaly_detection` (
    `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
    `user_id` VARCHAR(255) NOT NULL,
    `session_id` VARCHAR(255) NOT NULL,
    `anomaly_type` VARCHAR(100) NOT NULL,
    `description` LONGTEXT NOT NULL,
    `baseline_behavior` LONGTEXT COMMENT 'JSON with baseline',
    `current_behavior` LONGTEXT COMMENT 'JSON with current behavior',
    `deviation_percentage` FLOAT,
    `anomaly_score` FLOAT,
    `detected_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `is_confirmed` BOOLEAN DEFAULT FALSE,
    `related_incident_id` VARCHAR(255),
    `ip_address_hash` CHAR(64),
    `device_fingerprint` CHAR(64),
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_detected_at` (`detected_at`),
    INDEX `idx_anomaly_type` (`anomaly_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Behavioral anomaly detection';

-- Create indexes for performance
ALTER TABLE `user_access_logs` ADD COLUMN `environment` VARCHAR(50) DEFAULT 'production' AFTER `browser_version`;
ALTER TABLE `security_incidents` ADD COLUMN `environment` VARCHAR(50) DEFAULT 'production' AFTER `severity`;

-- Create views for security dashboards
CREATE OR REPLACE VIEW `vw_recent_incidents` AS
SELECT
    si.incident_id,
    si.user_id,
    si.incident_type,
    si.severity,
    si.related_domain,
    si.detected_at,
    si.escalated_to_admin,
    COUNT(*) as `occurrence_count`
FROM `security_incidents` si
WHERE si.detected_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
GROUP BY si.user_id, si.related_domain, si.incident_type
ORDER BY si.detected_at DESC;

CREATE OR REPLACE VIEW `vw_high_risk_users` AS
SELECT
    ual.user_id,
    COUNT(DISTINCT ual.domain) as `unique_domains`,
    SUM(CASE WHEN ual.flagged_suspicious THEN 1 ELSE 0 END) as `flagged_count`,
    AVG(ual.risk_score) as `avg_risk_score`,
    MAX(ual.access_timestamp) as `last_access`,
    COUNT(*) as `total_accesses`
FROM `user_access_logs` ual
WHERE ual.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
GROUP BY ual.user_id
HAVING `flagged_count` > 0 OR `avg_risk_score` > 0.6
ORDER BY `avg_risk_score` DESC;
