import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { biggestIndex, list, num, str, strList } from "./coerce";
import { Column } from "./Column";
import { commonFit } from "./FactChips";
import { brandEm, COUNTER_FILL, formatCount } from "./Counter";
import type { SceneProps } from "./registry";
import { BLOCK_TOP, BOX_W, SAFE_L, SAFE_W, Stage } from "./Stage";
import { enterFor } from "./timing";
import { fitText, textWidth } from "../text/fit";

export const MIN_BAR = 22;

export const barHeights = (values: number[], maxH: number, minH = MIN_BAR): number[] => {
  const top = Math.max(0, ...values);
  return values.map((v) => (top > 0 ? Math.max(minH, (Math.max(0, v) / top) * maxH) : minH));
};

export const valueText = (value: number | null, unit: string): string => {
  if (value === null) return "";
  const places = Number.isInteger(value) ? 0 : Math.abs(value) < 10 ? 1 : 0;
  const n = formatCount(value, places);
  if (!unit) return n;
  return unit === "%" ? `${n} %` : `${n} ${unit}`;
};

export const COMPARE_MAX = 260;
export const COMPARE_LABEL = 54;
const FRAME_PAD = { top: 12, right: 34, bottom: 16, left: 22 };
const COMPARE_BORDER = 5;
const COMPARE_INSET = FRAME_PAD.left + COMPARE_BORDER;
const COMPARE_ROOM = SAFE_W - COMPARE_BORDER * 2 - FRAME_PAD.left - FRAME_PAD.right;

export const compareView = (values: unknown[]): { view: "compare" | "bars"; biggest: number } => ({
  view: values.length === 2 ? "compare" : "bars",
  biggest: values.length > 1 ? biggestIndex(values) : -1,
});

export const perRowLabels = (labels: string[]): boolean => labels.length === 2;

export const compareLayout = (texts: string[]): { size: number; left: number; width: number } => ({
  size: Math.max(40, Math.min(COMPARE_MAX, ...texts.map((t) => Math.floor((COMPARE_ROOM * COUNTER_FILL) / brandEm(t))))),
  left: SAFE_L,
  width: SAFE_W,
});

const GROW_FRAMES = 14;
const FRAME_GAP = 14;
const FRAME_W = 4;
const CHART_H = 520;

