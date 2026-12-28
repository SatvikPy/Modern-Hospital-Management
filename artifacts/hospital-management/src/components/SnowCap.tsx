import { useEffect, useRef } from "react";
import { useThemeEffects } from "@/contexts/ThemeEffectsContext";

interface BurstParticle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  radius: number;
  alpha: number;
  life: number;
  maxLife: number;
}

interface SnowCapProps {
  /** Max snowbank thickness in px */
  maxDepth?: number;
  /** Horizontal inset in px so snowbank hugs rounded card corners cleanly */
  cornerInset?: number;
}

export function SnowCap({ maxDepth = 13, cornerInset = 14 }: SnowCapProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const { snowEnabled } = useThemeEffects();

  useEffect(() => {
    if (!snowEnabled) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    // Baseline is where the card's top border sits inside the canvas (top 28px is sky/spray zone)
    const baselineY = 28;
    const canvasHeight = 38;
    const colWidth = 2;

    let width = 320;
    let cols = Math.max(20, Math.floor(width / colWidth));
    let heights = new Float32Array(cols);
    let targets = new Float32Array(cols);
    const particles: BurstParticle[] = [];

    const edgeEnvelope = (colIdx: number, totalCols: number): number => {
      const x = colIdx * colWidth;
      const w = totalCols * colWidth;
      const distFromEdge = Math.min(x, w - x);
      if (distFromEdge <= 2) return 0;
      const ramp = Math.min(1, (distFromEdge - 2) / Math.max(10, cornerInset + 6));
      return ramp * ramp * (3 - 2 * ramp);
    };

    const seedInitialSnow = (totalCols: number) => {
      const next = new Float32Array(totalCols);
      const nextTargets = new Float32Array(totalCols);
      const phase = Math.random() * Math.PI * 2;
      for (let i = 0; i < totalCols; i++) {
        const t = i / totalCols;
        const naturalWave =
          0.58 +
          0.22 * Math.sin(t * Math.PI * 4.5 + phase) +
          0.14 * Math.cos(t * Math.PI * 9.0 + phase * 0.7);
        const env = edgeEnvelope(i, totalCols);
        const depth = Math.max(0, Math.min(maxDepth, maxDepth * 0.78 * naturalWave * env));
        next[i] = depth;
        nextTargets[i] = Math.max(0, Math.min(maxDepth, maxDepth * 0.88 * naturalWave * env));
      }
      heights = next;
      targets = nextTargets;
    };

    const syncSize = () => {
      const parent = canvas.parentElement;
      if (!parent) return;
      const rect = parent.getBoundingClientRect();
      const nextWidth = Math.max(100, Math.floor(rect.width));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);

      if (nextWidth !== width || canvas.width === 0) {
        width = nextWidth;
        cols = Math.max(20, Math.floor(width / colWidth));
        seedInitialSnow(cols);
      }

      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(canvasHeight * dpr);
      canvas.style.width = `${width}px`;
      canvas.style.height = `${canvasHeight}px`;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    syncSize();
    let resizeObserver: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined" && canvas.parentElement) {
      resizeObserver = new ResizeObserver(syncSize);
      resizeObserver.observe(canvas.parentElement);
    }

    let pointerX = -9999;
    let prevPointerX = -9999;
    let pointerActive = false;

    const handlePointerMove = (e: PointerEvent) => {
      const rect = canvas.getBoundingClientRect();
      const localX = e.clientX - rect.left;
      const localY = e.clientY - rect.top;

      const withinX = localX >= -20 && localX <= rect.width + 20;
      const withinY = localY >= 2 && localY <= baselineY + 18;

      if (withinX && withinY) {
        prevPointerX = pointerActive ? pointerX : localX;
        pointerX = localX;
        pointerActive = true;
      } else {
        pointerActive = false;
      }
    };

    const handlePointerLeave = () => {
      pointerActive = false;
    };

    window.addEventListener("pointermove", handlePointerMove, { passive: true });
    window.addEventListener("blur", handlePointerLeave);

    let rafId = 0;
    let lastTime = performance.now();

    const drawSnowbank = () => {
      ctx.clearRect(0, 0, width, canvasHeight);

      const grad = ctx.createLinearGradient(0, baselineY - maxDepth, 0, baselineY + 2);
      grad.addColorStop(0, "#f4f8ff");
      grad.addColorStop(0.55, "#dce8f7");
      grad.addColorStop(1, "#b8cbe2");

      ctx.beginPath();
      ctx.moveTo(0, baselineY + 1);
      for (let i = 0; i < cols; i++) {
        const x = i * colWidth;
        const y = baselineY - heights[i]!;
        if (i === 0) {
          ctx.lineTo(x, y);
        } else {
          const prevX = (i - 1) * colWidth;
          const prevY = baselineY - heights[i - 1]!;
          const midX = (prevX + x) * 0.5;
          const midY = (prevY + y) * 0.5;
          ctx.quadraticCurveTo(prevX, prevY, midX, midY);
        }
      }
      ctx.lineTo(width, baselineY + 1);
      ctx.closePath();
      ctx.fillStyle = grad;
      ctx.fill();

      ctx.beginPath();
      for (let i = 0; i < cols; i++) {
        const x = i * colWidth;
        const y = baselineY - heights[i]!;
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          const prevX = (i - 1) * colWidth;
          const prevY = baselineY - heights[i - 1]!;
          ctx.quadraticCurveTo(prevX, prevY, (prevX + x) * 0.5, (prevY + y) * 0.5);
        }
      }
      ctx.strokeStyle = "rgba(255, 255, 255, 0.85)";
      ctx.lineWidth = 1;
      ctx.stroke();
    };

    if (prefersReducedMotion) {
      drawSnowbank();
      return () => {
        resizeObserver?.disconnect();
        window.removeEventListener("pointermove", handlePointerMove);
        window.removeEventListener("blur", handlePointerLeave);
      };
    }

    const tick = (now: number) => {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      if (!document.hidden && cols > 4) {
        for (let i = 1; i < cols - 1; i++) {
          const env = edgeEnvelope(i, cols);
          const cap = targets[i] ?? maxDepth * env;
          if (heights[i]! < cap) {
            heights[i] = Math.min(cap, heights[i]! + (0.45 + Math.random() * 0.65) * dt * env);
          }
        }

        const smoothed = new Float32Array(cols);
        smoothed[0] = 0;
        smoothed[cols - 1] = 0;
        for (let i = 1; i < cols - 1; i++) {
          smoothed[i] = heights[i]! * 0.84 + (heights[i - 1]! + heights[i + 1]!) * 0.08;
        }
        heights = smoothed;

        if (pointerActive) {
          const wipeRadius = 26;
          const speedHint = Math.min(3.5, 1 + Math.abs(pointerX - prevPointerX) * 0.08);
          const minCol = Math.max(1, Math.floor((pointerX - wipeRadius) / colWidth));
          const maxCol = Math.min(cols - 2, Math.ceil((pointerX + wipeRadius) / colWidth));

          for (let i = minCol; i <= maxCol; i++) {
            const colCenterX = i * colWidth + colWidth * 0.5;
            const dx = Math.abs(colCenterX - pointerX);
            if (dx >= wipeRadius) continue;

            const norm = 1 - dx / wipeRadius;
            const carveProfile = norm * norm;
            const allowedRemaining = Math.max(0, (1 - carveProfile) * maxDepth * 0.35);
            const currentH = heights[i]!;

            if (currentH > allowedRemaining) {
              const nextH = Math.max(0, allowedRemaining * 0.45);
              const removed = currentH - nextH;
              heights[i] = nextH;

              if (removed > 0.35 && particles.length < 90 && Math.random() < 0.45 * speedHint) {
                const dirSign = pointerX >= prevPointerX ? 1 : -1;
                const spreadAngle = -Math.PI / 2 + (Math.random() - 0.5) * 1.9;
                const speed = 26 + Math.random() * 68;
                particles.push({
                  x: colCenterX + (Math.random() - 0.5) * 4,
                  y: baselineY - nextH - 1,
                  vx: Math.cos(spreadAngle) * speed + dirSign * (10 + Math.random() * 20),
                  vy: Math.sin(spreadAngle) * speed - Math.random() * 22,
                  radius: 0.9 + Math.random() * 1.5,
                  alpha: 0.85,
                  life: 0,
                  maxLife: 0.38 + Math.random() * 0.45,
                });
              }
            }
          }
          prevPointerX = pointerX;
        }

        drawSnowbank();

        for (let pIdx = particles.length - 1; pIdx >= 0; pIdx--) {
          const p = particles[pIdx]!;
          p.life += dt;
          if (p.life >= p.maxLife) {
            particles.splice(pIdx, 1);
            continue;
          }
          p.vy += 120 * dt;
          p.x += p.vx * dt;
          p.y += p.vy * dt;
          const fade = 1 - p.life / p.maxLife;

          ctx.beginPath();
          ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(235, 245, 255, ${(p.alpha * fade).toFixed(2)})`;
          ctx.fill();
        }
      }

      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);

    return () => {
      cancelAnimationFrame(rafId);
      resizeObserver?.disconnect();
      window.removeEventListener("pointermove", handlePointerMove);
      window.removeEventListener("blur", handlePointerLeave);
    };
  }, [maxDepth, cornerInset, snowEnabled]);

  if (!snowEnabled) return null;

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="pointer-events-none absolute -top-[28px] left-0 z-20"
    />
  );
}

export default SnowCap;
