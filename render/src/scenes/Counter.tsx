import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { fonts } from "../theme";
import { num, str, suffixOf } from "./coerce";
import { areaFor, FitBox } from "./FitBox";
import { Ledger, ledgerEm } from "./Ledger";
import type { SceneProps } from "./registry";
import { areaTop, BOX_L, BOX_W, SAFE_W, Stage } from "./Stage";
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

export type CounterLook = "fiche" | "plein" | "encadre";

const LOOKS: CounterLook[] = ["fiche", "plein", "encadre"];

export const counterLook = (variant: unknown): CounterLook =>
  typeof variant === "number" && Number.isInteger(variant) ? LOOKS[((variant % 3) + 3) % 3] : "fiche";

const SHADOW = "0 4px 28px rgba(0,0,0,.75)";

const OnPhoto: React.FC<{ props: Record<string, unknown>; look: CounterLook; shown: string; widest: string; label: string; lineAt: number }> = ({
  props,
  look,
  shown,
  widest,
  label,
  lineAt,
}) => {
  const frame = useCurrentFrame();
  const area = areaFor(areaTop(props) + 40, BOX_L, BOX_W, 40);
  const { size } = counterLayout(widest);
  const line = interpolate(frame, [lineAt, lineAt + 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const value = (
    <div style={{ display: "grid", fontFamily: fonts.brand, fontWeight: 700, fontSize: Math.min(size, 260), lineHeight: 1.05, color: DOCU.ink, whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums", textShadow: SHADOW }}>
      <span style={{ gridArea: "1 / 1", visibility: "hidden" }}>{widest}</span>
      <span style={{ gridArea: "1 / 1", textAlign: "center" }}>{shown}</span>
    </div>
  );
  const caption = label ? (
    <div style={{ fontFamily: fonts.text, fontWeight: 600, fontSize: 54, lineHeight: 1.2, color: DOCU.ink, textAlign: "center", maxWidth: BOX_W - 80, textShadow: SHADOW }}>{label}</div>
  ) : null;
  return (
    <Stage>
      <FitBox area={area}>
        {look === "plein" ? (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 28 }}>
            {value}
            <div style={{ height: 12, width: `${Math.round(line * 100)}%`, minWidth: 0, alignSelf: "stretch", background: DOCU.accent, transformOrigin: "left" }} />
            {caption}
          </div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 34 }}>
            {caption}
            <div style={{ padding: "18px 44px 24px", background: "rgba(13,15,18,.82)", border: `8px solid ${DOCU.accent}`, opacity: 0.4 + 0.6 * line }}>{value}</div>
          </div>
        )}
      </FitBox>
    </Stage>
  );
};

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
  const look = counterLook(props.variant);
  if (look !== "fiche") {
    return <OnPhoto props={props} look={look} shown={shown} widest={widest} label={str(props.label)} lineAt={Math.min(duration - 14, runAt + runFor + 2)} />;
  }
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
