import React from "react";
import {
  AbsoluteFill,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
  Easing,
  Sequence
} from "remotion";
import { Video } from "@remotion/media";
import { staticFile } from "remotion";

// --- Captions Data ---
const captions = [
  { frame: 0, text: "CHASING MONEY", color: "#FFFF00" },
  { frame: 30, text: "AND FAME", color: "#FFFFFF" },
  { frame: 60, text: "AND FOLLOWERS", color: "#FFFF00" },
  { frame: 90, text: "I LOST EVERYTHING", color: "#FF4444" },
  { frame: 120, text: "ELSE ABOUT", color: "#FFFFFF" },
  { frame: 150, text: "MYSELF", color: "#FFFF00" },
];

export const Clip001 = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // 1. Dynamic "Punch-In" Zooms
  const scale = interpolate(
    frame,
    [0, 30, 32, 90, 92, 120, 122],
    [1, 1, 1.1, 1.1, 1.4, 1.4, 1.2],
    {
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.quad),
    }
  );

  // 2. Emotional Screen Shake (Frames 90-110)
  const isShaking = frame >= 90 && frame <= 110;
  const shakeX = isShaking ? interpolate(Math.sin(frame * 0.8), [-1, 1], [-5, 5]) : 0;
  const shakeY = isShaking ? interpolate(Math.cos(frame * 0.7), [-1, 1], [-5, 5]) : 0;

  // 3. Enhanced Spring Hook (0-2s)
  const hookOpacity = interpolate(frame, [0, 15], [0, 1], {
    extrapolateRight: "clamp",
  });
  const hookScale = interpolate(
    frame,
    [0, 10, 15, 20],
    [0, 1.1, 0.95, 1],
    {
      extrapolateRight: "clamp",
      easing: Easing.bezier(0.34, 1.56, 0.64, 1),
    }
  );

  // 4. Caption Selection & Kinetic Animation
  const currentCaption = captions.find(c => frame >= c.frame) || null;
  const captionStartFrame = currentCaption?.frame || 0;

  const captionScale = interpolate(
    frame - captionStartFrame,
    [0, 5, 8],
    [0.5, 1.1, 1],
    { extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }
  );

  const captionRotate = interpolate(
    frame - captionStartFrame,
    [0, 8],
    [-2, 0],
    { extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill className="bg-black overflow-hidden">
      {/* Background Video with Face Tracking & Dynamic Zoom/Shake */}
      <div style={{
        scale,
        transform: `translate(${shakeX}px, ${shakeY}px)`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        width: "100%",
        height: "100%",
      }}>
        <Video
          src={staticFile("clip_001_source.mp4")}
          startFrom={29.68}
          className="w-full h-auto aspect-video"
          style={{
            translate: "-39.4px 233.6px"
          }}
        />
      </div>

      {/* Enhanced Hook Overlay */}
      <AbsoluteFill className="flex justify-center items-center pointer-events-none"
        style={{
          opacity: hookOpacity,
          scale: hookScale,
        }}>
        <div className="bg-black/70 text-white px-10 py-5 rounded-3xl border-4 border-yellow-400 shadow-[0_0_50px_rgba(255,255,0,0.3)] text-center uppercase font-black text-8xl leading-tight"
             style={{ fontFamily: "Arial Black, sans-serif" }}>
          THE COST OF FAME 💸
        </div>
      </AbsoluteFill>

      {/* Kinetic Dynamic Captions */}
      <AbsoluteFill className="flex justify-end items-center pb-[300px] pointer-events-none">
        {currentCaption && (
          <div className="text-9xl font-black uppercase tracking-tighter drop-shadow-2xl text-center px-5"
               style={{
                 color: currentCaption.color,
                 fontFamily: "Arial Black, sans-serif",
                 scale: captionScale,
                 rotate: `${captionRotate}deg`,
                 textShadow: "4px 4px 0px black",
               }}>
            {currentCaption.text}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
