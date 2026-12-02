"""关齐同票夹（正例册）。

只断言正常关释路径：同票关齐、完整关后再核、提交砍半回滚到开水位。
半截涂证负例在 test_半截关缺口夹.py 分册断言，禁止与本册混题。
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.会话关释同票 import 错码_半截关释


@pytest.fixture(autouse=True)
def _复位():
    with TestClient(app) as client:
        client.post("/演示/复位")
        client.post("/夹具/关提交砍半", json={"开": False})
        yield client
        client.post("/夹具/关提交砍半", json={"开": False})


def _开会话(client, 外设号="外设闪存"):
    r = client.post("/会话廊/开", json={"外设号": 外设号})
    assert r.status_code == 200
    return r.json()


def test_错码固定字面量():
    assert 错码_半截关释 == "半截关释"


def test_完整关后再核_两边齐可点验(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]

    r = client.post("/会话廊/关", json={"会话号": sid})
    assert r.status_code == 200
    body = r.json()
    assert body["态"] == "关"
    assert body["释租约"] == tid
    关票 = body["关票"]
    assert 关票  

    
    s = next(x for x in client.get("/会话廊").json() if x["会话号"] == sid)
    t = next(x for x in client.get("/租约簿").json() if x["租约号"] == tid)
    b = next(x for x in client.get("/总线台").json() if x["总线键"] == bus)
    assert s["态"] == "关" and s["关票"] == 关票
    assert t["态"] == "已释" and t["关票"] == 关票  
    assert s["关时"] == t["释时"]  
    assert b["占用态"] == "空闲" and b["持有租约"] == ""

    
    v = client.get(f"/总线验/会话/{sid}").json()
    assert v["会话态"] == "关"
    assert v["租约态"] == "已释"
    assert v["占用态"] == "空闲"
    assert v["核对位"] is True
    assert client.get("/总线验").json()["核对位"] is True


def test_关提交砍半_回滚到开水位(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]

    
    assert client.post("/夹具/关提交砍半", json={"开": True}).status_code == 200
    r = client.post("/会话廊/关", json={"会话号": sid})
    assert r.status_code == 409

    
    s = next(x for x in client.get("/会话廊").json() if x["会话号"] == sid)
    t = next(x for x in client.get("/租约簿").json() if x["租约号"] == tid)
    b = next(x for x in client.get("/总线台").json() if x["总线键"] == bus)
    assert s["态"] == "开", "砍半后会话必须仍是开水位"
    assert t["态"] == "有效", "砍半后租约必须仍有效"
    assert b["占用态"] == "占用" and b["持有租约"] == tid
    assert s["关票"] == "" and t["关票"] == ""

    
    v = client.get("/总线验").json()
    assert v["核对位"] is True
    assert v["错码"] == ""
    sv = client.get(f"/总线验/会话/{sid}").json()
    assert sv["核对位"] is True

    
    client.post("/夹具/关提交砍半", json={"开": False})
    assert client.post("/会话廊/关", json={"会话号": sid}).status_code == 200
    assert client.get("/总线验").json()["核对位"] is True


def test_关与开同窗失败闭(_复位):
    client = _复位
    
    assert client.post("/会话廊/关", json={"会话号": "会话-不存在"}).status_code == 409
    开 = _开会话(client)
    sid = 开["会话号"]
    
    assert client.post("/会话廊/关", json={"会话号": sid}).status_code == 200
    r2 = client.post("/会话廊/关", json={"会话号": sid})
    assert r2.status_code == 409
    v = client.get("/总线验").json()
    assert v["核对位"] is True


def test_正常关释瞬时空闲不判缺口(_复位):
    """关齐专打提交砍半，不是正常关释瞬时空闲那题：完整关后零缺口。"""
    client = _复位
    开 = _开会话(client)
    client.post("/会话廊/关", json={"会话号": 开["会话号"]})
    v = client.get("/总线验").json()
    assert v["核对位"] is True
    assert v["缺口"] == []
    assert v["错码"] == ""
