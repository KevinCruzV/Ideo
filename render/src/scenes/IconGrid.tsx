import React from "react";
import { listRows } from "./coerce";
import { Rows } from "./Rows";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";
import type { TimelineItem } from "../types";

export const FIRST_CELL_AT = -3;

export const cellAts = (count: number, items: TimelineItem[], from: number, to: number): number[] =>
  Array.from({ length: count }, (_, i) => {
    const at = enterFor(`cells.${i}`, items, from, to);
    return i === 0 ? Math.min(FIRST_CELL_AT, at) : at;
  });

export const IconGrid: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const cells = Array.isArray(props.cells) ? props.cells : [];
  const labels = listRows(cells.map((c) => (c && typeof c === "object" ? (c as Record<string, unknown>).label : c)), 9);
  const rows = labels.length > 0 ? labels : ["…"];
  return <Rows props={props} rows={rows} ats={cellAts(rows.length, items, from, to)} />;
};
