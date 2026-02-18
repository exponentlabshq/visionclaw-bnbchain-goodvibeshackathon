"""Gate 9: Verify microphone capture and speaker output."""
import sys
import numpy as np
import sounddevice as sd

RATE = 24000

print("[INFO] Recording 2s of mic audio — say something...")
try:
    audio = sd.rec(int(2 * RATE), samplerate=RATE, channels=1, dtype="int16")
    sd.wait()
except Exception as e:
    print(f"Gate 9 FAILED: Microphone error: {e}")
    print('Fix: open "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone"')
    sys.exit(1)

rms = float(np.sqrt(np.mean(audio.astype(np.float32) ** 2)))
print(f"[OK] Recorded {len(audio)} samples | RMS: {rms:.1f}")
if rms < 5:
    print("[WARN] Very low signal — mic may be muted. Check System Settings > Microphone.")

# Play 440 Hz tone to verify speaker
print("[INFO] Playing 440 Hz test tone (0.5s)...")
t    = np.linspace(0, 0.5, int(0.5 * RATE), endpoint=False)
tone = (np.sin(2 * np.pi * 440 * t) * 16000).astype(np.int16).reshape(-1, 1)
try:
    sd.play(tone, samplerate=RATE)
    sd.wait()
    print("[OK] Speaker tone played.")
except Exception as e:
    print(f"Gate 9 FAILED: Speaker error: {e}")
    sys.exit(1)

print("Gate 9 PASSED. Audio I/O confirmed.")
