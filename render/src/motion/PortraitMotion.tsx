import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Grain } from "../docu/Grain";
import { DOCU } from "../docu/tokens";
import { fitText } from "../text/fit";
import { fonts, layout } from "../theme";
import { clamp, drawLeft, MOTION_TOP, reveal, ringLength } from "./motion";

const SUBJECT_W = 820;
const SUBJECT_MAX_H = 1500;
const TAG_TOP = MOTION_TOP;
const FACE_Y = 900;
const FACE_W = 280;
const MAX_W = 1100;
const TAG_LEFT = layout.safeLeft;
const TAG_W = layout.width - layout.safeRight - layout.safeLeft;
const YEAR_MIN_TOP = 560;
export const PORTRAIT_FILTER = "grayscale(.65) contrast(1.08) brightness(.88)";
export const YEAR_FIT = { maxWidth: 900, maxLines: 1, max: 300, min: 120 };

type Props = {
  photo: string;
  cutout: string;
  size: [number, number];
  face: number[] | null;
  name: string;
  role: string;
  year: string;
  photoAt: number;
  nameAt: number;
  roleAt: number;
  duration: number;
};

export const subjectBox = (size: [number, number], face: number[] | null = null) => {
  if (face) {
    const fx = face[0] + face[2] / 2;
    const fy = face[1] + face[3] / 2;
    const ratio = size[1] / size[0];
    const width = Math.min(MAX_W, Math.max(FACE_W / face[2], SUBJECT_W * 0.7));
    const height = width * ratio;
    return { left: layout.safeCenterX - fx * width, top: FACE_Y - fy * height, width, height };
  }
  const scale = Math.min(SUBJECT_W / size[0], SUBJECT_MAX_H / size[1]);
  const width = size[0] * scale;
  const height = size[1] * scale;
  return { left: (layout.width - width) / 2 + 20, top: layout.height - height + 40, width, height };
};

