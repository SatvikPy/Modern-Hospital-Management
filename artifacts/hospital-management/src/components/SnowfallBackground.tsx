import { useEffect, useRef } from "react";
import { useThemeEffects } from "@/contexts/ThemeEffectsContext";

interface Snowflake {
  x: number;
  y: number;
  radius: number;
  speedY: number;
  driftPhase: number;
  driftSpeed: number;
  driftAmp: number;
  opacity: number;
}

function createFlake(width: number, height: number, randomY: boolean): Snowflake {
  const depth = Math.random();
  return {
    x: Math.random() * width,
    y: randomY ? Math.random() * height : -10,
    radius: 0.7 + depth * 1.9,
    speedY: 18 + depth * 36,
    driftPhase: Math.random() * Math.PI * 2,
    driftSpeed: 0.6 + Math.random() * 1.1,
    driftAmp: 8 + depth * 16,
    opacity: 0.22 + depth * 0.62,
  };
}

export function SnowfallBackground() {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const { snowEnabled } = useThemeEffects();

  useEffect(() => {
    if (!snowEnabled) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let width = window.innerWidth;
    let height = window.innerHeight;
    let dpr = Math.min(window.devicePixelRatio || 1, 2);

    const resize = () => {
      width = window.innerWidth;
      height = window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = `${width}px`;
      canvas.style.height = `${height}px`;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    resize();
    window.addEventListener("resize", resize);

    const flakeCount = Math.min(130, Math.max(70, Math.floor((width * height) / 14000)));
    const flakes: Snowflake[] = Array.from({ length: flakeCount }, () =>
      createFlake(width, height, true)
    );

    if (prefersReducedMotion) {
      ctx.clearRect(0, 0, width, height);
      for (const f of flakes) {
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(228, 240, 255, ${f.opacity.toFixed(2)})`;
        ctx.fill();
      }
      return () => window.removeEventListener("resize", resize);
    }

    let rafId = 0;
    let lastTime = performance.now();

    const tick = (now: number) => {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      if (!document.hidden) {
        ctx.clearRect(0, 0, width, height);
        for (let i = 0; i < flakes.length; i++) {
          const f = flakes[i]!;
          f.y += f.speedY * dt;
          f.driftPhase += f.driftSpeed * dt;
          const drawX = f.x + Math.sin(f.driftPhase) * f.driftAmp;

          if (f.y > height + 8) {
            flakes[i] = createFlake(width, height, false);
            continue;
          }

          ctx.beginPath();
          ctx.arc(drawX, f.y, f.radius, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(228, 240, 255, ${f.opacity.toFixed(2)})`;
          ctx.fill();
        }
      }

      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
    };
  }, [snowEnabled]);

  if (!snowEnabled) return null;

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-10"
    />
  );
}

export default SnowfallBackground;
