import React, { useEffect, useState } from "react";
import { 取 } from "../api.js";
import Table from "../Table.jsx";
import 态丸 from "../态丸.jsx";

export default function 总线台() {
  const [rows, setRows] = useState([]);
  const [核证, set核证] = useState(null);
  const reload = () => Promise.all([取("/总线台"), 取("/总线验")]).then(([b, v]) => {
    setRows(b);
    set核证(v);
  });
  useEffect(() => { reload(); }, []);
  const 缺口线 = new Set((核证?.缺口 || []).map((g) => g.总线键).filter(Boolean));
  const 表行 = rows.map((r) => ({
    _残: 缺口线.has(r.总线键),
    总线键: r.总线键,
    板号: r.板号,
    总线名: r.总线名,
    协议: r.协议,
    占用态: <态丸 态={r.占用态} />,
    持有租约: r.持有租约 || "-",
    冻结: r.冻结,
    更新时: r.更新时,
  }));
  return (
    <div>
      <h1 className="题">总线台</h1>
      <p className="述">占用态单列。占用绿（红丸）必须能对上有效租约与开会话；关齐缺口所在线整行判红。</p>
      <div className="行"><button className="次" onClick={reload}>刷新</button></div>
      <Table
        rows={表行}
        cols={["总线键", "板号", "总线名", "协议", "占用态", "持有租约", "冻结", "更新时"]}
        行类={(r) => (r._残 ? "残行" : "")}
      />
    </div>
  );
}
