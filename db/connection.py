import os
import pymysql
from contextlib import contextmanager
from utils.path_tool import get_abs_path
import yaml
from utils.env_loader import load_project_env

load_project_env()


def _load_mysql_config() -> dict:
    config_path = get_abs_path("config/mysql.yml")
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.load(f, Loader=yaml.FullLoader)
    cfg["host"] = os.getenv("MYSQL_HOST", cfg["host"])
    cfg["port"] = int(os.getenv("MYSQL_PORT", cfg["port"]))
    cfg["user"] = os.getenv("MYSQL_USER", cfg["user"])
    cfg["password"] = os.getenv("MYSQL_PASSWORD", cfg["password"])
    cfg["database"] = os.getenv("MYSQL_DATABASE", cfg["database"])
    return cfg


def get_connection() -> pymysql.Connection:
    cfg = _load_mysql_config()
    return pymysql.connect(
        host=cfg["host"],
        port=cfg["port"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
        charset=cfg.get("charset", "utf8mb4"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


@contextmanager
def get_cursor():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
