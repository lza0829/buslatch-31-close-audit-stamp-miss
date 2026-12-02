import React, { useCallback, useEffect, useState } from "react";
import { 取, 递 } from "../api.js";
import Table from "../Table.jsx";
import 态丸 from "../态丸.jsx";

export default function 会话廊() {
  const [rows, setRows] = useState([]);
  const [总线, set总线] = useState([]);
  const [核证, set核证] = useState(null);
  const [外设号, set外设号] = useState("外设闪存");
  const [err, setErr] = useState("");
  const [msg, setMsg] = useState("");

  const reload = useCallback(() => {
    setErr("");
    Promise.all([取("/会话廊"), 取("/总线台"), 取("/总线验")])
      .then(([s, b, v]) => {
        setRows(s);
        set总线(b);
        set核证(v);
      })
      .catch((e) => setErr(String(e.message || e)));
  }, []);
  useEffect(() => { reload(); }, [reload]);

  const 闪 = (m) => { setMsg(m); setTimeout(() => setMsg(""), 2500); };
  const 跑 = (p, body, 成) => 递(p, body).then(成).then(reload).catch((e) => { setErr(String(e.message || e)); reload(); });
  const 开 = () => 跑("/会话廊/开", { 外设号 }, () => 闪("开会话已占租约"));
  const 关 = (会话号) => 跑("/会话廊/关", { 会话号 }, () => 闪("同票关齐：会话关与租约释同笔落库"));

  const 占映射 = Object.fromEntries(总线.map((b) => [b.总线键, b]));
  const 核映射 = Object.fromEntries((核证?.会话核证 || []).map((v) => [v.会话号, v]));
  const 残会话 = new Set((核证?.缺口 || []).map((g) => g.会话号).filter(Boolean));

  const 表行 = rows.map((r) => {
    const b = 占映射[r.总线键];
    const v = 核映射[r.会话号];
    return {
      _残: 残会话.has(r.会话号),
      会话号: r.会话号,
      会话态: <态丸 态={r.态} />,
      占用态: b ? <态丸 态={b.占用态} /> : "-",
      租约号: r.租约号 || "-",
      关票: r.关票 || "-",
      核对位: v ? <span className={v.核对位 ? "通" : "断"}>{v.核对位 ? "齐" : "残"}</span> : "-",
      开时: r.开时,
      关时: r.关时,
    };
  });

  return (
    <div>
      <h1 className="题">会话廊</h1>
      <p className="述">
        关态与占用分列。关会话走同票关齐臂——关与释同笔，涂证后再读整拒，不得半截已关；
        无齐套证不得维持已关绿。
      </p>
      {err && <pre className="码">{err}</pre>}
      {msg && <p className="通">{msg}</p>}
      <div className="行">
        <input value={外设号} onChange={(e) => set外设号(e.target.value)} style={{ background: "#0d1b26", color: "#d8e8ef", border: "1px solid #1c3342", padding: "0.45rem 0.6rem" }} />
        <button className="主钮" onClick={开}>开会话</button>
        <button className="次" onClick={reload}>刷新</button>
      </div>

      <div className="夹具带">
        <h3>关齐同票夹 · 半截关缺口夹（仅演示/测试，涂证后再读收口）</h3>
        <div className="行">
          {rows.filter((r) => r.态 === "开").map((r) => (
            <React.Fragment key={r.会话号}>
              <button className="次" onClick={() => 关(r.会话号)}>同票关齐 {r.会话号}</button>
              <button className="次" title="关提交砍半：提交前抛错，必须回滚到开水位"
                onClick={() => 递("/夹具/关提交砍半", { 开: true })
                  .then(() => 递("/会话廊/关", { 会话号: r.会话号 }))
                  .catch(() => {})
                  .finally(() => 递("/夹具/关提交砍半", { 开: false }).then(reload))}>
                砍半后关 {r.会话号}
              </button>
              <button className="次" title="关已落释未落：假已关仍占用"
                onClick={() => 跑("/夹具/涂证/关已落释未落", { 会话号: r.会话号 }, () => 闪("已涂证：关已落释未落"))}>
                涂证·关已落 {r.会话号}
              </button>
              <button className="次" title="释已落关未交：拉起仍开"
                onClick={() => 跑("/夹具/涂证/释已落关未交", { 会话号: r.会话号 }, () => 闪("已涂证：释已落关未交"))}>
                涂证·释已落 {r.会话号}
              </button>
              <button className="次" title="关释两臂齐但退占臂缺失"
                onClick={() => 跑("/夹具/涂证/退占臂缺失", { 会话号: r.会话号 }, () => 闪("已涂证：退占臂缺失"))}>
                涂证·退占缺 {r.会话号}
              </button>
            </React.Fragment>
          ))}
          {!rows.some((r) => r.态 === "开") && <span className="空">无开会话可操作</span>}
        </div>
      </div>

      <Table
        rows={表行}
        cols={["会话号", "会话态", "占用态", "租约号", "关票", "核对位", "开时", "关时"]}
        行类={(r) => (r._残 ? "残行" : "")}
      />
    </div>
  );
}
