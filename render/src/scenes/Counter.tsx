import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { BRAND_WIDE, fonts } from "../theme";
import { num, str, suffixOf } from "./coerce";
import { Column } from "./Column";
import { Fade } from "./Fade";
import { fitText } from "../text/fit";
import type { SceneProps } from "./registry";
import { BOX_W } from "./Stage";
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
  const size = fitText(widest, { maxWidth: BOX_W / BRAND_WIDE, maxLines: 1, max: 190, min: 60 }).size;
  const label = str(props.label);

  return (
    <Column props={props}>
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
        <Fade at={enterFor("label", items, from, to)} style={{ fontFamily: fonts.text, fontWeight: 500, fontSize: 42, lineHeight: 1.25, color: DOCU.mute, marginTop: 24 }}>
          {label}
        </Fade>
      ) : null}
    </Column>
  );
};
