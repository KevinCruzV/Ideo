import React from "react";
import { useCurrentFrame } from "remotion";
import { DoubleRule, Paper, PAPER_INK, PAPER_MUTE, pushScale, RedCircle } from "../docu/Paper";
import { fonts } from "../theme";
import { list, str } from "./coerce";
import { areaFor, FitBox } from "./FitBox";
import { LEDGER_PAD, LEDGER_W } from "./Ledger";
import type { SceneProps } from "./registry";
import { areaTop, BOX_L, BOX_W, Stage } from "./Stage";
import { enterFor } from "./timing";

export const DATE_SIZE = 56;
export const LABEL_SIZE = 52;
export const DATE_W = 240;
const HEADER = "Chronologie";

type Mark = { at: string; label: string };

type RowData = { at: number; date?: string; label: string; bound?: boolean };

export const timelineRows = (props: Record<string, unknown>, items: SceneProps["items"], from: number, to: number): RowData[] => {
  const marks: Mark[] = list(props.marks, 5).map((m) => {
    const o = m && typeof m === "object" ? (m as Record<string, unknown>) : { label: m };
    const at = str(o.at);
    return { at, label: str(o.label) || at };
  });
  const dates = new Set(marks.map((m) => m.at.trim()));
  const bound = (value: unknown): RowData[] => {
    const text = str(value).trim();
    return text && !dates.has(text) ? [{ at: 0, date: text, label: "", bound: true }] : [];
  };
  return [
    ...bound(props.start),
    ...marks.map((m, i) => ({ at: enterFor(`marks.${i}`, items, from, to), date: m.at && m.label !== m.at ? m.at : undefined, label: m.label })),
    ...bound(props.end),
  ];
};

export const circledRow = (rows: RowData[]): number => {
  let last = -1;
  rows.forEach((r, i) => {
    if (!r.bound && r.date) last = i;
  });
  return last;
};

const Row: React.FC<{ row: RowData; circled: boolean; first: boolean }> = ({ row, circled, first }) => {
  const frame = useCurrentFrame();
  const shown = frame >= row.at;
  const typed = { fontFamily: fonts.type, fontWeight: 700, lineHeight: 1.2 } as const;
  return (
    <div
      style={{
        display: "flex",
        alignItems: "baseline",
        gap: 28,
        padding: "22px 0",
        borderTop: first ? "none" : `2px dotted ${PAPER_MUTE}`,
        opacity: shown ? 1 : 0,
      }}
    >
      <div style={{ flex: "none", width: DATE_W }}>
        {row.date ? (
          <span style={{ position: "relative", display: "inline-block", padding: "4px 14px", margin: "-4px -14px" }}>
            <span style={{ ...typed, fontSize: DATE_SIZE, fontWeight: row.bound ? 400 : 700, color: row.bound ? PAPER_MUTE : PAPER_INK, whiteSpace: "nowrap" }}>{row.date}</span>
            {circled ? <RedCircle at={row.at + 4} stroke={6} /> : null}
          </span>
        ) : null}
      </div>
      <div style={{ ...typed, flex: 1, minWidth: 0, fontSize: LABEL_SIZE, color: PAPER_INK }}>{row.label}</div>
    </div>
  );
};

export const Timeline: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const rows = timelineRows(props, items, from, to);
  const circled = circledRow(rows);
  const area = areaFor(areaTop(props) + 40, BOX_L, BOX_W, 40);
  return (
    <Stage>
      <FitBox area={area}>
        <div style={{ transform: `scale(${pushScale(frame, to - from)})` }}>
          <Paper width={LEDGER_W} padding={LEDGER_PAD}>
            <div style={{ fontFamily: fonts.type, fontWeight: 700, fontSize: 32, letterSpacing: 2, textTransform: "uppercase", color: PAPER_INK }}>{HEADER}</div>
            <DoubleRule />
            {rows.map((r, i) => (
              <Row key={`row-${i}`} row={r} circled={i === circled} first={i === 0} />
            ))}
          </Paper>
        </div>
      </FitBox>
    </Stage>
  );
};
