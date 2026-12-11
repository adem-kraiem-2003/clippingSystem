import React from "react";
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";
import { Video } from "@remotion/media";
import { staticFile } from "remotion";

// --- Captions Data ---
const captions = [
  { frame: 0, text: "THE BEST", color: "#FFFF00" },
  { frame: 30, text: "CLIP", color: "#FFFFFF" },
  { frame: 60, text: "EVER", color: "#FFFF00" },
];

export const BestClip = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const scale = interpolate(frame, [0, durationInFrames], [1, 1.2], {
    extrapolateRight: "clamp",
  });

  const currentCaption = captions.find(c => frame >= c.frame) || null;

  const captionScale = interpolate(
    frame - (currentCaption?.frame || 0),
    [0, 5],
    [0.8, 1],
    { extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "black", overflow: "hidden" }}>
      <div style={{
        scale,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        width: "100%",
        height: "100%",
      }}>
        <Video
          src={staticFile("best_clip_source.mp4")}
          style={{
            width: "100%",
            height: "auto",
            aspectRatio: "16/9",
          }}
        />
      </div>

      <AbsoluteFill style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: "300px",
        pointerEvents: "none"
      }}>
        {currentCaption && (
          <div style={{
            fontSize: "100px",
            fontWeight: "900",
            color: currentCaption.color,
            textAlign: "center",
            textTransform: "uppercase",
            fontFamily: "Arial Black, sans-serif",
            scale: captionScale,
            textShadow: "4px 4px 0px black",
            padding: "0 20px"
          }}>
            {currentCaption.text}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
