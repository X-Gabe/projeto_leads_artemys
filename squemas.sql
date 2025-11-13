CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(190) NOT NULL UNIQUE,
  email VARCHAR(190),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE consents (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_username VARCHAR(190) NOT NULL,
  consent_marketing TINYINT(1) NOT NULL,
  source VARCHAR(50) DEFAULT 'hotspot',
  captured_at DATETIME NOT NULL,
  ip VARCHAR(45),
  user_agent VARCHAR(255),
  CONSTRAINT fk_consents_user FOREIGN KEY (user_username) REFERENCES users(username)
);

CREATE TABLE sessions (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  session_id VARCHAR(190) NOT NULL,
  user_username VARCHAR(190) NOT NULL,
  ip VARCHAR(45),
  mac VARCHAR(32),
  profile VARCHAR(100),
  ts_login DATETIME NOT NULL,
  ts_logout DATETIME,
  bytes_in BIGINT DEFAULT 0,
  bytes_out BIGINT DEFAULT 0,
  uptime_sec INT DEFAULT 0,
  CONSTRAINT uq_sessions UNIQUE (session_id),
  CONSTRAINT fk_sessions_user FOREIGN KEY (user_username) REFERENCES users(username)
);

CREATE INDEX idx_consents_captured_at ON consents (captured_at);
CREATE INDEX idx_sessions_login ON sessions (ts_login);
