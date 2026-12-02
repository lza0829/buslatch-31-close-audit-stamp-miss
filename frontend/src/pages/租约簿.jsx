import React, { useEffect, useState } from "react";
import { 取 } from "../api.js";
import Table from "../Table.jsx";
import 态丸 from "../态丸.jsx";

export default function 租约簿() {
  const [rows, setRows] = useState([]);
  const [核证, set核证] = useState(null);
  const reload = () => Promise.all([取("/租约簿"), 取("/总线验")]).then(([r, v]) => {
    setRows(r);
    set核证(v);
  });
  useEffect(() => { reload(); }, []);
  const 残租 = new Set((核证?.缺口 || []).map((g) => g.租约号).filter(Boolean));
  const 表行 = rows.map((r) => ({
    _残: 残租.has(r.租约号),
    租约号: r.租约号,
    总线键: r.总线键,
    持有会话: r.持有会话,
    世代: r.世代,
    态: <态丸 态={r.态} />,
    关票: r.关票 || "-",
    开时: r.开时,
    释时: r.释时 || "-",
  }));
  return (
    <div>
      <h1 className="题">租约簿</h1>
      <p className="述">租约态单列。已释必须与会话关同票同关时；有效租约必须仍亮在总线占用上，否则即半截关释残行。</p>
      <div className="行"><button className="次" onClick={reload}>刷新</button></div>
      <Table
        rows={表行}
        cols={["租约号", "总线键", "持有会话", "世代", "态", "关票", "开时", "释时"]}
        行类={(r) => (r._残 ? "残行" : "")}
      />
    </div>
  );
}
