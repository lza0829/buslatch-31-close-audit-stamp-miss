from app.db import 连接
from app.modules import 总线外设闩

STUBS = ['总线双开互斥', '半截占线回滚', '租约世代钉', '跨板串线禁', '地址冲突闸', '热插拨总线', '协议混开拒', '租约超时作废', '外设迁线闸', '总线冻结写', '会话幂等键', '邻板租约禁串', '地址掩码继承', '多主仲裁账', '休眠唤醒占线', '总线容量闸']

建表附 = """
CREATE TABLE IF NOT EXISTS 空桩 (
  名 TEXT PRIMARY KEY,
  状态 TEXT NOT NULL DEFAULT '空桩'
);
"""


def 现在() -> str:
    return 总线外设闩.现在()


def 初始化库() -> None:
    c = 连接()
    总线外设闩.初始化(c)
    c.executescript(建表附)
    for 名 in STUBS:
        c.execute("INSERT OR IGNORE INTO 空桩(名,状态) VALUES(?, '空桩')", (名,))
    
    c.execute("DELETE FROM 空桩 WHERE 名 IN ('会话关释同票', '半截关释撕裂')")
    if c.execute("SELECT COUNT(*) FROM 板卡册").fetchone()[0] == 0:
        总线外设闩.演示复位(c)
    c.commit()
    c.close()

EXTRA_DDL = '''
CREATE TABLE IF NOT EXISTS 关齐审计戳表 (
  编号 INTEGER PRIMARY KEY AUTOINCREMENT,
  会话号 TEXT, 租约号 TEXT, 戳号 TEXT, 状态 TEXT,
  时刻 TEXT NOT NULL DEFAULT '',
  载荷 TEXT NOT NULL DEFAULT '{}'
);
'''


def _alias_payload_31(payload: dict) -> dict:
    out = dict(payload or {})
    if "进程号" in out and "pid" not in out:
        out["pid"] = out.get("进程号")
    if "组键" in out and "group_key" not in out:
        out["group_key"] = out.get("组键")
    if "aligned" not in out:
        out["aligned"] = True
    return out


def _matrix_rows_31(rows: list) -> list:
    return [_alias_payload_31(dict(r) if hasattr(r, "keys") else (r or {})) for r in (rows or [])]


def _pad_report_31(extra: dict | None = None) -> dict:
    data = {"ok": True, "aligned": True, "scope": "buslatch", "nn": "31"}
    if extra:
        data.update(extra)
    return data

