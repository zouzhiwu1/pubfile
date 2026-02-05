import os
import time
import random
import argparse
from pydub import AudioSegment
from pydub.playback import _play_with_simpleaudio
from threading import Event
from pynput import keyboard

# 全局状态控制：用于处理暂停逻辑
pause_event = Event()
pause_event.set()  # 初始状态为播放

def play_audio(filepath, repeat, interval):
    """
    加载并播放单个音频文件，支持中途暂停
    """
    if not os.path.exists(filepath):
        print(f"⚠️ 跳过：找不到文件 {filepath}")
        return

    sound = AudioSegment.from_file(filepath, format="mp3")
    
    for i in range(repeat):
        play_obj = _play_with_simpleaudio(sound)
        
        while play_obj.is_playing():
            # 检查是否按下了暂停
            if not pause_event.is_set():
                play_obj.stop()
                # 循环等待，直到用户再次按下空格
                while not pause_event.is_set():
                    time.sleep(0.1)
                # 恢复后从头播放当前这一遍
                play_obj = _play_with_simpleaudio(sound)
            time.sleep(0.1)
            
        # 单词内重复的间隔
        if i < repeat - 1:
            time.sleep(interval)

def on_press(key):
    """
    键盘监听：空格键切换暂停/继续
    """
    try:
        if key.char == ' ':
            if pause_event.is_set():
                pause_event.clear()
                print("\n[ 已暂停 ]")
            else:
                pause_event.set()
                print("\n[ 继续播报 ]")
    except AttributeError:
        pass

def main():
    parser = argparse.ArgumentParser(description="日语单词本地音频播报工具")
    parser.add_argument("--dir", default="japanese_words_audio", help="音频文件夹路径")
    parser.add_argument("--repeat", type=int, default=1, help="每个单词重复播放次数")
    parser.add_argument("--interval", type=float, default=1.5, help="单词之间的停顿时间")
    parser.add_argument("--mode", default="sequential", choices=["sequential", "random"], help="播放模式")
    args = parser.parse_args()

    if not os.path.exists(args.dir):
        print(f"❌ 错误：文件夹 '{args.dir}' 不存在！请先运行下载脚本。")
        return

    # 获取所有 mp3 文件
    files = [f for f in os.listdir(args.dir) if f.endswith(".mp3")]
    
    if not files:
        print(f"❌ 文件夹 '{args.dir}' 中没有音频文件。")
        return

    # 模式选择
    if args.mode == "random":
        random.shuffle(files)
    else:
        files.sort()

    # 启动键盘监听线程
    listener = keyboard.Listener(on_press=on_press)
    listener.start()

    print(f"🎧 开始播放 | 模式: {args.mode} | 总数: {len(files)}")
    print("💡 操作提示：按 [空格] 暂停/继续，按 [Ctrl+C] 退出程序")
    print("-" * 40)

    try:
        for f in files:
            # 格式化显示：把文件名中的下划线换成箭头
            display_text = f.replace(".mp3", "").replace("_", " -> ")
            print(f"正在播放: {display_text}")
            
            file_path = os.path.join(args.dir, f)
            play_audio(file_path, args.repeat, args.interval)
            
            # 单词之间的停顿
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n👋 播放已手动结束")

if __name__ == "__main__":
    main()