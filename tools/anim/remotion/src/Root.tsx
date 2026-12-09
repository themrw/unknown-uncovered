import React from 'react';
import {Composition} from 'remotion';
import {ToonRocket} from './ToonRocket';
import {ToonRocket2} from './ToonRocket2';
import {ToonShip} from './ToonShip';
export const Root: React.FC = () => (<>
  <Composition id="ToonRocket" component={ToonRocket} durationInFrames={150} fps={30} width={1080} height={1920} />
  <Composition id="ToonRocket2" component={ToonRocket2} durationInFrames={180} fps={30} width={1080} height={1920} />
  <Composition id="ToonShip" component={ToonShip} durationInFrames={520} fps={30} width={1080} height={1920} />
</>);
