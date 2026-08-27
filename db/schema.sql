CREATE DATABASE IF NOT EXISTS agent_memory
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE agent_memory;

CREATE TABLE IF NOT EXISTS sessions (
    id            VARCHAR(36)   NOT NULL PRIMARY KEY,
    title         VARCHAR(255)  NOT NULL DEFAULT '新会话',
    created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    message_count INT           NOT NULL DEFAULT 0,
    INDEX idx_updated_at (updated_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS messages (
    id          BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
    session_id  VARCHAR(36)  NOT NULL,
    role        VARCHAR(16)  NOT NULL,
    content     MEDIUMTEXT   NOT NULL,
    tool_calls  JSON         NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session (session_id, created_at),
    CONSTRAINT fk_messages_session
        FOREIGN KEY (session_id) REFERENCES sessions(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
