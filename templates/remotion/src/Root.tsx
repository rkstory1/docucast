import { Composition } from 'remotion';
import { Video } from './Video';
import TL from './timeline.json';

export const Root = () => <>
  <Composition id="Video" component={Video} durationInFrames={Math.ceil((TL as any).end * 30)} fps={30} width={1920} height={1080} />
</>;