export const PortraitMotion: React.FC<Props> = ({ photo, cutout, size, face, name, role, year, photoAt, nameAt, roleAt, duration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0, duration], [0, 1], clamp);
  const box = subjectBox(size, face);

  const camera = interpolate(p, [0, 1], [1, 1.06]);
  const enter = spring({ frame: frame - photoAt, fps, config: { damping: 16, mass: 1.1 } });
  const dy = interpolate(enter, [0, 1], [240, 0]) + interpolate(p, [0, 1], [10, -30]);
  const dx = interpolate(p, [0, 1], [-20, 25]);
  const grow = interpolate(enter, [0, 1], [1.08, 1]);
  const yearIn = spring({ frame: frame - photoAt + 4, fps, config: { damping: 22 } });

  const nameFit = fitText(name.toUpperCase(), { maxWidth: TAG_W - 52, maxLines: 2, max: 64, min: 36 });
  const roleFit = role ? fitText(role, { maxWidth: TAG_W, maxLines: 3, max: 38, min: 28 }) : { size: 0, lines: [] as string[] };
  const yearFit = year ? fitText(year, YEAR_FIT) : null;
  const tagH = nameFit.lines.length * nameFit.size * 1.1 + 30;

  const ring = face
    ? {
        cx: box.left + (face[0] + face[2] / 2) * box.width + dx,
        cy: box.top + (face[1] + face[3] / 2) * box.height + dy,
        rx: (face[2] * box.width) / 2 + 40,
        ry: (face[3] * box.height) / 2 + 30,
      }
    : null;
  const ringAt = Math.max(photoAt + 20, nameAt - 16);
  const ringLen = ring ? ringLength(ring.rx, ring.ry) : 0;
  const lineFrom = { x: TAG_LEFT + 110, y: TAG_TOP + tagH };
  const lineTo = ring ? { x: ring.cx - ring.rx * 0.55, y: ring.cy - ring.ry * 0.84 } : null;
  const lineLen = lineTo ? Math.hypot(lineTo.x - lineFrom.x, lineTo.y - lineFrom.y) : 0;
  const yearTop = yearFit ? Math.max(YEAR_MIN_TOP, box.top + (face ? face[1] * box.height : 0) - yearFit.size * 0.8) : 0;
  const tag = reveal(frame, nameAt, 16) * 100;
  const roleIn = reveal(frame, roleAt, 16);

  return (
    <AbsoluteFill style={{ background: DOCU.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${camera})`, transformOrigin: "50% 45%" }}>
        <Img
          src={staticFile(photo)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `translateX(${interpolate(p, [0, 1], [-30, 30])}px) scale(${interpolate(p, [0, 1], [1.2, 1.1])})`,
            filter: "grayscale(1) brightness(.3) contrast(1.1) blur(8px)",
          }}
        />
        <AbsoluteFill style={{ background: `linear-gradient(to bottom, ${DOCU.bg} 0%, transparent 32%, transparent 70%, ${DOCU.bg} 100%)` }} />
        {yearFit ? (
          <div
            style={{
              position: "absolute",
              left: 0,
              width: layout.width,
              top: yearTop + interpolate(yearIn, [0, 1], [100, 0]) + interpolate(p, [0, 1], [10, -40]),
              textAlign: "center",
              fontFamily: fonts.brand,
              fontWeight: 800,
              fontSize: yearFit.size,
              lineHeight: 1,
              color: "transparent",
              WebkitTextStroke: `3px rgba(236,232,225,${0.3 * yearIn})`,
            }}
          >
            {yearFit.lines[0]}
          </div>
        ) : null}
        <Img
          src={staticFile(cutout)}
          style={{
            position: "absolute",
            left: box.left + dx,
            top: box.top + dy,
            width: box.width,
            height: box.height,
            transform: `scale(${grow})`,
            transformOrigin: "50% 100%",
            filter: `${PORTRAIT_FILTER} drop-shadow(0 30px 60px rgba(0,0,0,.75))`,
            opacity: interpolate(enter, [0, 0.3], [0, 1], clamp),
            maskImage: "linear-gradient(to bottom, black 72%, transparent 100%)",
            WebkitMaskImage: "linear-gradient(to bottom, black 72%, transparent 100%)",
          }}
        />
        {ring && lineTo ? (
          <svg width={layout.width} height={layout.height} style={{ position: "absolute", inset: 0 }}>
            <ellipse
              cx={ring.cx}
              cy={ring.cy}
              rx={ring.rx}
              ry={ring.ry}
              fill="none"
              stroke={DOCU.accent}
              strokeWidth={7}
              strokeLinecap="round"
              strokeDasharray={ringLen}
              strokeDashoffset={ringLen * drawLeft(frame, ringAt, 22)}
              transform={`rotate(-8 ${ring.cx} ${ring.cy})`}
            />
            <line
              x1={lineFrom.x}
              y1={lineFrom.y}
              x2={lineTo.x}
              y2={lineTo.y}
              stroke={DOCU.accent}
              strokeWidth={4}
              strokeDasharray={lineLen}
              strokeDashoffset={lineLen * drawLeft(frame, nameAt, 14)}
            />
          </svg>
        ) : null}
      </AbsoluteFill>
      <div style={{ position: "absolute", left: TAG_LEFT, top: TAG_TOP, clipPath: `inset(0 ${100 - tag}% 0 0)` }}>
        <div style={{ background: DOCU.accent, color: DOCU.ink, fontFamily: fonts.brand, fontWeight: 800, fontSize: nameFit.size, lineHeight: 1.1, padding: "14px 26px 16px" }}>
          {nameFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
      </div>
      {role ? (
        <div
          style={{
            position: "absolute",
            left: TAG_LEFT,
            top: TAG_TOP + tagH + 22,
            width: TAG_W,
            fontFamily: fonts.text,
            fontWeight: 500,
            fontSize: roleFit.size,
            lineHeight: 1.25,
            color: DOCU.ink,
            opacity: roleIn,
            transform: `translateY(${(1 - roleIn) * 18}px)`,
          }}
        >
          {roleFit.lines.map((l, i) => (
            <div key={i}>{l}</div>
          ))}
        </div>
      ) : null}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.55) 100%)", pointerEvents: "none" }} />
      <Grain />
    </AbsoluteFill>
  );
};
