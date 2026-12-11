import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "../docu/Grain";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";
import { clamp, MOTION_TOP, reveal } from "./motion";

export const HEADLINE_FIT = { maxWidth: 760, maxLines: 3, max: 150, min: 64 };
const LEFT = 110;
const TOP = MOTION_TOP;
const BUILDING_H = 1300;
const LINE_GAP = [10, 22, 32];
const TAG_W = layout.width - layout.safeRight - layout.safeLeft;

type Props = { cutout: string; size: [number, number]; headline: string; caption: string; captionAt: number; duration: number };

export const HeadlineMotion: React.FC<Props> = ({ cutout, size, headline, caption, captionAt, duration }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, duration], [0, 1], clamp);
  const fit = fitText(headline.toUpperCase(), HEADLINE_FIT);
  const scale = BUILDING_H / size[1];
  const width = size[0] * scale;
  const sink = interpolate(p, [0, 1], [10, 50]);
  const grow = interpolate(p, [0, 1], [1.04, 1.1]);
  const drift = interpolate(p, [0, 1], [0, -25]);
  const flash = interpolate(frame, [0, 5], [0.9, 0], clamp);
  const captionFit = caption ? fitText(caption, { maxWidth: TAG_W - 44, maxLines: 2, max: 44, min: 32 }) : null;
  const tag = reveal(frame, Math.max(captionAt, LINE_GAP[LINE_GAP.length - 1] + 12), 14) * 100;
  const blockH = fit.lines.length * fit.size;

  return (
    <AbsoluteFill style={{ background: `linear-gradient(to bottom, #1c1f24 0%, ${DOCU.bg} 70%)`, overflow: "hidden" }}>
      {fit.lines.map((line, i) =>
        frame >= LINE_GAP[i] ? (
          <div
            key={i}
            style={{
              position: "absolute",
              left: LEFT,
              top: TOP + i * fit.size + drift,
              fontFamily: fonts.brand,
              fontWeight: 800,
              fontSize: fit.size,
              lineHeight: 1,
              whiteSpace: "nowrap",
              color: /\d/.test(line) ? DOCU.accent : DOCU.ink,
              transform: `scale(${interpolate(frame, [LINE_GAP[i], LINE_GAP[i] + 4], [1.08, 1], clamp)})`,
              transformOrigin: "0% 50%",
            }}
          >
            {line}
          </div>
        ) : null,
      )}
      <Img
        src={staticFile(cutout)}
        style={{
          position: "absolute",
          left: (layout.width - width) / 2,
          top: layout.height - BUILDING_H + 80 + sink,
          width,
          height: BUILDING_H,
          transform: `scale(${grow})`,
          transformOrigin: "50% 100%",
          filter: "grayscale(1) contrast(1.25) brightness(.78) drop-shadow(0 -20px 60px rgba(0,0,0,.6))",
        }}
      />
      {captionFit ? (
        <div style={{ position: "absolute", left: layout.safeLeft, top: TOP + blockH + 120 + drift, clipPath: `inset(0 ${100 - tag}% 0 0)` }}>
          <div style={{ background: DOCU.accent, color: DOCU.ink, fontFamily: fonts.text, fontWeight: 700, fontSize: captionFit.size, lineHeight: 1.15, padding: "10px 22px 12px" }}>
            {captionFit.lines.map((l, i) => (
              <div key={i}>{l}</div>
            ))}
          </div>
        </div>
      ) : null}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.55) 100%)" }} />
      <Grain />
    </AbsoluteFill>
  );
};
