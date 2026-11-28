import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { BRAND_WIDE, fonts } from "../theme";
import { num, str, suffixOf } from "./coerce";
import { fitText } from "../text/fit";
import type { SceneProps } from "./registry";
import { BLOCK_TOP, SAFE_L, SAFE_W, Stage } from "./Stage";
import { enterFor } from "./timing";

const decimals = (n: number): number => {
  const s = String(n);
  const dot = s.indexOf(".");
  return dot < 0 ? 0 : Math.min(2, s.length - dot - 1);
};

export const formatCount = (value: number, places: number): string =>
  new Intl.NumberFormat("fr-FR", { minimumFractionDigits: places, maximumFractionDigits: places })
    .format(value)
    .replace(/[  ]/g, " ");

export const numberIn = (frame: number): number =>
  interpolate(frame, [-3, 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const COUNTER_MAX = 200;
export const RULE_W = 160;
export const RULE_H = 6;
export const RULE_GAP = 46;
export const LABEL_SIZE = 52;
export const LABEL_GAP = 40;

export const counterLayout = (widest: string): { size: number; width: number; left: number } => ({
  size: fitText(widest, { maxWidth: SAFE_W / BRAND_WIDE, maxLines: 1, max: COUNTER_MAX, min: 40 }).size,
  width: SAFE_W,
  left: SAFE_L,
});

export const Counter: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const end = num(props.to) ?? num(props.from) ?? 0;
  const start = num(props.from) ?? 0;
  const suffix = suffixOf(props.to) || suffixOf(props.from);
  const places = Math.max(decimals(start), decimals(end));
  const duration = Math.max(1, to - from);
  const runAt = enterFor("to", items, from, to);
  const runFor = Math.max(18, Math.min(60, Math.round((duration - runAt) * 0.5)));
  const progress = interpolate(frame - runAt, [0, runFor], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eased = 1 - Math.pow(1 - progress, 3);
  const factor = Math.pow(10, places);
  const value = Math.round((start + (end - start) * eased) * factor) / factor;
  const unit = str(props.unit).slice(0, 4);
  const tailText = unit || suffix;
  const shown = `${formatCount(value, places)}${tailText ? ` ${tailText}` : ""}`;
  const widest = `${formatCount(Math.abs(end) > Math.abs(start) ? end : start, places)}${tailText ? ` ${tailText}` : ""}`;
  const { size, width, left } = counterLayout(widest);
  const label = str(props.label);

  return (
    <Stage>
      <div style={{ position: "absolute", left, top: BLOCK_TOP, width, textAlign: "center", overflowWrap: "break-word" }}>
        <div
          style={{
            fontFamily: fonts.brand,
            fontWeight: 700,
            fontSize: size,
            lineHeight: 1.1,
            color: DOCU.ink,
            fontVariantNumeric: "tabular-nums",
            whiteSpace: "nowrap",
            opacity: numberIn(frame),
          }}
        >
          {shown}
        </div>
        {label ? (
          <>
            <div style={{ width: RULE_W, height: RULE_H, background: DOCU.accent, margin: `${RULE_GAP}px auto 0` }} />
            <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: LABEL_SIZE, lineHeight: 1.2, color: DOCU.ink, marginTop: LABEL_GAP }}>{label}</div>
          </>
        ) : null}
      </div>
    </Stage>
  );
};
