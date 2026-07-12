import sys
import time
import shutil
import os

try:
    from pygame import mixer
    PYGAME_AVAILABLE = True
except ImportError:
    print("Note: pygame not installed. Install with: pip install pygame")
    PYGAME_AVAILABLE = False
    sys.exit(1)

AUDIO_FILE_PATH = "main.mp3"

word_sync_data = [
    ("Maine", 0.32), ("dhalna", 0.78), ("tere", 1.48), ("rang", 2.06), ("mein", 2.70), ("hai", 3.00), ("sada", 3.38),
    ("Tu", 4.66), ("chaand", 5.00), ("hai", 5.62), ("ek", 6.14), ("dhadakta", 6.30), ("hua", 7.28),
    ("Chori", 8.48), ("se", 9.12), ("mujhko", 9.42), ("hi", 10.10), ("takta", 10.38), ("hua", 11.10),
    ("Seene", 12.28), ("se", 13.00), ("lag", 13.26), ("ke", 13.60), ("chamakta", 13.98), ("hua", 14.96),
    ("Meri", 15.68), ("jannat", 16.14), ("ka", 16.91), ("rasta,", 17.11), ("tu", 18.59), ("hi", 18.83), ("tu", 19.05), ("hua", 19.33),
    ("Tu", 20.03), ("agar", 20.53), ("meri,", 21.45), ("yeh", 22.39), ("hawayein", 22.65), ("teri", 23.37),
    ("Tu", 23.85), ("agar", 24.37), ("meri,", 25.29), ("saari", 26.21), ("raahein", 26.71), ("teri", 27.19),
    ("Tu", 27.69), ("agar", 28.23), ("meri,", 29.11), ("main", 30.33), ("hoon", 30.87), ("tera", 31.33),
]

lines_structure = [
    {"words": [0, 1, 2, 3, 4, 5, 6], "text": "Maine dhalna tere rang mein hai sada", "emoji": "🎨"},
    {"words": [7, 8, 9, 10, 11, 12], "text": "Tu chaand hai ek dhadakta hua", "emoji": "🌙"},
    {"words": [13, 14, 15, 16, 17, 18], "text": "Chori se mujhko hi takta hua", "emoji": "👁️"},
    {"words": [19, 20, 21, 22, 23, 24], "text": "Seene se lag ke chamakta hua", "emoji": "✨"},
    {"words": [25, 26, 27, 28, 29, 30, 31, 32], "text": "Meri jannat ka rasta, tu hi tu hua", "emoji": "🛤️"},
    {"words": [33, 34, 35, 36, 37, 38], "text": "Tu agar meri, yeh hawayein teri", "emoji": "💨"},
    {"words": [39, 40, 41, 42, 43, 44], "text": "Tu agar meri, saari raahein teri", "emoji": "🛤️"},
    {"words": [45, 46, 47, 48, 49, 50], "text": "Tu agar meri, main hoon tera", "emoji": "💑"},
]

TOTAL_DURATION = 35  
MAX_VISIBLE_LINES = 4
TYPE_SPEED = 0.08  

EMOJI_CHARS = ["🎨", "🌙", "👁️", "✨", "🛤️", "💨", "🛤️", "💑"]

CLEAR = "\033[2J\033[H"


def check_audio_file(filepath):
    """Check if audio file exists."""
    if not os.path.exists(filepath):
        print(f"\nError: Audio file not found: {filepath}")
        print("Please update AUDIO_FILE_PATH in the code.")
        return False
    return True


def init_audio(filepath):
    """Initialize and play audio file."""
    mixer.init()
    mixer.music.load(filepath)
    mixer.music.play()
    print(f"\nPlaying: {filepath}")
    time.sleep(0.1)  


def get_audio_time():
    """Get current playback position in seconds."""
    return mixer.music.get_pos() / 1000.0  


def render(visible_lines, elapsed):
    """Redraw the terminal frame."""
    cols = shutil.get_terminal_size((80, 24)).columns
    sys.stdout.write(CLEAR)

    header = "Gehra Hua - Dhurandar  [{:05.2f}s]  ♫".format(elapsed)
    sys.stdout.write(header.center(cols) + "\n")
    sys.stdout.write(("-" * min(cols, 50)).center(cols) + "\n\n")

    for line, emoji in visible_lines:
        display = "{0}  {1}  {0}".format(emoji, line)
        sys.stdout.write(display.center(cols) + "\n")

    sys.stdout.write("\n")
    sys.stdout.flush()


def get_next_word_time(current_word_idx):
    """Get the timestamp of the next word."""
    if current_word_idx + 1 < len(word_sync_data):
        return word_sync_data[current_word_idx + 1][1]
    return word_sync_data[current_word_idx][1] + 2.0


def main():
    if not check_audio_file(AUDIO_FILE_PATH):
        sys.exit(1)
    
    init_audio(AUDIO_FILE_PATH)
    
    time.sleep(0.2)
    
    word_progress = {i: {"chars_typed": 0, "complete": False} for i in range(len(word_sync_data))}

    try:
        while True:
            elapsed = get_audio_time()
            
            if elapsed > TOTAL_DURATION + 2 or not mixer.music.get_busy():
                break

            for word_idx, (word_text, word_time) in enumerate(word_sync_data):
                if elapsed >= word_time:
                    next_word_time = get_next_word_time(word_idx)
                    type_duration = min(next_word_time - word_time - 0.05, len(word_text) * TYPE_SPEED)
                    type_duration = max(type_duration, 0.15)
                    
                    time_into_word = elapsed - word_time
                    progress = min(1.0, time_into_word / type_duration)
                    target_chars = int(progress * len(word_text))
                    
                    word_progress[word_idx]["chars_typed"] = max(word_progress[word_idx]["chars_typed"], target_chars)
                    
                    if word_progress[word_idx]["chars_typed"] >= len(word_text):
                        word_progress[word_idx]["complete"] = True
                        word_progress[word_idx]["chars_typed"] = len(word_text)

            visible_lines = []
            
            for line_idx, line_info in enumerate(lines_structure):
                line_word_indices = line_info["words"]
                first_word_time = word_sync_data[line_word_indices[0]][1]
                
                if elapsed >= first_word_time:
                    line_words_display = []
                    
                    for word_idx in line_word_indices:
                        word_text = word_sync_data[word_idx][0]
                        chars_typed = word_progress[word_idx]["chars_typed"]
                        
                        if chars_typed > 0:
                            displayed_word = word_text[:chars_typed]
                            line_words_display.append(displayed_word)
                    
                    if line_words_display:
                        emoji = line_info.get("emoji", "✨")
                        visible_lines.append((" ".join(line_words_display), emoji))
            
            if len(visible_lines) > MAX_VISIBLE_LINES:
                visible_lines = visible_lines[-MAX_VISIBLE_LINES:]

            render(visible_lines, elapsed)
            time.sleep(0.02)  # ~50 fps

    except KeyboardInterrupt:
        mixer.music.stop()
        print("\n\nStopped.")
        return

    mixer.music.stop()
    print("\nDone.\n")


if __name__ == "__main__":
    main()