"""
Test Audio Generator
Creates a simple synthetic WAV file for testing the API.
Run this script to generate test_audio.wav before testing.
"""

import wave
import struct
import math


def generate_test_wav(filename: str = "test_audio.wav", duration: int = 3, freq: int = 440):
    """
    Generate a simple sine wave WAV file for API testing.

    Args:
        filename: Output file name
        duration: Duration in seconds
        freq: Frequency in Hz (440 = A note)
    """
    sample_rate = 22050  # samples per second
    n_samples = sample_rate * duration
    amplitude = 32767    # max for 16-bit audio

    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)       # Mono
        wav_file.setsampwidth(2)       # 16-bit
        wav_file.setframerate(sample_rate)

        for i in range(n_samples):
            # Simple sine wave
            value = int(amplitude * math.sin(2 * math.pi * freq * i / sample_rate))
            wav_file.writeframes(struct.pack('<h', value))

    print(f"✅ Test audio generated: {filename} ({duration}s, {freq}Hz)")


if __name__ == "__main__":
    generate_test_wav()
