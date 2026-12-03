import React from "react";
import { useCurrentFrame } from "remotion";
import { DoubleRule, Paper, PAPER_INK, PAPER_MUTE, pushScale, RedCircle, Redacted } from "../docu/Paper";
import { fonts } from "../theme";
import { areaFor, FitBox } from "./FitBox";
import { areaTop, BOX_L, BOX_W, Stage } from "./Stage";

export const LEDGER_W = BOX_W - 20;
export const LEDGER_PAD = 60;
export const LEDGER_MAX = 210;
const DIGIT_EM = 0.78;
const SPACE_EM = 0.2476;
const SIGN_EM = 0.86;
const NARROW_EM = 0.3;
const LOWER_EM = 0.8;
const UPPER_EM = 0.95;
const WIDE_EM = 1.25;

const charEm = (c: string): number => {
  if (/\d/.test(c)) return DIGIT_EM;
  if (/\s/.test(c)) return SPACE_EM;
  if ("il.,:;'’|".includes(c)) return NARROW_EM;
  if ("mwMW%".includes(c)) return WIDE_EM;
  if (/\p{Lu}/u.test(c)) return UPPER_EM;
  if (/\p{Ll}/u.test(c)) return LOWER_EM;
  return SIGN_EM;
};

export const ledgerEm = (text: string): number => {
  let em = 0;
  for (const c of text) em += charEm(c);
  return em;
};

export const ledgerSize = (texts: string[]): number =>
  Math.max(48, Math.min(LEDGER_MAX, ...texts.map((t) => Math.floor(((LEDGER_W - 2 * LEDGER_PAD - FIELD_W - 70) * 0.94) / Math.max(1, ledgerEm(t))))));

export type LedgerLine = { label: string; value: string; widest: string; at: number };

export const FIELD_W = 200;

const Field: React.FC<{ name: string; children: React.ReactNode }> = ({ name, children }) => (
  <div style={{ display: "flex", alignItems: "baseline", gap: 24, padding: "18px 0", borderBottom: `2px dotted ${PAPER_MUTE}` }}>
    <div style={{ flex: "none", width: FIELD_W, fontFamily: fonts.type, fontWeight: 700, fontSize: 30, letterSpacing: 3, textTransform: "uppercase", color: PAPER_MUTE }}>{name}</div>
    <div style={{ minWidth: 0, flex: 1 }}>{children}</div>
  </div>
);

export const Ledger: React.FC<{ props: Record<string, unknown>; header: string; lines: LedgerLine[]; circled: number; circleAt: number; span?: number }> = ({
  props,
  header,
  lines,
  circled,
  circleAt,
  span = 120,
}) => {
  const frame = useCurrentFrame();
  const size = ledgerSize(lines.map((l) => l.widest));
  const area = areaFor(areaTop(props) + 40, BOX_L, BOX_W, 40);
  const date = typeof props.kicker === "string" ? props.kicker : "";
  return (
    <Stage>
      <FitBox area={area}>
        <div style={{ transform: `scale(${pushScale(frame, span)})` }}>
          <Paper width={LEDGER_W} padding={LEDGER_PAD}>
            <div style={{ display: "flex", justifyContent: "space-between", gap: 20, fontFamily: fonts.type, fontWeight: 700, fontSize: 32, letterSpacing: 2, textTransform: "uppercase", color: PAPER_INK }}>
              <span>{header || "Document"}</span>
              {date ? <span style={{ color: PAPER_MUTE }}>{date}</span> : null}
            </div>
            <DoubleRule />
            <Redacted widths={[86, 58]} height={20} />
            <div style={{ height: 18 }} />
            {lines.map((line, i) => (
              <div key={`line-${i}`} style={{ opacity: frame >= line.at ? 1 : 0 }}>
                {line.label ? (
                  <Field name="Objet">
                    <div style={{ fontFamily: fonts.type, fontWeight: 700, fontSize: 40, lineHeight: 1.2, color: PAPER_INK }}>{line.label}</div>
                  </Field>
                ) : null}
                <Field name="Montant">
                  <div style={{ position: "relative", display: "inline-block", padding: "4px 18px 8px 4px" }}>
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
                </Field>
              </div>
            ))}
            <div style={{ height: 28 }} />
            <Redacted widths={[72, 94, 40]} height={18} />
          </Paper>
        </div>
      </FitBox>
    </Stage>
  );
};

const CircleAround: React.FC<{ at: number }> = ({ at }) => (
  <div style={{ position: "absolute", left: -30, top: -16, right: -26, bottom: -12 }}>
    <RedCircle at={at} stroke={8} />
  </div>
);
