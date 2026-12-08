import React from "react";
import { AbsoluteFill, Audio, Freeze, Sequence, staticFile, useCurrentFrame } from "remotion";
import { SegmentAudioContext, SfxWave } from "./chrome/AudioWave";
import { CLICK_FRAMES, CLICK_VOLUME, ClicksContext } from "./docu/Clicks";
import { Background } from "./chrome/Background";
import { Captions } from "./chrome/Captions";
import { Watermark } from "./chrome/Watermark";
import { END_CARD, EndCard, TypedCard, cardLength, endCardOpacity } from "./chrome/EndCard";
import { actPhoto, ChapterCard } from "./chrome/ChapterCard";
import { BeatsContext, localBeats } from "./scenes/beats";
import { cleanItems, earlyItems, str } from "./scenes/coerce";
import { hookFrameType } from "./scenes/Hook";
import { resolveScene } from "./scenes/registry";
import { SceneFrame } from "./scenes/SceneFrame";
import { Cover, COVER_FRAMES } from "./Cover";
import { Intro, OutroCoverProps, Timeline } from "./types";
import { backdropCues, dissolveIn, sceneSpan } from "./docu/flow";

const Dissolve: React.FC<{ index: number; children: React.ReactNode }> = ({ index, children }) => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: dissolveIn(frame, index) }}>{children}</AbsoluteFill>;
};

export const END_FADE = 36;

export const endFade = (frame: number, total: number, card: number = END_CARD): number =>
  Math.min(1, Math.max(0, (frame - (total - card - END_FADE)) / (END_FADE - 6)));

const EndFade: React.FC<{ total: number; card: number }> = ({ total, card }) => {
  const opacity = endFade(useCurrentFrame(), total, card);
  return opacity > 0 ? <AbsoluteFill style={{ background: "#000", opacity }} /> : null;
};

export const INTRO_FADE = 10;

const OutroCover: React.FC<{ cover: OutroCoverProps }> = ({ cover }) => {
  const opacity = endCardOpacity(useCurrentFrame(), END_CARD);
  return opacity > 0 ? (
    <AbsoluteFill style={{ opacity }}>
      <Freeze frame={COVER_FRAMES - 1}>
        <Cover {...cover} />
      </Freeze>
    </AbsoluteFill>
  ) : null;
};

export const introOpacity = (frame: number, length: number, fadeIn: boolean = false): number =>
  Math.min(1, fadeIn ? (frame + 1) / INTRO_FADE : 1, Math.max(0, (length - frame) / INTRO_FADE));

const OpeningCover: React.FC<{ intro: Intro }> = ({ intro }) => {
  const opacity = introOpacity(useCurrentFrame(), intro.length, (intro.from ?? 0) > 0);
  const { length, from, ...cover } = intro;
  return (
    <AbsoluteFill style={{ opacity }}>
      <Freeze frame={COVER_FRAMES - 1}>
        <Cover {...cover} />
      </Freeze>
    </AbsoluteFill>
  );
};

export const Short: React.FC<Timeline> = (timeline) => {
  const cues = backdropCues(timeline.segments);
  return (
    <AbsoluteFill>
      <Background />
      {timeline.audio ? <Audio src={staticFile(timeline.audio)} /> : null}
      {timeline.segments.map((segment, i) => {
        const Scene = resolveScene(segment);
        const props = segment.props && typeof segment.props === "object" ? segment.props : {};
        const duration = Math.max(1, segment.to - segment.from);
        const span = sceneSpan(timeline.segments, i);
        const beats = localBeats(segment.beats, segment.from, segment.to);
        const kicker = str(props.kicker);
        return (
          <Sequence key={`${segment.kind}-${i}`} from={segment.from} durationInFrames={span} layout="none">
            <Dissolve index={i}>
              <SegmentAudioContext.Provider value={segment.audio && Array.isArray(segment.audio.levels) ? { kind: segment.audio.kind, start: segment.audio.from - segment.from, levels: segment.audio.levels } : null}>
              <ClicksContext.Provider value={(segment.clicks ?? []).map((c) => c - segment.from)}>
              <BeatsContext.Provider value={beats}>
              <SceneFrame props={props} type={segment.kind === "scene" ? segment.type : hookFrameType(props)} cue={cues[i]} from={segment.from} opensAct={segment.break === true && kicker !== ""}>
                <Scene props={props} items={segment.type === "object-state" ? cleanItems(segment.items) : earlyItems(cleanItems(segment.items), segment.from)} from={segment.from} to={segment.to} />
              </SceneFrame>
              </BeatsContext.Provider>
              </ClicksContext.Provider>
              </SegmentAudioContext.Provider>
            {segment.break === true && kicker ? <ChapterCard text={kicker} duration={duration} photo={actPhoto(timeline.segments, i)} type={segment.kind === "scene" ? segment.type : undefined} /> : null}
            </Dissolve>
          </Sequence>
        );
      })}
      {timeline.segments.map((segment, i) =>
        segment.audio && segment.audio.kind !== "quote" && Array.isArray(segment.audio.levels) && segment.audio.to > segment.audio.from ? (
          <Sequence key={`wave-${i}`} from={segment.audio.from} durationInFrames={segment.audio.to - segment.audio.from} layout="none">
            <SfxWave levels={segment.audio.levels} />
          </Sequence>
        ) : null,
      )}
      {timeline.segments.flatMap((segment, i) =>
        (segment.clicks ?? []).map((at, k) => (
          <Sequence key={`clic-${i}-${k}`} from={at} durationInFrames={CLICK_FRAMES} layout="none">
            <Audio src={staticFile("clic.wav")} volume={CLICK_VOLUME} />
          </Sequence>
        )),
      )}
      <Captions groups={timeline.captions} />
      <Watermark text={timeline.watermark} />
      <EndFade total={timeline.durationInFrames} card={cardLength(timeline.endCard)} />
      {timeline.endCard?.keys ? (
        <Sequence from={timeline.durationInFrames - cardLength(timeline.endCard)} layout="none">
          <TypedCard text={timeline.endCard.text} accent={timeline.endCard.accent} part={timeline.endCard.part ?? ""} keys={timeline.endCard.keys} />
          {timeline.endCard.sound ? <Audio src={staticFile(timeline.endCard.sound)} /> : null}
          {timeline.endCard.outro ? (
            <Sequence from={timeline.endCard.outro.at} layout="none">
              {timeline.endCard.outro.cover ? (
                <OutroCover cover={timeline.endCard.outro.cover} />
              ) : (
                <EndCard total={END_CARD} text={timeline.endCard.outro.text} accent={timeline.endCard.outro.accent} watermark={timeline.watermark} />
              )}
            </Sequence>
          ) : null}
        </Sequence>
      ) : timeline.endCard ? (
        <EndCard total={timeline.durationInFrames} text={timeline.endCard.text} accent={timeline.endCard.accent} watermark={timeline.watermark} />
      ) : null}
      {timeline.intro ? (
        <Sequence from={timeline.intro.from ?? 0} durationInFrames={timeline.intro.length} layout="none">
          <OpeningCover intro={timeline.intro} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
