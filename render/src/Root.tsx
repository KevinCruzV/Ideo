import React from "react";
import { CalculateMetadataFunction, Composition } from "remotion";
import minimal from "../fixtures/minimal.json";
import { loadFonts } from "./fonts";
import { Carrousel } from "./carrousel/Carrousel";
import { CAR_H, CAR_W } from "./carrousel/layout";
import { PageProps } from "./carrousel/pages";
import { Cover, COVER_FRAMES, CoverProps } from "./Cover";
import { Short } from "./Short";
import { Timeline } from "./types";

loadFonts();

const calculateMetadata: CalculateMetadataFunction<Timeline> = ({ props }) => ({
  durationInFrames: props.durationInFrames,
  fps: props.fps,
  width: props.width,
  height: props.height,
});

export const Root: React.FC = () => (
  <>
    <Composition
      id="Short"
      component={Short}
      durationInFrames={minimal.durationInFrames}
      fps={minimal.fps}
      width={minimal.width}
      height={minimal.height}
      defaultProps={minimal as Timeline}
      calculateMetadata={calculateMetadata}
    />
    <Composition
      id="Cover"
      component={Cover}
      durationInFrames={COVER_FRAMES}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ title: "Pourquoi le ciel est bleu", part: 1, total: 1, label: "Partie" } as CoverProps}
    />
    <Composition
      id="Carrousel"
      component={Carrousel}
      durationInFrames={1}
      fps={30}
      width={CAR_W}
      height={CAR_H}
      defaultProps={{ type: "texte", index: 1, total: 1, texte: "Un **carrousel** d'actualité." } as PageProps}
    />
  </>
);
