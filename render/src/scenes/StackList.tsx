import React from "react";
import { asRows, Rows } from "./Rows";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const StackList: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const entries = asRows(props.items);
  const rows = entries.length > 0 ? entries : ["…"];
  return <Rows props={props} rows={rows} ats={rows.map((_, i) => enterFor(`items.${i}`, items, from, to))} />;
};
