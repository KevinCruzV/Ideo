import { photoSource } from "../scenes/coerce";

export const DISSOLVE = 8;
export const DIM_FRAMES = 14;

export type BackdropEnter = "fresh" | "same" | "bright";
export type BackdropCue = { src: string; runFrom: number; runTo: number; enter: BackdropEnter };

type FlowSegment = { kind?: string; type?: string; from: number; to: number; props?: unknown };

const propsOf = (segment: FlowSegment): Record<string, unknown> =>
  segment.props && typeof segment.props === "object" ? (segment.props as Record<string, unknown>) : {};

const SHOWN_TYPES = new Set(["illustration", "image", "artwork"]);

export const shownPicture = (segment: FlowSegment): string | null =>
  segment.kind === "scene" && segment.type && SHOWN_TYPES.has(segment.type) ? photoSource(propsOf(segment).image) : null;

export const backdropOf = (segment: FlowSegment): string | null => (segment.kind === "scene" ? photoSource(propsOf(segment).backdrop) : null);

export const backdropCues = (segments: FlowSegment[]): (BackdropCue | null)[] => {
  const cues: (BackdropCue | null)[] = segments.map(() => null);
  let i = 0;
  while (i < segments.length) {
    const src = backdropOf(segments[i]);
    if (!src) {
      i += 1;
      continue;
    }
    let j = i;
    while (j + 1 < segments.length && backdropOf(segments[j + 1]) === src) j += 1;
    const enter: BackdropEnter = i > 0 && shownPicture(segments[i - 1]) === src ? "bright" : "fresh";
    for (let k = i; k <= j; k++) {
      cues[k] = { src, runFrom: segments[i].from, runTo: segments[j].to, enter: k === i ? enter : "same" };
    }
    i = j + 1;
  }
  return cues;
};

export const sceneSpan = (segments: FlowSegment[], index: number): number => {
  const segment = segments[index];
  const duration = Math.max(1, segment.to - segment.from);
  return index < segments.length - 1 ? duration + DISSOLVE : duration;
};

export const dissolveIn = (frame: number, index: number): number => (index === 0 ? 1 : Math.min(1, Math.max(0, (frame + 1) / DISSOLVE)));
