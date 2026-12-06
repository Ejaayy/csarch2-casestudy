import { useEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
import musicUrl from "../../Pixel Adventure.mp3";

export function AudioControl() {
  const music = useRef<HTMLAudioElement | null>(null);
  const [enabled, setEnabled] = useState(false);
  useEffect(() => {
    const audio = music.current;
    return () => audio?.pause();
  }, []);

  async function toggle() {
    const audio = music.current;
    if (!audio) return;
    if (!audio.paused) {
      audio.pause();
      return;
    }
    audio.volume = 0.08;
    try {
      await audio.play();
    } catch {
      if (audio.paused) setEnabled(false);
    }
  }
  return (
    <>
      <audio
        ref={music}
        src={musicUrl}
        loop
        preload="none"
        onPlay={() => setEnabled(true)}
        onPause={() => setEnabled(false)}
        onError={() => setEnabled(false)}
      />
      <button
        className="sound"
        aria-label="Background music"
        aria-pressed={enabled}
        onClick={toggle}
      >
        <Icon name={enabled ? "sound" : "muted"} />
        SOUND {enabled ? "ON" : "OFF"}
      </button>
    </>
  );
}
