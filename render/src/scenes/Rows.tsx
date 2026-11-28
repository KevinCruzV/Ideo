import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { listRows, strList } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";

export const asRows = (value: unknown): string[] => listRows(Array.isArray(value) ? value : strList(value, 6));

export const RULE = "rgba(236,232,225,.22)";

export const Rows: React.FC<{
  props: Record<string, unknown>;
  rows: string[];
  ats: number[];
  colors?: string[];
  prefixes?: string[];
  head?: React.ReactNode;
}> = ({ props, rows, ats, colors, prefixes, head }) => (
  <Column props={props}>
    {head}
    {rows.map((row, i) => (
      <Fade
        key={`row-${i}`}
        at={ats[i] ?? 0}
        style={{
          fontFamily: fonts.text,
          fontWeight: 600,
          fontSize: 52,
          lineHeight: 1.2,
          color: colors?.[i] ?? DOCU.ink,
          padding: "22px 0",
          borderTop: i === 0 ? undefined : `1px solid ${RULE}`,
        }}
      >
        {prefixes?.[i] ? <span style={{ color: DOCU.mute, marginRight: 18 }}>{prefixes[i]}</span> : null}
        {row}
      </Fade>
    ))}
  </Column>
);
