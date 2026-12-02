import React from "react";

const 色表 = {
  开: "绿",
  关: "灰",
  占用: "红",
  空闲: "绿",
  有效: "红",
  已释: "灰",
};

export default function 态丸({ 态 }) {
  const 色 = 色表[态] || "灰";
  return <span className={`态丸 ${色}`}>{String(态 ?? "-")}</span>;
}
