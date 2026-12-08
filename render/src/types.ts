export type CaptionWord = { w: string; from: number; to: number };
export type CaptionGroup = { words: CaptionWord[]; from: number; to: number };

export type TimelineItem = { el: string; at: number };

export type Segment = {
  kind: "hook" | "scene";
  type?: string;
  from: number;
  to: number;
  props: Record<string, unknown>;
  items?: TimelineItem[];
  beats?: number[];
  break?: boolean;
  clicks?: number[];
  audio?: { kind: string; from: number; to: number; levels: number[] };
};

export type OutroCoverProps = { title: string; photo?: string | null; part: number; total: number; label: string; accent?: string };
export type Intro = { title: string; photo?: string | null; part: number; total: number; label: string; mood?: "dark"; accent?: string; from?: number; length: number };

export type Chapter = { part: number; total: number; title: string; label: string };

export type Timeline = {
  mood?: "dark";
  paper?: string;
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  lang: string;
  audio: string | null;
  watermark: string;
  endCard?: { text: string; accent: string; part?: string; keys?: number[]; length?: number; sound?: string; outro?: { text: string; accent: string; at: number; cover?: OutroCoverProps } };
  chapter: Chapter;
  intro?: Intro;
  segments: Segment[];
  captions: CaptionGroup[];
};
