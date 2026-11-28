import React from "react";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { list, str } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const RAIL = 70;
const DOT = 26;
const LINE = 3;

type Mark = { at: string; label: string };

const CENTER = 20 + 22 + DOT / 2;

const Row: React.FC<{ at: number; date?: string; label: string; color?: string; first: boolean; last: boolean }> = ({ at, date, label, color = DOCU.ink, first, last }) => (
  <Fade at={at} style={{ position: "relative", display: "flex", alignItems: "flex-start", padding: "20px 0" }}>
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
    <div style={{ width: RAIL, flex: "none", paddingTop: 22, display: "flex", justifyContent: "center" }}>
      <div style={{ width: DOT, height: DOT, boxSizing: "border-box", borderRadius: "50%", border: `${LINE}px solid ${DOCU.ink}`, background: DOCU.bg, position: "relative" }} />
    </div>
    <div style={{ flex: 1, minWidth: 0 }}>
      {date ? <div style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: 46, lineHeight: 1.2, color: DOCU.mute }}>{date}</div> : null}
      <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: 66, lineHeight: 1.2, color }}>{label}</div>
    </div>
  </Fade>
);

export const Timeline: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const marks: Mark[] = list(props.marks, 5).map((m) => {
    const o = m && typeof m === "object" ? (m as Record<string, unknown>) : { label: m };
    const at = str(o.at);
    return { at, label: str(o.label) || at };
  });
  const rows = [
    ...(str(props.start) ? [{ at: 0, label: str(props.start), color: DOCU.mute } as const] : []),
    ...marks.map((m, i) => ({ at: enterFor(`marks.${i}`, items, from, to), date: m.at && m.label !== m.at ? m.at : undefined, label: m.label })),
    ...(str(props.end) ? [{ at: 0, label: str(props.end), color: DOCU.mute } as const] : []),
  ];
  return (
    <Column props={props}>
      {rows.map((r, i) => (
        <Row key={`row-${i}`} first={i === 0} last={i === rows.length - 1} {...r} />
      ))}
    </Column>
  );
};
