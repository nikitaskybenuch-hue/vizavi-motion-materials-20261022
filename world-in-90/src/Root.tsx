import React from "react";
import { Composition } from "remotion";
import { Episode } from "./Episode";
import { EPISODES } from "../episodes/registry";

export const Root: React.FC = () => (
  <>
    {EPISODES.map((e) => (
      <React.Fragment key={e.slug}>
        <Composition id={e.slug} component={Episode as any} width={e.resolved.meta.width} height={e.resolved.meta.height}
          fps={e.resolved.meta.fps} durationInFrames={e.resolved.totalFrames}
          defaultProps={{ resolved: e.resolved, audioFile: e.audioFile }} />
        {/* Same timeline, thumbnail mode: renderStill picks the frame (see pipeline/thumbnail.ts) */}
        <Composition id={`${e.slug}-thumb`} component={Episode as any} width={1080} height={1920}
          fps={e.resolved.meta.fps} durationInFrames={e.resolved.totalFrames}
          defaultProps={{ resolved: e.resolved, thumb: e.thumbnail }} />
      </React.Fragment>
    ))}
  </>
);
