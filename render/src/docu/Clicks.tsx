import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

export const CLICK_SCALES = [1, 1.14, 1.3, 1.18, 1.36];
export const FLASH = [0.9, 0.5, 0.2];
export const CLICK_VOLUME = 0.55;
export const CLICK_FRAMES = 8;

export const ClicksContext = React.createContext<number[]>([]);

export const useClicks = (): number[] => React.useContext(ClicksContext);

export const clickLevel = (frame: number, clicks: number[]): number => Math.max(0, clicks.filter((c) => c <= frame).length - 1);

export const clickScale = (frame: number, clicks: number[]): number => {
  if (clicks.length === 0) return 1;
  const level = clickLevel(frame, clicks);
  return CLICK_SCALES[level < CLICK_SCALES.length ? level : 3 + ((level - 3) % (CLICK_SCALES.length - 3))];
};

export const flashOpacity = (frame: number, clicks: number[]): number => {
  const passed = clicks.filter((c) => c <= frame);
  if (passed.length === 0) return 0;
  return FLASH[frame - passed[passed.length - 1]] ?? 0;
};

export const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = flashOpacity(frame, useClicks());
  return opacity > 0 ? <AbsoluteFill style={{ background: "#ffffff", opacity }} /> : null;
};
