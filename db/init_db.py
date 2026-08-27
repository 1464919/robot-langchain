import pymysql
from utils.logger_handler import logger
from db.connection import get_cursor, _load_mysql_config


def init_database():
    cfg = _load_mysql_config()

    # Step 1: create database (connect without specifying db)
    conn = pymysql.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        charset=cfg.get("charset", "utf8mb4"),
        autocommit=True,
    )
    cur = conn.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{cfg['database']}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    cur.close()
    conn.close()
    logger.info(f"数据库 {cfg['database']} 已就绪")

    # Step 2: create tables
    with get_cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id VARCHAR(36) NOT NULL PRIMARY KEY,
                title VARCHAR(255) NOT NULL DEFAULT '新会话',
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                message_count INT NOT NULL DEFAULT 0,
                INDEX idx_updated_at (updated_at DESC)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        logger.info("sessions 表已就绪")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(36) NOT NULL,
                role VARCHAR(16) NOT NULL,
                content MEDIUMTEXT NOT NULL,
                tool_calls JSON NULL,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_session (session_id, created_at),
                CONSTRAINT fk_messages_session
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        logger.info("messages 表已就绪")
