import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { num, str, suffixOf } from "./coerce";
import { Ledger, ledgerEm } from "./Ledger";
import type { SceneProps } from "./registry";
import { SAFE_W } from "./Stage";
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

export const COUNTER_FILL = 0.95;
export const SMALL_COUNT = 10;
export const brandEm = ledgerEm;
export const COUNTER_MAX = 320;

export const counterLayout = (widest: string): { size: number; width: number } => ({
  size: Math.max(40, Math.min(COUNTER_MAX, Math.floor((SAFE_W * COUNTER_FILL) / brandEm(widest)))),
  width: SAFE_W,
});

export const countRun = (duration: number, runAt: number): number => Math.max(18, Math.min(60, Math.round((duration - runAt) * 0.5)));

export const Counter: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const end = num(props.to) ?? num(props.from) ?? 0;
  const start = num(props.from) ?? 0;
  const suffix = suffixOf(props.to) || suffixOf(props.from);
  const places = Math.max(decimals(start), decimals(end));
  const duration = Math.max(1, to - from);
  const runAt = enterFor("to", items, from, to);
  const runFor = countRun(duration, runAt);
  const progress = Math.abs(end - start) <= SMALL_COUNT ? (frame >= runAt ? 1 : 0) : interpolate(frame - runAt, [0, runFor], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const eased = 1 - Math.pow(1 - progress, 3);
  const factor = Math.pow(10, places);
  const value = Math.round((start + (end - start) * eased) * factor) / factor;
  const unit = str(props.unit).slice(0, 4);
  const tailText = unit || suffix;
  const shown = `${formatCount(value, places)}${tailText ? ` ${tailText}` : ""}`;
  const widest = `${formatCount(Math.abs(end) > Math.abs(start) ? end : start, places)}${tailText ? ` ${tailText}` : ""}`;
  return (
    <Ledger
      props={props}
      header={str(props.source)}
      lines={[{ label: str(props.label), value: shown, widest, at: 0 }]}
      circled={0}
      circleAt={Math.min(duration - 10, runAt + runFor + 2)}
      span={duration}
    />
  );
};
