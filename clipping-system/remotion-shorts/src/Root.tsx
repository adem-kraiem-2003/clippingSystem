import { Composition } from "remotion";
import { Clip001 } from "./Clip001";
import { BestClip } from "./BestClip";

export const RemotionRoot = () => {
  return (
    <>
      <Composition
        id="Clip001"
        component={Clip001}
        durationInFrames={910} // 30.34s * 30fps
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="BestClip"
        component={BestClip}
        durationInFrames={300} // 10s * 30fps
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
