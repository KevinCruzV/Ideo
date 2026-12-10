import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Grain } from "../docu/Grain";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";
import { clamp, coverBox, easeOut, reveal } from "./motion";

export const OBJECT_FRAME = { left: 60, top: 470, width: 960, height: 640 } as const;
const LINE = 5;
const TAG_W = layout.width - layout.safeRight - layout.safeLeft;

type Props = { image: string; cutout: string; size: [number, number]; caption: string; captionAt: number; duration: number };

export const ObjectMotion: React.FC<Props> = ({ image, cutout, size, caption, captionAt, duration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0, duration], [0, 1], clamp);
  const f = OBJECT_FRAME;
  const placed = coverBox(size, f);
  const appear = spring({ frame: frame - 2, fps, config: { damping: 20 } });
  const focus = interpolate(frame, [14, 36], [0, 1], { ...clamp, easing: easeOut });
  const back = interpolate(p, [0, 1], [1.02, 1.1]);
  const front = interpolate(p, [0, 1], [1.02, 1.3]) * interpolate(appear, [0, 1], [0.96, 1]);
  const lift = interpolate(p, [0, 1], [0, -60]);
  const border = reveal(frame, 4, 24);
  const perimeter = 2 * (f.width + f.height);
  const origin = `${f.left + f.width / 2 - placed.left}px ${f.top + f.height * 0.62 - placed.top}px`;
  const captionFit = caption ? fitText(caption, { maxWidth: TAG_W - 44, maxLines: 2, max: 46, min: 34 }) : null;
  const tag = reveal(frame, captionAt, 16) * 100;

  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <Img
        src={staticFile(image)}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.1 + p * 0.05})`, filter: "grayscale(1) brightness(.18) blur(18px)" }}
      />
      <div style={{ position: "absolute", left: f.left, top: f.top, width: f.width, height: f.height, overflow: "hidden", opacity: appear, boxShadow: "0 40px 90px rgba(0,0,0,.7)" }}>
        <Img
          src={staticFile(image)}
          style={{
            position: "absolute",
            left: placed.left - f.left,
            top: placed.top - f.top,
            width: placed.width,
            height: placed.height,
            transform: `scale(${back})`,
            transformOrigin: origin,
            filter: `grayscale(.7) contrast(1.05) brightness(${interpolate(focus, [0, 1], [0.8, 0.45])}) blur(${focus * 7}px)`,
          }}
        />
      </div>
      <svg width={layout.width} height={layout.height} style={{ position: "absolute", inset: 0 }}>
        <rect x={f.left} y={f.top} width={f.width} height={f.height} fill="none" stroke={DOCU.accent} strokeWidth={LINE} strokeDasharray={perimeter} strokeDashoffset={perimeter * (1 - border)} />
      </svg>
      <Img
        src={staticFile(cutout)}
        style={{
          position: "absolute",
          left: placed.left,
          top: placed.top + lift,
          width: placed.width,
          height: placed.height,
          transform: `scale(${front})`,
          transformOrigin: origin,
          filter: `grayscale(.7) contrast(1.12) brightness(.9) blur(${(1 - focus) * 5}px) drop-shadow(0 40px 50px rgba(0,0,0,${0.8 * focus}))`,
          opacity: appear,
        }}
      />
      {captionFit ? (
        <div style={{ position: "absolute", left: layout.safeLeft, top: f.top + f.height + 40, clipPath: `inset(0 ${100 - tag}% 0 0)` }}>
          <div style={{ background: DOCU.accent, color: DOCU.ink, fontFamily: fonts.text, fontWeight: 700, fontSize: captionFit.size, lineHeight: 1.15, padding: "12px 22px 14px" }}>
            {captionFit.lines.map((l, i) => (
              <div key={i}>{l}</div>
            ))}
          </div>
        </div>
      ) : null}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,.55) 100%)" }} />
      <Grain />
    </AbsoluteFill>
  );
};
