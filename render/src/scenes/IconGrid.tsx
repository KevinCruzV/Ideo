import React from "react";
import { listRows } from "./coerce";
import { FIRST_ITEM_MAX } from "./coerce";
import { Rows } from "./Rows";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const IconGrid: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const cells = Array.isArray(props.cells) ? props.cells : [];
  const labels = listRows(cells.map((c) => (c && typeof c === "object" ? (c as Record<string, unknown>).label : c)));
  const rows = labels.length > 0 ? labels : ["…"];
  const ats = rows.map((_, i) => {
    const at = enterFor(`cells.${i}`, items, from, to);
    return i === 0 ? Math.min(FIRST_ITEM_MAX, at) : at;
  });
  return <Rows props={props} rows={rows} ats={ats} />;
};
