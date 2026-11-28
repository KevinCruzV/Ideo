import React from "react";
import { fitText } from "../text/fit";
import { asRows, Rows } from "./Rows";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

export const commonFit = (texts: string[], maxWidth: number, maxLines: number, max: number, min: number, prefer = false) => {
  const fits = texts.map((t) => fitText(t, { maxWidth, maxLines, max, min, prefer }));
  const size = Math.min(...fits.map((f) => f.size));
  return texts.map((t) => fitText(t, { maxWidth, maxLines, max: size, min: Math.min(size, min), prefer }));
};

export const FactChips: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const chips = asRows(props.chips);
  const rows = chips.length > 0 ? chips : ["…"];
  return <Rows props={props} rows={rows} ats={rows.map((_, i) => enterFor(`chips.${i}`, items, from, to))} />;
};
