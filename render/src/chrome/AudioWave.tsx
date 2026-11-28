import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DOCU } from "../docu/tokens";
import { AccentColor, layout } from "../theme";

export const WAVE_BARS = 24;
export const WAVE_FLOOR = 0.08;
const WAVE_W = 560;
const WAVE_H = 130;
const BAR_W = 2;
const POP = 5;

const clamp = (v: number) => Math.min(1, Math.max(WAVE_FLOOR, Number.isFinite(v) ? v : 0));

export const waveBars = (levels: number[], frame: number): number[] =>
  Array.from({ length: WAVE_BARS }, (_, i) => {
    const at = frame - (WAVE_BARS - 1 - i);
    return at < 0 || at >= levels.length ? WAVE_FLOOR : clamp(levels[at]);
  });

export type SegmentAudio = { kind: string; start: number; levels: number[] };

export const SegmentAudioContext = React.createContext<SegmentAudio | null>(null);

export const useSegmentAudio = (): SegmentAudio | null => React.useContext(SegmentAudioContext);

export const AudioWave: React.FC<{ levels: number[]; start?: number; accent?: AccentColor; width?: number; height?: number }> = ({
  levels,
  start = 0,
  width = WAVE_W,
  height = WAVE_H,
}) => {
  const frame = useCurrentFrame() - start;
  const length = levels.length;
  if (frame < 0 || frame >= length) return null;
  const show = interpolate(frame, [0, POP, Math.max(POP + 1, length - POP), Math.max(POP + 2, length)], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const bars = waveBars(levels, frame);
  const barMax = Math.round(height * 0.9);
  return (
    <div style={{ position: "relative", width, height, opacity: show, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      {bars.map((level, i) => (
        <div key={`bar-${i}`} style={{ width: BAR_W, height: Math.max(4, Math.round(barMax * level)), background: DOCU.mute }} />
      ))}
    </div>
  );
};

export const SfxWave: React.FC<{ levels: number[] }> = ({ levels }) => (
  <div style={{ position: "absolute", left: layout.safeCenterX - WAVE_W / 2, top: (layout.captionTop + layout.captionBottom - WAVE_H) / 2 }}>
    <AudioWave levels={levels} />
  </div>
);
