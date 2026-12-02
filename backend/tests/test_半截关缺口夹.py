"""半截关缺口夹（负例册）。

涂证后再读，按已拍关齐架构收口：三类残行（关已落释未落 / 释已落关未交 / 退占臂缺失）
都必须被钉为“半截关释”错码，熄灭已关宣称，且不污染正常关释路径。
正例完整关在 test_关齐同票夹.py 分册断言。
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


def _开会话(client, 外设号="外设闪存"):
    r = client.post("/会话廊/开", json={"外设号": 外设号})
    assert r.status_code == 200
    return r.json()


def _读三态(client, sid, tid, bus):
    s = next(x for x in client.get("/会话廊").json() if x["会话号"] == sid)
    t = next(x for x in client.get("/租约簿").json() if x["租约号"] == tid)
    b = next(x for x in client.get("/总线台").json() if x["总线键"] == bus)
    return s, t, b


def test_关已落释未落_假已关仍占用整笔判红(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]

    r = client.post("/夹具/涂证/关已落释未落", json={"会话号": sid})
    assert r.status_code == 200
    assert r.json()["错码"] == 错码_半截关释

    
    s, t, b = _读三态(client, sid, tid, bus)
    assert s["态"] == "关"
    assert t["态"] == "有效"
    assert b["占用态"] == "占用" and b["持有租约"] == tid

    v = client.get("/总线验").json()
    assert v["核对位"] is False, "假已关仍占用必须整笔判红"
    assert v["错码"] == 错码_半截关释
    assert any(g["缺口型"] == "会话已关但租约仍有效" for g in v["缺口"])
    sv = client.get(f"/总线验/会话/{sid}").json()
    assert sv["核对位"] is False
    assert sv["会话态"] == "关" and sv["租约态"] == "有效" and sv["占用态"] == "占用"
    assert all(g["错码"] == 错码_半截关释 for g in sv["缺口"])


def test_释已落关未交_拉起仍开(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]

    assert client.post("/夹具/涂证/释已落关未交", json={"会话号": sid}).status_code == 200
    s, t, b = _读三态(client, sid, tid, bus)
    assert s["态"] == "开", "关未提交，拉起仍开"
    assert t["态"] == "已释"
    
    v = client.get("/总线验").json()
    assert v["核对位"] is False
    assert v["错码"] == 错码_半截关释
    assert any(g["缺口型"] == "租约已释但会话仍开" for g in v["缺口"])
    sv = client.get(f"/总线验/会话/{sid}").json()
    assert sv["核对位"] is False


def test_退占臂缺失_关释齐但占用灯不灭(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]

    assert client.post("/夹具/涂证/退占臂缺失", json={"会话号": sid}).status_code == 200
    s, t, b = _读三态(client, sid, tid, bus)
    assert s["态"] == "关" and t["态"] == "已释"
    assert b["占用态"] == "占用", "退占臂缺失：占用灯仍亮"
    v = client.get("/总线验").json()
    assert v["核对位"] is False
    assert v["错码"] == 错码_半截关释
    assert any(g["缺口型"] == "关释已齐但总线仍占用" for g in v["缺口"])


def test_关票未同票落两臂_同票证断裂判红(_复位):
    client = _复位
    开 = _开会话(client)
    sid, tid, bus = 开["会话号"], 开["租约号"], 开["总线键"]
    
    client.post("/夹具/涂证/关已落释未落", json={"会话号": sid})
    v = client.get("/总线验").json()
    assert v["核对位"] is False
    assert any(g["缺口型"] == "关票未同票落两臂" for g in v["缺口"])


def test_涂证残行不阻断他线完整关释(_复位):
    client = _复位
    
    残 = _开会话(client, "外设闪存")
    client.post("/夹具/涂证/关已落释未落", json={"会话号": 残["会话号"]})
    
    好 = _开会话(client, "外设传感")
    r = client.post("/会话廊/关", json={"会话号": 好["会话号"]})
    assert r.status_code == 200
    sv = client.get(f"/总线验/会话/{好['会话号']}").json()
    assert sv["核对位"] is True
    
    assert client.get("/总线验").json()["核对位"] is False


def test_涂证夹具拒绝对已关会话二次涂证(_复位):
    client = _复位
    开 = _开会话(client)
    sid = 开["会话号"]
    client.post("/会话廊/关", json={"会话号": sid})
    r = client.post("/夹具/涂证/关已落释未落", json={"会话号": sid})
    assert r.status_code == 409