const grow = (frame: number, at: number): number => {
  const t = interpolate(frame, [at, at + GROW_FRAMES], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return 1 - Math.pow(1 - t, 3);
};

export const ShapeDiagram: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const raw = list(props.values, 8).map((v) => num(v));
  const values = raw.length > 0 ? raw.map((v) => Math.max(0, v ?? 0)) : [1];
  const unit = str(props.unit).slice(0, 8);
  const labels = strList(props.labels, 8);
  const n = values.length;
  const perBar = labels.length === n;
  const biggest = n > 1 ? biggestIndex(values) : -1;
  const slotW = Math.min(BOX_W / n, 330);
  const barW = Math.min(190, slotW * 0.62);
  const valueTexts = values.map((_, i) => valueText(raw[i] ?? null, unit));
  const valueSize = Math.min(
    56,
    ...valueTexts.map((t) => (t ? Math.floor(((slotW - 12) / Math.max(1, textWidth(t, 100))) * 100) : 56)),
  );
  const compare = compareView(values);
  const heights = barHeights(values, CHART_H);
  const labelFits = perBar ? commonFit(labels, slotW - 8, 3, 44, 28, true) : [];
  const shared = !perBar && labels.length > 0 ? fitText(labels.join(" · "), { maxWidth: BOX_W, maxLines: 2, max: 44, min: 30 }) : null;

  if (compare.view === "compare") {
    const texts = valueTexts.map((t) => t || "0");
    const { size, left, width } = compareLayout(texts);
    const perRow = perRowLabels(labels);
    return (
      <Stage>
        <div style={{ position: "absolute", left, top: BLOCK_TOP, width }}>
          {texts.map((text, i) => {
            const g = grow(frame, enterFor(`values.${i}`, items, from, to));
            const framed = i === compare.biggest;
            return (
              <div key={`row-${i}`} style={{ opacity: g }}>
                {i === 1 ? <div style={{ height: 2, background: "rgba(236,232,225,.22)", margin: "44px 0 40px" }} /> : null}
                {perRow && labels[i] ? (
                  <div style={{ paddingLeft: COMPARE_INSET, fontFamily: fonts.text, fontWeight: 500, fontSize: COMPARE_LABEL, lineHeight: 1.2, color: DOCU.mute, marginBottom: 14 }}>
                    {labels[i]}
                  </div>
                ) : null}
                <div
                  style={{
                    display: "inline-block",
                    boxSizing: "border-box",
                    border: `${COMPARE_BORDER}px solid ${framed ? DOCU.accent : "transparent"}`,
                    padding: `${FRAME_PAD.top}px ${FRAME_PAD.right}px ${FRAME_PAD.bottom}px ${FRAME_PAD.left}px`,
                    fontFamily: fonts.brand,
                    fontWeight: 700,
                    fontSize: size,
                    lineHeight: 1.1,
                    color: DOCU.ink,
                    fontVariantNumeric: "tabular-nums",
                    whiteSpace: "nowrap",
                  }}
                >
                  {text}
                </div>
              </div>
            );
          })}
          {!perRow && labels.length > 0 ? (
            <div style={{ marginTop: 28, paddingLeft: COMPARE_INSET, fontFamily: fonts.text, fontWeight: 500, fontSize: COMPARE_LABEL, lineHeight: 1.2, color: DOCU.mute }}>
              {labels.join(" · ")}
            </div>
          ) : null}
        </div>
      </Stage>
    );
  }

  return (
    <Column props={props}>
      <div style={{ width: slotW * n, paddingTop: FRAME_GAP + FRAME_W }}>
        <div style={{ display: "flex", alignItems: "flex-end", height: CHART_H + valueSize * 1.3 + 2 * (FRAME_GAP + FRAME_W) }}>
          {values.map((_, i) => {
            const at = enterFor(`values.${i}`, items, from, to);
            const g = grow(frame, at);
            const h = heights[i] * g;
            return (
              <div key={`bar-${i}`} style={{ width: slotW, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end" }}>
                {valueTexts[i] ? (
                  <div
                    style={{
                      fontFamily: fonts.text,
                      fontWeight: 700,
                      fontSize: valueSize,
                      lineHeight: 1.3,
                      color: DOCU.ink,
                      whiteSpace: "nowrap",
                      marginBottom: FRAME_GAP + FRAME_W + 8,
                      opacity: interpolate(frame - at, [4, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
                    }}
                  >
                    {valueTexts[i]}
                  </div>
                ) : null}
                <div style={{ position: "relative", width: barW, height: h, background: DOCU.ink }}>
                  {i === biggest ? (
                    <div
                      style={{
                        position: "absolute",
                        inset: -(FRAME_GAP + FRAME_W),
                        border: `${FRAME_W}px solid ${DOCU.accent}`,
                        opacity: g,
                      }}
                    />
                  ) : null}
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ height: 3, background: "rgba(236,232,225,.35)", marginTop: 2 * (FRAME_GAP + FRAME_W) }} />
        {perBar ? (
          <div style={{ display: "flex", marginTop: 22 }}>
            {labelFits.map((fit, i) => (
              <div key={`label-${i}`} style={{ width: slotW, textAlign: "center", fontFamily: fonts.text, fontWeight: 500, fontSize: fit.size, lineHeight: 1.2, color: DOCU.mute }}>
                {fit.lines.map((line, j) => (
                  <div key={j}>{line}</div>
                ))}
              </div>
            ))}
          </div>
        ) : shared ? (
          <div style={{ marginTop: 22, fontFamily: fonts.text, fontWeight: 500, fontSize: shared.size, lineHeight: 1.2, color: DOCU.mute }}>
            {shared.lines.map((line, j) => (
              <div key={j}>{line}</div>
            ))}
          </div>
        ) : null}
      </div>
    </Column>
  );
};
