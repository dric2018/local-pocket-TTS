from src.__init__ import logger
from config import CFG
import os.path as osp
from pocket_tts import TTSModel
import scipy.io.wavfile

if __name__ == "__main__":
    tts_model = TTSModel.load_model()

    voice_state = tts_model.get_state_for_audio_prompt(
        "alba"  # One of the pre-made voices, see above
        # You can also use any voice file you have locally or from Hugging Face:
        # "./some_audio.wav"
        # or "hf://kyutai/tts-voices/expresso/ex01-ex02_default_001_channel2_198s.wav"
    )
    txt = input(">>  ")
    if not txt:
        txt = "Hello world, this is a test."
    logger.info(f"Text: {txt}")
    
    audio = tts_model.generate_audio(voice_state, txt)
    # Audio is a 1D torch tensor containing PCM data.
    scipy.io.wavfile.write(osp.join(CFG.OUTPUT_DATA_DIR, "output.wav"), tts_model.sample_rate, audio.numpy())

    print(f"Generated audio shape: {audio.shape}")
    print(f"Audio duration: {audio.shape[-1] / tts_model.sample_rate:.2f} seconds")