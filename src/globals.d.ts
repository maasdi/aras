import type { Camera, Scene, WebGLRenderer } from 'three';
import type { AppState } from './state.ts';
import type { PlanPointWithHeight } from './types.ts';

declare global {
  interface Window {
    pageRecovery: {
      isRetry: boolean;
      reload(): void;
      showHelp(): void;
      retry(): void;
      finish(): void;
    };
    walkthrough: {
      state: AppState;
      renderer: WebGLRenderer;
      scene: Scene;
      camera: Camera;
      draw(): void;
      standAt(stand: PlanPointWithHeight, lookAt: PlanPointWithHeight): void;
    };
  }
}
