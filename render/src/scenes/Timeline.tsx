import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { list, str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RAIL = 84;
const DOT = 32;
export const DATE_SIZE = 56;
export const LABEL_SIZE = 86;
const LINE = 3;

type Mark = { at: string; label: string };

const PAD = 34;
const DOT_TOP = 30;
const CENTER = PAD + DOT_TOP + DOT / 2;

type RowData = { at: number; date?: string; label: string; color?: string };

const Row: React.FC<RowData & { first: boolean; last: boolean }> = ({ at, date, label, color = DOCU.ink, first, last }) => (
  <div style={{ position: "relative" }}>
    {first && last ? null : (
      <div
        style={{
          position: "absolute",
          left: RAIL / 2 - LINE / 2,
          width: LINE,
          top: first ? CENTER : 0,
          ...(last ? { height: CENTER } : { bottom: 0 }),
          background: "rgba(236,232,225,.35)",
        }}
      />
    )}
    <Fade at={at} style={{ position: "relative", display: "flex", alignItems: "flex-start", padding: `${PAD}px 0` }}>
      <div style={{ width: RAIL, flex: "none", paddingTop: DOT_TOP, display: "flex", justifyContent: "center" }}>
        <div style={{ width: DOT, height: DOT, boxSizing: "border-box", borderRadius: "50%", border: `${LINE}px solid ${DOCU.ink}`, background: DOCU.bg, position: "relative" }} />
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>
        {date ? <div style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: DATE_SIZE, lineHeight: 1.2, color: DOCU.mute }}>{date}</div> : null}
        <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: LABEL_SIZE, lineHeight: 1.2, color }}>{label}</div>
      </div>
    </Fade>
  </div>
);

export const timelineRows = (props: Record<string, unknown>, items: SceneProps["items"], from: number, to: number): RowData[] => {
  const marks: Mark[] = list(props.marks, 5).map((m) => {
    const o = m && typeof m === "object" ? (m as Record<string, unknown>) : { label: m };
    const at = str(o.at);
    return { at, label: str(o.label) || at };
  });
  const dates = new Set(marks.map((m) => m.at.trim()));
  const bound = (value: unknown): RowData[] => {
    const text = str(value).trim();
    return text && !dates.has(text) ? [{ at: 0, label: text, color: DOCU.mute }] : [];
  };
  return [
    ...bound(props.start),
    ...marks.map((m, i) => ({ at: enterFor(`marks.${i}`, items, from, to), date: m.at && m.label !== m.at ? m.at : undefined, label: m.label })),
    ...bound(props.end),
  ];
};

export const Timeline: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const rows = timelineRows(props, items, from, to);
  return (
    <Column props={props} valign="center">
      {rows.map((r, i) => (
        <Row key={`row-${i}`} first={i === 0} last={i === rows.length - 1} {...r} />
      ))}
    </Column>
  );
};
