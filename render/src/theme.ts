export const fonts = {
  text: "'Bricolage Grotesque', sans-serif",
  brand: "'Unbounded', sans-serif",
  type: "'Courier Prime', monospace",
  serif: "'Newsreader', serif",
  serifItalic: "'Newsreader Italic', serif",
} as const;

export const BRAND_WIDE = 1.3;

export const layout = {
  width: 1080,
  height: 1920,
  marginTop: 244,
  marginSide: 130,
  safeScale: 0.76,
  chromeScale: 0.82,
  safeLeft: 130,
  safeRight: 220,
  safeCenterX: 490,
  contentLeft: 64,
  contentRight: 950,
  stageTop: 244,
  stageBottom: 1348,
  captionTop: 1336,
  captionBottom: 1480,
  progressTop: 1546,
  progressHeight: 12,
} as const;

export const safeWindow = { left: layout.safeLeft, right: layout.width - layout.safeRight } as const;

export const visibleStageTop =
  (layout.stageTop + layout.stageBottom) / 2 - ((layout.stageBottom - layout.stageTop) / 2) * layout.safeScale;

export const content = {
  left: layout.contentLeft,
  right: layout.contentRight,
  width: layout.contentRight - layout.contentLeft,
  center: (layout.contentLeft + layout.contentRight) / 2,
} as const;
