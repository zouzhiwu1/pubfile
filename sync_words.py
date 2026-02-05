import os
import time
import argparse
import pykakasi
from gtts import gTTS

def get_reading(text: str) -> str:
    kakasi = pykakasi.kakasi()
    kakasi.setMode("H", "H")
    kakasi.setMode("K", "H")
    kakasi.setMode("J", "H")
    conv = kakasi.getConverter()
    return conv.do(text)

def sync_audio_files(filepath: str, output_dir: str = "japanese_words_audio"):
    # 关键修复：确保使用的是传入的 filepath
    if not os.path.exists(filepath):
        print(f"❌ 错误：找不到文件 {filepath}") 
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    with open(filepath, "r", encoding="utf-8") as f:
        words = [line.strip() for line in f if line.strip()]

    print(f"开始同步 {filepath} 中的单词...")
    for word in words:
        reading = get_reading(word)
        safe_word = "".join(c for c in word if c not in r'\/:*?"<>|')
        file_path = os.path.join(output_dir, f"{safe_word}.mp3")

        if not os.path.exists(file_path):
            print(f"下载中: {word}")
            tts = gTTS(text=word, lang="ja")
            tts.save(file_path)
            time.sleep(0.5)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="同步音频")
    # 这里的 default 只是当你“不输入参数”时才生效
    parser.add_argument("--file", type=str, default="words.txt")
    args = parser.parse_args()

    # 这里的 args.file 才会接收你命令行输入的 ./lesson1/words.txt
    sync_audio_files(args.file)