"""B 组共享助手:对 A 组(db)和 bridge.py 的依赖统一收口在这一层。

平台当前为单机单用户模式,不再校验登录和角色。所有接口都以固定的
本机操作员身份执行;外部部署时请通过网络访问控制保护服务端口。

bridge.py 由 Wave 0 负责改造,本包模块一律惰性 import bridge,避免循环依赖。
"""
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from fastapi import Request

from .db import get_db

OPERATOR = {
    'id': 0,
    'username': 'operator',
    'display_name': '操作员',
    'role': 'admin',
    'must_change_password': False,
}


def data_root() -> Path:
    try:
        import bridge
        return Path(bridge.root)
    except Exception:
        return Path(os.environ.get('DATA_ROOT', '/data')).resolve()


def safe_dataset(dataset: str) -> Path:
    import bridge
    return bridge.safe_dataset(dataset)


def connect() -> sqlite3.Connection:
    db = get_db()
    db.row_factory = sqlite3.Row
    return db


@contextmanager
def db_session():
    """每次调用新建连接(线程安全),退出时提交并关闭。"""
    db = connect()
    try:
        yield db
        db.commit()
    finally:
        db.close()


def now_iso() -> str:
    return datetime.now().isoformat(timespec='seconds')


def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d')


def require(request: Request, *roles: str) -> dict:
    """单用户模式:不再登录或校验角色,始终返回本机操作员。"""
    return dict(OPERATOR)


def output_root() -> Path:
    return Path(os.environ.get('OUTPUT_ROOT', '/output')).resolve()
