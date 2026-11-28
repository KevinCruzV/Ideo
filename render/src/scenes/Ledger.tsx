import React from "react";
import { useCurrentFrame } from "remotion";
import { Folder, Paper, PAPER_INK, PAPER_MUTE, RedCircle } from "../docu/Paper";
import { fonts } from "../theme";
import { areaFor, FitBox } from "./FitBox";
import { areaTop, BOX_L, BOX_W, Stage } from "./Stage";

export const LEDGER_W = BOX_W - 20;
export const LEDGER_PAD = 60;
export const LEDGER_MAX = 210;
const DIGIT_EM = 0.78;
const SPACE_EM = 0.2476;
const SIGN_EM = 0.62;

export const ledgerEm = (text: string): number => {
  let em = 0;
  for (const c of text) em += /\d/.test(c) ? DIGIT_EM : /\s/.test(c) ? SPACE_EM : SIGN_EM;
  return em;
};

export const ledgerSize = (texts: string[]): number =>
  Math.max(48, Math.min(LEDGER_MAX, ...texts.map((t) => Math.floor(((LEDGER_W - 52 - 2 * LEDGER_PAD - 40) * 0.94) / Math.max(1, ledgerEm(t))))));

export type LedgerLine = { label: string; value: string; widest: string; at: number };

export const Ledger: React.FC<{ props: Record<string, unknown>; header: string; lines: LedgerLine[]; circled: number; circleAt: number }> = ({
  props,
  header,
  lines,
  circled,
  circleAt,
}) => {
  const frame = useCurrentFrame();
  const size = ledgerSize(lines.map((l) => l.widest));
  const area = areaFor(areaTop(props) + 40, BOX_L, BOX_W, 40);
  return (
    <Stage>
      <FitBox area={area}>
        <Folder>
        <Paper width={LEDGER_W - 52} padding={LEDGER_PAD} tilt={-1.4}>
          {header ? (
            <div
              style={{
                fontFamily: fonts.type,
                fontWeight: 700,
                fontSize: 34,
                letterSpacing: 2,
                textTransform: "uppercase",
                color: PAPER_MUTE,
                paddingBottom: 22,
                marginBottom: 30,
                borderBottom: `3px dashed ${PAPER_MUTE}`,
              }}
            >
              {header}
            </div>
          ) : null}
          {lines.map((line, i) => (
            <div key={`line-${i}`} style={{ opacity: frame >= line.at ? 1 : 0, marginTop: i === 0 ? 0 : 40 }}>
              {line.label ? (
                <div style={{ fontFamily: fonts.type, fontWeight: 700, fontSize: 44, lineHeight: 1.2, color: PAPER_INK, marginBottom: 10 }}>{line.label}</div>
              ) : null}
              <div style={{ position: "relative", display: "inline-block", padding: "6px 20px 10px 4px" }}>
                <div
                  style={{
                    fontFamily: fonts.brand,
                    fontWeight: 700,
                    fontSize: size,
                    lineHeight: 1.08,
                    color: PAPER_INK,
                    fontVariantNumeric: "tabular-nums",
                    whiteSpace: "nowrap",
                  }}
                >
                  {line.value}
                </div>
                {i === circled ? <CircleAround at={circleAt} /> : null}
              </div>
            </div>
          ))}
        </Paper>
        </Folder>
      </FitBox>
    </Stage>
  );
};

const CircleAround: React.FC<{ at: number }> = ({ at }) => (
  <div style={{ position: "absolute", left: -30, top: -16, right: -26, bottom: -12 }}>
    <RedCircle at={at} stroke={8} />
  </div>
);
