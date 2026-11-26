import { useEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
export function AudioControl() {
  const context = useRef<AudioContext | null>(null);
  const [enabled, setEnabled] = useState(false);
  useEffect(
    () => () => {
      void context.current?.close();
    },
    [],
  );
  async function toggle() {
    if (context.current) {
      await context.current.close();
      context.current = null;
      setEnabled(false);
      return;
    }
    const audio = new AudioContext();
    context.current = audio;
    for (const frequency of [55, 82.41, 110.2]) {
      const oscillator = audio.createOscillator();
      const gain = audio.createGain();
      oscillator.frequency.value = frequency;
      gain.gain.setValueAtTime(0, audio.currentTime);
      gain.gain.linearRampToValueAtTime(0.012, audio.currentTime + 0.6);
      oscillator.connect(gain).connect(audio.destination);
      oscillator.start();
    }
    await audio.resume();
    setEnabled(true);
  }
  return (
    <button
      className="sound"
      aria-label="Ambient sound"
      aria-pressed={enabled}
      onClick={toggle}
    >
      <Icon name={enabled ? "sound" : "muted"} />
      SOUND {enabled ? "ON" : "OFF"}
    </button>
  );
}
