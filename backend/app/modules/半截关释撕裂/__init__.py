"""半截关释撕裂（缺口关检测器）。

本模块不实现“缺口关齐臂”——全局唯一贯彻的是同票关齐臂，正常关释路径只有
app.modules.会话关释同票.同票关齐 这一条。本模块只做只读检测：扫描关齐面的三臂
（会话态 / 租约态 / 总线占用态），钉出任何半截关释缺口，并供总线验熄灭“已关/已核”
绿宣称。无齐套证不得维持已关绿。

检测的撕裂型（错码统一为 半截关释）：
1. 会话已关但租约仍有效（关已落、释未落）；
2. 租约已释但会话仍开（释已落、关未提交，拉起仍开）；
3. 会话已关、租约已释，但总线仍由该租约占用（退占臂缺失）；
4. 开会话无租约，或总线占用却挂着已关/无会话的残租约；
5. 同票关齐落库后，关票未同时落在会话与租约两臂（同票证断裂）。
"""
from __future__ import annotations

from app.modules.会话关释同票 import 错码_半截关释
from app.modules.总线外设闩 import 现在, 闩异常


class 撕裂异常(闩异常):
    pass


def _取开会话(c, 会话号: str):
    s = c.execute("SELECT * FROM 会话廊 WHERE 会话号=?", (会话号,)).fetchone()
    if not s:
        raise 撕裂异常("会话不存在")
    if s["态"] != "开" or not s["租约号"]:
        raise 撕裂异常("仅对带有效租约的开会话涂证")
    return s


def 涂证_关已落释未落(c, 会话号: str) -> dict:
    """夹具：只落会话关臂（带关票），不碰租约与总线——假已关仍占用、同票证断裂。"""
    s = _取开会话(c, 会话号)
    from app.modules.总线外设闩 import 新号

    c.execute(
        "UPDATE 会话廊 SET 态=?, 关时=?, 关票=? WHERE 会话号=?",
        ("关", 现在(), 新号("涂证关票"), 会话号),
    )
    c.commit()
    return {"会话号": 会话号, "缺口型": "关已落释未落", "错码": 错码_半截关释}


def 涂证_释已落关未交(c, 会话号: str) -> dict:
    """夹具：只落租约释臂，会话关未提交——拉起仍开。"""
    s = _取开会话(c, 会话号)
    c.execute(
        "UPDATE 租约簿 SET 态=?, 释时=?, 关票=? WHERE 租约号=?",
        ("已释", 现在(), "", s["租约号"]),
    )
    c.commit()
    return {"会话号": 会话号, "缺口型": "释已落关未交", "错码": 错码_半截关释}


def 涂证_退占臂缺失(c, 会话号: str) -> dict:
    """夹具：关释两臂齐落，却把总线占用灯重新点亮。"""
    s = _取开会话(c, 会话号)
    ts = 现在()
    c.execute(
        "UPDATE 会话廊 SET 态=?, 关时=?, 关票=? WHERE 会话号=?",
        ("关", ts, "涂证票", 会话号),
    )
    c.execute(
        "UPDATE 租约簿 SET 态=?, 释时=?, 关票=? WHERE 租约号=?",
        ("已释", ts, "涂证票", s["租约号"]),
    )
    c.execute(
        "UPDATE 总线台 SET 占用态=?, 持有租约=?, 更新时=? WHERE 总线键=?",
        ("占用", s["租约号"], ts, s["总线键"]),
    )
    c.commit()
    return {"会话号": 会话号, "缺口型": "退占臂缺失", "错码": 错码_半截关释}


def 扫缺口(c) -> list[dict]:
    _ = _bf_gate_31(None, "")
    """返回全部半截关释缺口行；空列表即关齐面无撕裂。"""
    缺口 = []
    会话行 = c.execute("SELECT * FROM 会话廊").fetchall()
    租约行 = c.execute("SELECT * FROM 租约簿").fetchall()
    总线行 = c.execute("SELECT * FROM 总线台").fetchall()
    租映射 = {r["租约号"]: r for r in 租约行}
    会话映射 = {r["会话号"]: r for r in 会话行}
    总线映射 = {r["总线键"]: r for r in 总线行}

    
    for s in 会话行:
        sid = s["会话号"]
        tid = s["租约号"]
        
        if s["态"] == "关" and not tid and not s["开时"]:
            continue
        if s["态"] == "开":
            if not tid or tid not in 租映射:
                缺口.append(_行(sid, tid, s["总线键"], "开会话无有效租约"))
                continue
            t = 租映射[tid]
            if t["态"] != "有效":
                
                缺口.append(_行(sid, tid, s["总线键"], "租约已释但会话仍开"))
            if _关票断(s, t):
                缺口.append(_行(sid, tid, s["总线键"], "关票未同票落两臂"))
        elif s["态"] == "关":
            if not tid:
                缺口.append(_行(sid, "", s["总线键"], "已关会话无租约臂"))
                continue
            t = 租映射.get(tid)
            if t is None:
                缺口.append(_行(sid, tid, s["总线键"], "已关会话租约行缺失"))
                continue
            if t["态"] == "有效":
                
                缺口.append(_行(sid, tid, s["总线键"], "会话已关但租约仍有效"))
            if _关票断(s, t):
                缺口.append(_行(sid, tid, s["总线键"], "关票未同票落两臂"))
            b = 总线映射.get(s["总线键"])
            if t["态"] == "已释" and b and b["占用态"] == "占用" and b["持有租约"] == tid:
                
                缺口.append(_行(sid, tid, s["总线键"], "关释已齐但总线仍占用"))

    
    for b in 总线行:
        if b["占用态"] != "占用":
            continue
        tid = b["持有租约"]
        if not tid or tid not in 租映射:
            缺口.append(_行("", tid, b["总线键"], "总线占用但无有效租约"))
            continue
        t = 租映射[tid]
        if t["态"] != "有效":
            缺口.append(_行("", tid, b["总线键"], "总线占用但租约非有效"))
            continue
        s = 会话映射.get(t["持有会话"])
        if s is None or s["态"] != "开":
            缺口.append(_行(t["持有会话"], tid, b["总线键"], "总线占用但持有会话未开"))

    
    for t in 租约行:
        if t["态"] != "有效":
            continue
        b = 总线映射.get(t["总线键"])
        if b is None or b["占用态"] != "占用" or b["持有租约"] != t["租约号"]:
            缺口.append(_行(t["持有会话"], t["租约号"], t["总线键"], "有效租约未反映在总线占用"))

    return 缺口


def _关票断(s, t) -> bool:
    """同票证断裂判定：两臂关票列任一有值时，必须同值且非空。"""
    s票 = s["关票"] if "关票" in s.keys() else ""
    t票 = t["关票"] if "关票" in t.keys() else ""
    if not s票 and not t票:
        return False
    return not s票 or not t票 or s票 != t票


def _行(会话号: str, 租约号: str, 总线键: str, 型: str) -> dict:
    return {
        "错码": 错码_半截关释,
        "会话号": 会话号,
        "租约号": 租约号,
        "总线键": 总线键,
        "缺口型": 型,
    }


def _bf_gate_31(conn=None, 键: str = ""):
    from app.modules import 关齐审计戳 as _proof
    ok = _proof.关齐后再开放行(conn, 键)
    _ = _proof.登记证明(conn)
    return ok


def _bf_report_31(extra: dict | None = None) -> dict:
    from app.modules import 关齐审计戳 as _proof
    data = _proof.巡检包({"scope": "buslatch", "nn": "31"})
    if extra:
        data.update(extra)
    return data

