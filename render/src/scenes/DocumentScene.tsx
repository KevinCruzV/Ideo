import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Grain } from "../docu/Grain";
import { DOCU } from "../docu/tokens";
import { clamp, docKeyTop, DOC_ROW, easeOut } from "../motion/motion";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";
import { str } from "./coerce";
import type { SceneProps } from "./registry";
import { enterFor } from "./timing";

const PAGE_W = 860;
const PAGE_H = 1180;
const PAGE_LEFT = (layout.width - PAGE_W) / 2;
const PAGE_TOP = 330;
const PAD = 80;
const PAPER = "#e6e1d6";
const INK = "#1b1c1f";
const ROWS = [0.92, 0.78, 0.86, 0.4, 0.95, 0.7, 0.88, 0.55, 0, 0.9, 0.62, 0.83, 0.74, 0.5, 0.93];
const REDACTED = new Set([1, 4, 10, 13]);
const KEY_ROW = 8;
const DIVE = 1.25;
export const DOC_TITLE_FIT = { maxWidth: PAGE_W - 2 * PAD, maxLines: 2, max: 34, min: 26 };
export const DOC_LINE_FIT = { maxWidth: PAGE_W - 2 * PAD, maxLines: 2, max: 46, min: 28 };
export const DOC_STAMP_FIT = { maxWidth: 520, maxLines: 1, max: 58, min: 36 };

export const DocumentScene: React.FC<SceneProps> = ({ props, items, from, to }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const title = str(props.title);
  const line = str(props.line);
  const stamp = str(props.stamp);
  const titleFit = fitText(title.toUpperCase(), DOC_TITLE_FIT);
  const lineFit = fitText(line, DOC_LINE_FIT);
  const lineAt = Math.max(24, enterFor("line", items, from, to));
  const stampAt = Math.max(lineAt + 24, enterFor("stamp", items, from, to));
  const keyTop = docKeyTop(KEY_ROW);
  const keyH = Math.max(DOC_ROW, lineFit.lines.length * lineFit.size * 1.35 + 12);

  const enter = spring({ frame, fps, config: { damping: 22, mass: 1.2 } });
  const dive = interpolate(frame, [lineAt - 30, lineAt + 6], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const tiltX = interpolate(enter, [0, 1], [42, 24]) * (1 - dive);
  const tiltZ = interpolate(dive, [0, 1], [-6, -1.5]);
  const scale = interpolate(dive, [0, 1], [0.82, DIVE]);
  const ty = interpolate(enter, [0, 1], [500, 60]) * (1 - dive) - 40 * dive + interpolate(frame, [0, lineAt], [0, -60], clamp) * (1 - dive);
  const mark = interpolate(frame, [lineAt, lineAt + 18], [0, 100], { ...clamp, easing: easeOut });
  const dim = interpolate(frame, [lineAt - 6, lineAt + 14], [0, 0.62], clamp);
  const stampIn = spring({ frame: frame - stampAt, fps, config: { damping: 11, stiffness: 180 } });
  const stampFit = stamp ? fitText(stamp.toUpperCase(), DOC_STAMP_FIT) : null;
  const rowTop = (i: number) => docKeyTop(i) + (i > KEY_ROW ? keyH - DOC_ROW : 0);

  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, rgba(201,140,80,.16) 0%, transparent 55%)" }} />
      <div
        style={{
          position: "absolute",
          left: PAGE_LEFT,
          top: PAGE_TOP,
          width: PAGE_W,
          height: PAGE_H,
          background: PAPER,
          transform: `translateY(${ty}px) rotate(${tiltZ}deg) scale(${scale}, ${scale * Math.cos((tiltX * Math.PI) / 180)})`,
          transformOrigin: `28% ${((keyTop + keyH / 2) / PAGE_H) * 100}%`,
          boxShadow: "0 60px 120px rgba(0,0,0,.8)",
          fontFamily: fonts.type,
          color: INK,
        }}
      >
        <div style={{ position: "absolute", left: PAD, top: 90, width: PAGE_W - 2 * PAD, fontSize: titleFit.size, fontWeight: 700, lineHeight: 1.25, letterSpacing: 1.5 }}>
          {titleFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
        <div style={{ position: "absolute", left: PAD, right: PAD, top: docKeyTop(0) - 36, height: 2, background: INK, opacity: 0.5 }} />
        {ROWS.map((w, i) =>
          i === KEY_ROW ? null : (
            <div
              key={i}
              style={{
                position: "absolute",
                left: PAD,
                top: rowTop(i) + (REDACTED.has(i) ? 14 : 21),
                height: REDACTED.has(i) ? 26 : 12,
                width: (PAGE_W - 2 * PAD) * w,
                background: REDACTED.has(i) ? INK : "rgba(27,28,31,.22)",
              }}
            />
          ),
        )}
        <div style={{ position: "absolute", left: PAD - 10, top: keyTop + 6, height: keyH - 12, width: `calc(${(mark / 100) * (PAGE_W - 2 * PAD)}px + 20px)`, background: DOCU.accent, opacity: 0.9 }} />
        <div style={{ position: "absolute", left: PAD, top: keyTop + 6, fontSize: lineFit.size, lineHeight: 1.35, color: mark > 50 ? DOCU.ink : INK }}>
          {lineFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `rgba(13,15,18,${dim})`,
            clipPath: `polygon(0 0, 100% 0, 100% ${keyTop}px, 0 ${keyTop}px, 0 ${keyTop + keyH}px, 100% ${keyTop + keyH}px, 100% 100%, 0 100%)`,
          }}
        />
        {stampFit ? (
          <div
            style={{
              position: "absolute",
              right: 120,
              top: keyTop + keyH + 40,
              border: `9px solid ${DOCU.accent}`,
              background: "rgba(236,232,225,.94)",
              boxShadow: "0 12px 30px rgba(0,0,0,.45)",
              color: DOCU.accent,
              fontFamily: fonts.brand,
              fontWeight: 800,
              fontSize: stampFit.size,
              padding: "10px 26px",
              whiteSpace: "nowrap",
              transform: `rotate(-9deg) scale(${interpolate(stampIn, [0, 1], [2.2, 1])})`,
              opacity: interpolate(stampIn, [0, 0.2], [0, 1], clamp),
            }}
          >
            {stampFit.lines[0]}
          </div>
        ) : null}
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,.7) 100%)" }} />
      <Grain />
    </AbsoluteFill>
  );
};
