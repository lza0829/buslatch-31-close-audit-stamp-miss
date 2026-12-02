import React, { useEffect, useState } from "react";
import { 取 } from "../api.js";
import Table from "../Table.jsx";
import 态丸 from "../态丸.jsx";

export default function 总线验() {
  const [v, setV] = useState(null);
  const reload = () => 取("/总线验").then(setV);
  useEffect(() => { reload(); }, []);
  if (!v) return null;
  const 缺口行 = (v.缺口 || []).map((g) => ({
    错码: <span className="缺口列">{g.错码}</span>,
    缺口型: g.缺口型,
    会话号: g.会话号 || "-",
    租约号: g.租约号 || "-",
    总线键: g.总线键 || "-",
  }));
  const 会话行 = (v.会话核证 || []).map((s) => ({
    _残: !s.核对位,
    会话号: s.会话号,
    会话态: <态丸 态={s.会话态} />,
    租约态: <态丸 态={s.租约态} />,
    占用态: <态丸 态={s.占用态} />,
    关票: s.关票 || "-",
    核对位: <span className={s.核对位 ? "通" : "断"}>{s.核对位 ? "齐" : "残"}</span>,
  }));
  return (
    <div>
      <h1 className="题">总线验</h1>
      <p className="述">
        关齐核证核对位与半截关释错码同屏。涂证后禁假已关：无齐套证不得维持已关绿，整笔判红。
      </p>
      <div className="行"><button className="次" onClick={reload}>重新核证</button></div>
      <p className={v.核对位 ? "通" : "断"}>
        {v.核对位 ? "核对位通过" : "核对位失败（半截关释，已关绿熄灭）"}
      </p>
      {v.错码 && <p className="断">错码：{v.错码}</p>}
      <div className="格">
        <div className="格项"><b>{v.占用总线数}</b><span>占用总线数</span></div>
        <div className="格项"><b>{v.开会话数}</b><span>开会话数</span></div>
        <div className="格项"><b>{v.有效租约数}</b><span>有效租约数</span></div>
        <div className="格项"><b>{v.缺口?.length || 0}</b><span>半截缺口数</span></div>
      </div>

      <h2 className="题" style={{ fontSize: "1.05rem", marginTop: "1.2rem" }}>按会话核证（会话态 / 租约态 / 占用态 / 核对位）</h2>
      <Table
        rows={会话行}
        cols={["会话号", "会话态", "租约态", "占用态", "关票", "核对位"]}
        行类={(r) => (r._残 ? "残行" : "")}
      />

      <h2 className="题" style={{ fontSize: "1.05rem", marginTop: "1.2rem" }}>半截关释缺口册</h2>
      {缺口行.length
        ? <Table rows={缺口行} cols={["错码", "缺口型", "会话号", "租约号", "总线键"]} />
        : <p className="空">无缺口，完整关册两边齐</p>}
    </div>
  );
}
