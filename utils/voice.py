from faster_whisper import WhisperModel
import pyaudio
import wave

def record_audio(file_path):
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
    frames = []

    print("Recording...")

    try:
        while True:
            data = stream.read(1024)
            frames.append(data)
    except KeyboardInterrupt:
        print("Recording stopped.")

    p.terminate()

    wf = wave.open(file_path, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
    wf.setframerate(16000)
    wf.writeframes(b''.join(frames))
    wf.close()

def capture_and_convert_voice_to_text(audio_file: str | None = None) -> str:

    audio_file = "./audio.wav" if not audio_file else audio_file
    record_audio(audio_file)

    model = WhisperModel("tiny", device="cpu", compute_type="float32")
    segments, info = model.transcribe(audio_file, beam_size=5, language="en")
    return " ".join([segment.text for segment in segments])

if __name__ == "__main__":
    text = capture_and_convert_voice_to_text()
    print(text)