import { useState, useEffect, useRef } from 'react';

export function useCanvasSize(aspectRatio: number) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 1000, height: Math.round(1000 / aspectRatio) });

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const obs = new ResizeObserver(entries => {
      const { width } = entries[0].contentRect;
      if (width > 0) {
        setSize({ width: Math.round(width), height: Math.round(width / aspectRatio) });
      }
    });

    obs.observe(el);
    const { width } = el.getBoundingClientRect();
    if (width > 0) {
      setSize({ width: Math.round(width), height: Math.round(width / aspectRatio) });
    }

    return () => obs.disconnect();
  }, [aspectRatio]);

  return { containerRef, ...size };
}
