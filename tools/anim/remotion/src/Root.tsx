import React from 'react';
import {Composition} from 'remotion';
import {ToonRocket} from './ToonRocket';
export const Root: React.FC = () => (
  <Composition id="ToonRocket" component={ToonRocket} durationInFrames={150} fps={30} width={1080} height={1920} />
);
