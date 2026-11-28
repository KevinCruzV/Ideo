import React from "react";
import { Img } from "remotion";
import { flagCode } from "../map/flags";

const loadFlags = () => {
  try {
    return require.context("flag-icons/flags/4x3", false, /^\.\/[a-z]{2}(-[a-z]{2,3})?\.svg$/);
  } catch {
    return null;
  }
};

const flagFiles = loadFlags();

export const flagUrl = (code: string): string | null => {
  if (!flagFiles || code === "su") return null;
  try {
    return flagFiles(`./${code}.svg`);
  } catch {
    return null;
  }
};

export const ICON_PATHS: Record<string, string> = {
  painting: "M6 10h36v28H6z M11 15h26v18H11z M11 33l9-10 6 6 4-4 7 8",
  house: "M8 22L24 9l16 13 M12 20v20h24V20 M21 40v-10h6v10",
  money: "M6 14h36v20H6z M24 19a5 5 0 1 1 0 10a5 5 0 1 1 0-10 M11 19v10 M37 19v10",
  document: "M12 6h18l8 8v28H12z M30 6v8h8 M17 22h16 M17 28h16 M17 34h10",
  phone: "M15 5h18v38H15z M21 37h6",
  bank: "M6 18L24 8l18 10z M10 21v13 M18 21v13 M30 21v13 M38 21v13 M6 38h36",
  plane: "M24 6c2 0 3 2 3 4v10l14 8v4l-14-4v8l4 3v3l-7-2-7 2v-3l4-3v-8L7 32v-4l14-8V10c0-2 1-4 3-4z",
  ship: "M8 30h32l-5 9H13z M24 8v22 M24 10l12 16H24",
  car: "M8 31v-7l5-9h22l5 9v7z M8 24h32 M14 31v4 M34 31v4",
  justice: "M24 7v34 M14 41h20 M10 14h28 M10 14L5 26h10z M38 14l-5 12h10z",
  handcuffs: "M15 22a8 8 0 1 1 0 16a8 8 0 1 1 0-16 M33 22a8 8 0 1 1 0 16a8 8 0 1 1 0-16 M19 23l3-9h4l3 9",
  lock: "M12 22h24v18H12z M17 22v-6a7 7 0 0 1 14 0v6 M24 29v5",
  key: "M15 17a7 7 0 1 1 0 14a7 7 0 1 1 0-14 M22 24h20 M36 24v6 M41 24v5",
  calendar: "M8 11h32v30H8z M8 19h32 M16 7v8 M32 7v8 M15 27h4 M22 27h4 M29 27h4 M15 33h4",
  clock: "M24 7a17 17 0 1 1 0 34a17 17 0 1 1 0-34 M24 13v11l8 5",
  pin: "M24 42s-12-12-12-22a12 12 0 0 1 24 0c0 10-12 22-12 22z M24 16a4 4 0 1 1 0 8a4 4 0 1 1 0-8",
  person: "M24 8a7 7 0 1 1 0 14a7 7 0 1 1 0-14 M10 41c1-9 7-14 14-14s13 5 14 14",
  building: "M12 6h24v36H12z M18 13h4 M26 13h4 M18 20h4 M26 20h4 M18 27h4 M26 27h4 M21 42v-7h6v7",
  globe: "M24 7a17 17 0 1 1 0 34a17 17 0 1 1 0-34 M24 7c-6 5-8 11-8 17s2 12 8 17 M24 7c6 5 8 11 8 17s-2 12-8 17 M7 24h34",
  envelope: "M6 12h36v24H6z M6 14l18 13 18-13",
  chart: "M8 40h32 M8 8v32 M13 32l8-9 6 5 11-14 M33 14h5v5",
  camera: "M6 15h36v24H6z M24 20a7 7 0 1 1 0 14a7 7 0 1 1 0-14 M17 15l3-5h8l3 5",
  briefcase: "M7 16h34v22H7z M18 16v-5h12v5 M7 26h34",
  warning: "M24 7L43 40H5z M24 19v10 M24 34v1",
};

export const isIcon = (value: string): boolean => value in ICON_PATHS || flagCode(value) !== null;

export const Icon: React.FC<{ name: string; size: number; color: string; stroke?: number }> = ({ name, size, color, stroke = 2.4 }) => {
  const code = flagCode(name);
  if (code) {
    const url = flagUrl(code);
    if (!url) return null;
    return (
      <div style={{ width: size, height: size, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Img src={url} style={{ width: size * 0.86, height: size * 0.645, objectFit: "cover", filter: "saturate(.7) brightness(.92)" }} />
      </div>
    );
  }
  const d = ICON_PATHS[name];
  if (!d) return null;
  return (
    <svg width={size} height={size} viewBox="0 0 48 48" style={{ display: "block" }} aria-hidden="true">
      <path d={d} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
};
