import React from "react";
import { Composition } from "remotion";
import { AiLeapVideo, VideoProps } from "./Video";

const sample: VideoProps = {
  aspect: "9:16",
  fps: 30,
  durationInFrames: 150,
  audio: null,
  music: null,
  title: "Your preview title",
  scenes: [],
  words: [],
};

export const Root: React.FC = () => (
  <Composition
    id="AiLeap"
    component={AiLeapVideo}
    defaultProps={sample}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={150}
    calculateMetadata={({ props }) => ({
      durationInFrames: props.durationInFrames,
      fps: props.fps,
      width: props.aspect === "9:16" ? 1080 : 1920,
      height: props.aspect === "9:16" ? 1920 : 1080,
    })}
  />
);
