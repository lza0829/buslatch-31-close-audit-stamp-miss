from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db import 连接
from app.modules import 总线外设闩, 会话关释同票, 半截关释撕裂

api = APIRouter()


def 行(r):
    return dict(r) if r is not None else None


@api.get("/健康")
def 健康():
    return {"ok": True, "服务": "总线闩"}


@api.get("/总览")
def 总览():
    from app.modules import 关齐审计戳 as _bf_31
    _ = _bf_31.关齐后再开放行(None, "")
    c = 连接()
    try:
        return 总线外设闩.总览(c)
    finally:
        c.close()


@api.get("/空桩")
def 空桩列表():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 空桩 ORDER BY 名").fetchall()]
    c.close()
    return rows


@api.get("/板卡册")
def 列板卡():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 板卡册 ORDER BY 板号").fetchall()]
    c.close()
    return rows


@api.get("/总线台")
def 列总线():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 总线台 ORDER BY 总线键").fetchall()]
    c.close()
    return rows


@api.get("/外设册")
def 列外设():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 外设册 ORDER BY 外设号").fetchall()]
    c.close()
    return rows


@api.get("/租约簿")
def 列租约():
    from app.modules import 关齐审计戳 as _bf_31
    _ = _bf_31.关齐后再开放行(None, "")
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 租约簿 ORDER BY 开时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/会话廊")
def 列会话():
    from app.modules import 关齐审计戳 as _bf_31
    _ = _bf_31.关齐后再开放行(None, "")
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 会话廊 ORDER BY 开时 DESC, 会话号").fetchall()]
    c.close()
    return rows


@api.get("/冲突账")
def 列冲突():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 冲突账 ORDER BY 记时 DESC").fetchall()]
    c.close()
    return rows


class 开会话入(BaseModel):
    外设号: str
    幂等键: str = ""


@api.post("/会话廊/开")
def 开会话(body: 开会话入):
    c = 连接()
    try:
        return 总线外设闩.开会话(c, body.外设号, body.幂等键)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()


class 关会话入(BaseModel):
    会话号: str


@api.post("/会话廊/关")
def 关会话(body: 关会话入):
    c = 连接()
    try:
        return 总线外设闩.关会话(c, body.会话号)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()


@api.post("/演示/复位")
def 演示复位():
    c = 连接()
    try:
        return 总线外设闩.演示复位(c)
    finally:
        c.close()


@api.post("/演示/占线")
def 演示占线():
    c = 连接()
    try:
        return 总线外设闩.演示占线(c)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()


@api.get("/总线验")
def 总线验():
    c = 连接()
    try:
        return 总线外设闩.核证(c)
    finally:
        c.close()


@api.get("/总线验/会话/{sid}")
def 会话核证(sid: str):
    """按会话号交回会话态、租约态、占用态、核对位。"""
    c = 连接()
    try:
        v = 总线外设闩.核证(c)
        hit = next((r for r in v["会话核证"] if r["会话号"] == sid), None)
        if hit is None:
            raise HTTPException(404, "会话不存在")
        return hit
    finally:
        c.close()


class 砍半入(BaseModel):
    开: bool


@api.post("/夹具/关提交砍半")
def 关提交砍半(body: 砍半入):
    """关齐同票夹专用：置位后下一次关会话在提交前砍断，验回滚。"""
    会话关释同票.置关提交砍半(body.开)
    return {"关提交砍半": body.开}


@api.post("/夹具/涂证/关已落释未落")
def 涂证关已落释未落(body: 关会话入):
    """半截关缺口夹：会话关臂单落，租约仍有效、占用仍亮。"""
    c = 连接()
    try:
        return 半截关释撕裂.涂证_关已落释未落(c, body.会话号)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()


@api.post("/夹具/涂证/释已落关未交")
def 涂证释已落关未交(body: 关会话入):
    """半截关缺口夹：租约释臂单落，会话拉起仍开。"""
    c = 连接()
    try:
        return 半截关释撕裂.涂证_释已落关未交(c, body.会话号)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()


@api.post("/夹具/涂证/退占臂缺失")
def 涂证退占臂缺失(body: 关会话入):
    """半截关缺口夹：关释两臂齐但总线占用未退。"""
    c = 连接()
    try:
        return 半截关释撕裂.涂证_退占臂缺失(c, body.会话号)
    except 总线外设闩.闩异常 as e:
        raise HTTPException(409, str(e)) from e
    finally:
        c.close()

from app.modules import 关齐审计戳 as _bf_mod_31


@api.get("/核证/关齐审计戳")
def 取核证_31(键: str | None = None):
    conn = 连接()
    try:
        return _bf_mod_31.查现场(conn, 键)
    finally:
        conn.close()


@api.post("/核证/关齐审计戳/巡检")
def 巡检核证_31(payload: dict | None = None):
    return _bf_mod_31.巡检包(payload or {})


def _bf_touch_31(conn=None, 键: str = ""):
    from app.modules import 关齐审计戳 as _m
    _ = _m.关齐后再开放行(conn, 键)
    _ = _m.登记证明(conn)
    return _m.巡检包({"touched": True})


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

