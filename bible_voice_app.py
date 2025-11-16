import json
import os
import re
from collections import OrderedDict

BIBLE_BOOKS_DIR = "bible_books"

class BookCache:
    """A simple LRU (Least Recently Used) cache for storing Bible book data."""
    def __init__(self, max_size=3):
        self.cache = OrderedDict()
        self.max_size = max_size

    def get(self, book_name):
        """Get book from cache or load from file"""
        # The book_name should be the filename, e.g., "John.json"
        if book_name in self.cache:
            # Move to end (most recently used)
            self.cache.move_to_end(book_name)
            return self.cache[book_name]

        # Load from file
        data = self.load_from_file(book_name)
        if data:
            self.cache[book_name] = data

            # Remove oldest if cache full
            if len(self.cache) > self.max_size:
                self.cache.popitem(last=False)

        return data

    def load_from_file(self, filename):
        """Load JSON file from bible_books/"""
        filepath = os.path.join(BIBLE_BOOKS_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Bible book file not found at {filepath}")
            return None
        except json.JSONDecodeError:
            print(f"Error: Could not decode JSON from {filepath}")
            return None

# Example usage (for testing purposes, will be integrated later)
if __name__ == '__main__':
    cache = BookCache()
    genesis_data = cache.get("Genesis.json")
    if genesis_data:
        print(f"Loaded '{genesis_data['book']}' successfully.")

    john_data = cache.get("John.json")
    if john_data:
        print(f"Loaded '{john_data['book']}' successfully.")

    exodus_data = cache.get("Exodus.json")
    if exodus_data:
        print(f"Loaded '{exodus_data['book']}' successfully.")

    # At this point, Genesis, John, and Exodus are in the cache.
    # Accessing Genesis again should make it the most recently used.
    genesis_data_cached = cache.get("Genesis.json")
    if genesis_data_cached:
        print(f"Loaded '{genesis_data_cached['book']}' from cache.")

    # Loading a fourth book should evict the least recently used (John).
    revelation_data = cache.get("Revelation.json")
    if revelation_data:
        print(f"Loaded '{revelation_data['book']}' successfully.")

    print("Current cache contents:", list(cache.cache.keys()))

class BibleParser:
    """Parses spoken text to identify a Bible reference."""
    def __init__(self):
        self.number_words = self._build_number_words()
        self.valid_books = self._load_valid_books()
        self.book_aliases = self._build_book_aliases()
        self.patterns = self._build_regex_patterns()

    def _build_number_words(self):
        words = {
            "one": "1", "first": "1", "two": "2", "second": "2", "three": "3", "third": "3",
            "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"
        }
        # Add numbers 11-150 for chapters/verses
        # This is a simplified version for now. A more robust solution might be needed.
        for i in range(11, 151):
            words[str(i)] = str(i)
        return words

    def _load_valid_books(self):
        try:
            with open(os.path.join(BIBLE_BOOKS_DIR, "Books.json"), 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _build_book_aliases(self):
        aliases = {}
        for book in self.valid_books:
            # "Genesis" -> "genesis"
            aliases[book.lower()] = book
            # "Song of Solomon" -> "songofsolomon"
            aliases[book.lower().replace(" ", "")] = book

        # Manual aliases for common variations
        aliases["genisis"] = "Genesis"
        aliases["psalm"] = "Psalms"
        aliases["psalms"] = "Psalms"
        aliases["first john"] = "1 John"
        aliases["1 john"] = "1 John"
        aliases["one john"] = "1 John"
        aliases["second john"] = "2 John"
        aliases["2 john"] = "2 John"
        aliases["two john"] = "2 John"
        aliases["third john"] = "3 John"
        aliases["3 john"] = "3 John"
        aliases["three john"] = "3 John"
        aliases["first corinthians"] = "1 Corinthians"
        aliases["1 corinthians"] = "1 Corinthians"
        aliases["second corinthians"] = "2 Corinthians"
        aliases["2 corinthians"] = "2 Corinthians"
        # ... add more as needed
        return aliases

    def _build_regex_patterns(self):
        return [
            # Pattern 1: "John 3 16" or "1 John 3 16"
            re.compile(r'(\d?\s?[a-zA-Z\s]+?)\s+(\d+)\s+(\d+)'),
            # Pattern 2: "Genesis chapter 1 verse 1"
            re.compile(r'(\d?\s?[a-zA-Z\s]+?)\s+chapter\s+(\d+)\s+verse\s+(\d+)'),
            # Pattern 3: "John 3:16"
            re.compile(r'(\d?\s?[a-zA-Z\s]+?)\s+(\d+):(\d+)'),
        ]

    def convert_number_words(self, text):
        for word, num in self.number_words.items():
            text = text.replace(word, num)
        return text

    def normalize_book_name(self, spoken_name):
        """Map spoken book name to correct JSON filename"""
        spoken_name = spoken_name.lower().strip()
        # Direct match: "genesis" -> "Genesis"
        canonical_name = self.book_aliases.get(spoken_name)
        if canonical_name:
            # "1 John" -> "1John.json"
            return canonical_name.replace(" ", "") + ".json"

        # Handle cases like "first john" -> "1 John"
        parts = spoken_name.split()
        if len(parts) > 1:
            if parts[0] in ["1st", "first", "1"]:
                book_part = " ".join(parts[1:])
                return "1" + book_part.title().replace(" ", "") + ".json"
            if parts[0] in ["2nd", "second", "2"]:
                book_part = " ".join(parts[1:])
                return "2" + book_part.title().replace(" ", "") + ".json"
            if parts[0] in ["3rd", "third", "3"]:
                 book_part = " ".join(parts[1:])
                 return "3" + book_part.title().replace(" ", "") + ".json"

        return None

    def parse_reference(self, text):
        text = self.convert_number_words(text.lower().strip())

        for pattern in self.patterns:
            match = pattern.search(text)
            if match:
                groups = match.groups()
                book_name_spoken = groups[0].strip()
                chapter = int(groups[1])
                verse = int(groups[2])

                filename = self.normalize_book_name(book_name_spoken)
                if filename:
                    # Return a structured result
                    return {"filename": filename, "chapter": chapter, "verse": verse}
        return None

class BibleAppBackend:
    def __init__(self):
        self.cache = BookCache()
        self.parser = BibleParser()

    def get_verse(self, reference_text):
        parsed_ref = self.parser.parse_reference(reference_text)
        if not parsed_ref:
            return {"error": "Could not parse the reference."}

        book_data = self.cache.get(parsed_ref["filename"])
        if not book_data:
            return {"error": f"Book '{parsed_ref['filename']}' not found."}

        try:
            # Chapter and verse are strings in the JSON
            chapter_str = str(parsed_ref["chapter"])
            verse_str = str(parsed_ref["verse"])

            # Find chapter
            target_chapter = next((c for c in book_data["chapters"] if c["chapter"] == chapter_str), None)
            if not target_chapter:
                return {"error": f"Chapter {chapter_str} not found in {book_data['book']}."}

            # Find verse
            target_verse = next((v for v in target_chapter["verses"] if v["verse"] == verse_str), None)
            if not target_verse:
                return {"error": f"Verse {verse_str} not found in Chapter {chapter_str} of {book_data['book']}."}

            return {
                "book": book_data['book'],
                "chapter": chapter_str,
                "verse": verse_str,
                "text": target_verse['text']
            }

        except (StopIteration, KeyError):
            return {"error": "Invalid Bible data structure."}

import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
import queue
from collections import deque
from screeninfo import get_monitors

def get_second_screen_geometry():
    """
    Detects if a second monitor is available and returns a geometry string
    for positioning a window on it. Returns None if only one monitor is found.
    """
    monitors = get_monitors()
    if len(monitors) > 1:
        second_monitor = monitors[1]
        return f"{second_monitor.width}x{second_monitor.height}+{second_monitor.x}+0"
    return None

class ProjectionWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Projection")
        self.window.configure(bg="black")

        geometry = get_second_screen_geometry()
        if geometry:
            self.window.geometry(geometry)
            self.window.attributes('-fullscreen', True)
        else:
            self.window.attributes('-fullscreen', True)

        self.reference_label = tk.Label(self.window, text="", font=("Arial", 50, "bold"), bg="black", fg="white")
        self.reference_label.pack(pady=(50, 20))

        self.text_label = tk.Label(self.window, text="", font=("Arial", 70, "bold"), bg="black", fg="white", wraplength=self.window.winfo_screenwidth() - 100, justify="center")
        self.text_label.pack(expand=True, fill=tk.BOTH, padx=50)

        self.window.bind("<Escape>", lambda e: self.close())
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        self.on_close_callback = None

    def update_verse(self, reference, text):
        self.reference_label.config(text=reference)
        self.text_label.config(text=text)

    def set_on_close(self, callback):
        self.on_close_callback = callback

    def close(self):
        if self.on_close_callback:
            self.on_close_callback()
        self.window.destroy()

class VoiceBibleApp:
    """The main application class for the VoiceBible GUI."""
    def __init__(self, root):
        self.root = root
        self.root.title("VoiceBible - Control Panel")
        self.root.geometry("900x700")
        self.root.configure(bg="#F5F5F5")

        self.backend = BibleAppBackend()
        self.whisper_model = None
        self.is_recording = False
        self.audio_data = []
        self.q = queue.Queue()
        self.projection_window = None
        self.current_verse_ref = None
        self.history = deque(maxlen=10)

        self._create_widgets()
        self.root.after(100, self.process_queue)
        self.root.bind("<F11>", lambda e: self.toggle_projection())

        self.update_status("Loading speech model...", "orange")
        threading.Thread(target=self._load_whisper_model, daemon=True).start()

    def _load_whisper_model(self):
        try:
            self.whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
            self.q.put(("model_loaded", None))
        except Exception as e:
            self.q.put(("model_error", str(e)))

    def process_queue(self):
        try:
            message_type, data = self.q.get_nowait()
            if message_type == "model_loaded":
                self.update_status("Ready", "green")
                self.listen_button.config(state=tk.NORMAL)
            elif message_type == "model_error":
                self.update_status(f"Error loading model: {data}", "red")
                messagebox.showerror("Model Error", f"Could not load the speech model: {data}")
            elif message_type == "transcription_result":
                self._display_verse(data)
                self.update_status("Ready", "green")
            elif message_type == "transcription_error":
                self.update_status(f"Error: {data}", "red")
            elif message_type == "update_status":
                message, color = data
                self.update_status(message, color)
            elif message_type == "processing_done":
                self.listen_button.config(state=tk.NORMAL, bg="#4A90E2")
                self.update_status("Ready", "green")
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_queue)

    def _create_widgets(self):
        main_frame = tk.Frame(self.root, bg="#F5F5F5", padx=10, pady=10)
        main_frame.pack(expand=True, fill=tk.BOTH)

        top_frame = tk.Frame(main_frame, bg="#F5F5F5")
        top_frame.pack(fill=tk.X, pady=5)

        self.listen_button = tk.Button(top_frame, text="Listen 🎤", command=self.on_listen, bg="#4A90E2", fg="white", font=("Arial", 12), state=tk.DISABLED)
        self.listen_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = tk.Button(top_frame, text="Stop", command=self.on_stop, font=("Arial", 12))
        self.stop_button.pack(side=tk.LEFT, padx=5)

        self.project_mode_button = tk.Button(top_frame, text="Project Mode", command=self.toggle_projection, font=("Arial", 12))
        self.project_mode_button.pack(side=tk.LEFT, padx=5)

        self.status_label = tk.Label(main_frame, text="Status: Ready", anchor="w", bg="#F5F5F5", fg="green", font=("Arial", 12))
        self.status_label.pack(fill=tk.X, pady=5)

        self.verse_display = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, font=("Arial", 16), borderwidth=2, relief="groove")
        self.verse_display.pack(expand=True, fill=tk.BOTH, pady=5)
        self.verse_display.insert(tk.END, "Your verse will appear here.")

        nav_frame = tk.Frame(main_frame, bg="#F5F5F5")
        nav_frame.pack(fill=tk.X, pady=5)

        self.prev_button = tk.Button(nav_frame, text="← Previous", command=self.on_prev, font=("Arial", 12))
        self.prev_button.pack(side=tk.LEFT, padx=5)

        self.next_button = tk.Button(nav_frame, text="Next →", command=self.on_next, font=("Arial", 12))
        self.next_button.pack(side=tk.LEFT, padx=5)

        self.clear_button = tk.Button(nav_frame, text="Clear", command=self.on_clear, font=("Arial", 12))
        self.clear_button.pack(side=tk.LEFT, padx=5)

        search_frame = tk.Frame(main_frame, bg="#F5F5F5")
        search_frame.pack(fill=tk.X, pady=5)

        tk.Label(search_frame, text="Manual Search:", bg="#F5F5F5", font=("Arial", 12)).pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, font=("Arial", 12), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_button = tk.Button(search_frame, text="Go", command=self.on_manual_search, font=("Arial", 12))
        self.search_button.pack(side=tk.LEFT, padx=5)

        history_container = tk.Frame(main_frame, bg="#F5F5F5")
        history_container.pack(fill=tk.X, pady=5)
        tk.Label(history_container, text="History:", bg="#F5F5F5", font=("Arial", 12)).pack(side=tk.LEFT, anchor='nw')
        self.history_frame = tk.Frame(history_container, bg="#F5F5F5")
        self.history_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def on_listen(self):
        if self.is_recording:
            return

        self.is_recording = True
        self.audio_data = []
        self.update_status("Listening...", "orange")
        self.listen_button.config(state=tk.DISABLED, bg="red")

        threading.Thread(target=self._record_audio, daemon=True).start()

    def _record_audio(self):
        samplerate = 16000
        duration = 5

        def callback(indata, frames, time, status):
            if self.is_recording:
                self.audio_data.append(indata.copy())

        try:
            with sd.InputStream(callback=callback, samplerate=samplerate, channels=1, dtype='float32'):
                for _ in range(duration * 10):
                    if not self.is_recording:
                        break
                    sd.sleep(100)
        except Exception as e:
            self.q.put(("transcription_error", f"Microphone error: {e}"))
            return

        self.is_recording = False
        if self.audio_data:
            audio_np = np.concatenate(self.audio_data, axis=0).flatten()
            self.q.put(("update_status", ("Processing...", "orange")))
            threading.Thread(target=self._process_audio, args=(audio_np,), daemon=True).start()
        else:
            self.q.put(("processing_done", None))

    def on_stop(self):
        if self.is_recording:
            self.is_recording = False

    def _process_audio(self, audio_np):
        try:
            segments, info = self.whisper_model.transcribe(audio_np, language="en")
            transcribed_text = " ".join([segment.text for segment in segments]).strip()

            if not transcribed_text:
                self.q.put(("transcription_error", "Could not understand. Please try again."))
                return

            self.q.put(("update_status", (f"Detected: {transcribed_text}", "#333333")))
            result = self.backend.get_verse(transcribed_text)
            self.q.put(("transcription_result", result))

        except Exception as e:
            self.q.put(("transcription_error", f"Processing error: {e}"))
        finally:
            self.q.put(("processing_done", None))

    def toggle_projection(self):
        if not self.projection_window:
            self.projection_window = ProjectionWindow(self.root)
            self.projection_window.set_on_close(self._handle_projection_close)
            self.project_mode_button.config(text="Exit Projection")
            # If a verse is already displayed, show it on the projection window
            current_text = self.verse_display.get("1.0", tk.END).strip()
            if current_text and '\n' in current_text:
                reference, text = current_text.split('\n\n', 1)
                self.projection_window.update_verse(reference, text)
        else:
            self.projection_window.close()
            self.projection_window = None
            self.project_mode_button.config(text="Project Mode")

    def _handle_projection_close(self):
        self.projection_window = None
        self.project_mode_button.config(text="Project Mode")

    def on_prev(self):
        if not self.current_verse_ref:
            return

        book = self.current_verse_ref['book']
        chapter = int(self.current_verse_ref['chapter'])
        verse = int(self.current_verse_ref['verse'])

        verse -= 1

        if verse < 1:
            chapter -= 1
            if chapter < 1:
                messagebox.showinfo("Navigation", f"Beginning of {book}")
                return
            # Find the last verse of the new chapter
            book_data = self.backend.cache.get(book.replace(" ", "") + ".json")
            if book_data:
                target_chapter = next((c for c in book_data["chapters"] if c["chapter"] == str(chapter)), None)
                if target_chapter:
                    verse = len(target_chapter['verses'])

        self.on_manual_search_nav(book, chapter, verse)

    def on_next(self):
        if not self.current_verse_ref:
            return

        book = self.current_verse_ref['book']
        chapter = int(self.current_verse_ref['chapter'])
        verse = int(self.current_verse_ref['verse'])

        verse += 1

        # Check if the new verse exists
        book_data = self.backend.cache.get(book.replace(" ", "") + ".json")
        if book_data:
            target_chapter = next((c for c in book_data["chapters"] if c["chapter"] == str(chapter)), None)
            if not target_chapter or verse > len(target_chapter['verses']):
                chapter += 1
                verse = 1
                # Check if new chapter exists
                new_target_chapter = next((c for c in book_data["chapters"] if c["chapter"] == str(chapter)), None)
                if not new_target_chapter:
                    messagebox.showinfo("Navigation", f"End of {book}")
                    return

        self.on_manual_search_nav(book, chapter, verse)

    def on_manual_search_nav(self, book, chapter, verse):
        query = f"{book} {chapter}:{verse}"
        result = self.backend.get_verse(query)
        self._display_verse(result)

    def on_clear(self):
        self.verse_display.delete("1.0", tk.END)
        self.update_status("Ready", "green")

    def on_manual_search(self):
        query = self.search_entry.get()
        if query:
            result = self.backend.get_verse(query)
            self._display_verse(result)

    def _display_verse(self, verse_data):
        self.verse_display.delete("1.0", tk.END)
        if "error" in verse_data:
            self.verse_display.insert(tk.END, f"Error: {verse_data['error']}")
            self.current_verse_ref = None
        else:
            self.current_verse_ref = verse_data
            reference = f"{verse_data['book']} {verse_data['chapter']}:{verse_data['verse']}"
            formatted_text = f"{reference}\n\n{verse_data['text']}"
            self.verse_display.insert(tk.END, formatted_text)

            if self.projection_window:
                self.projection_window.update_verse(reference, verse_data['text'])

            self._update_history(verse_data)

    def _update_history(self, verse_data):
        # Create a unique key for the verse
        ref_key = f"{verse_data['book']} {verse_data['chapter']}:{verse_data['verse']}"

        # Avoid adding duplicates
        if ref_key not in [f"{h['book']} {h['chapter']}:{h['verse']}" for h in self.history]:
            self.history.appendleft(verse_data)
            self._redisplay_history()

    def _redisplay_history(self):
        # Clear existing history links
        for widget in self.history_frame.winfo_children():
            widget.destroy()

        # Create new history links
        for item in self.history:
            ref_text = f"{item['book']} {item['chapter']}:{item['verse']}"
            link = tk.Label(self.history_frame, text=ref_text, fg="blue", cursor="hand2", font=("Arial", 10, "underline"))
            link.pack(side=tk.LEFT, padx=5, anchor='nw')
            link.bind("<Button-1>", lambda e, ref=item: self._on_history_click(ref))

            separator = tk.Label(self.history_frame, text="|", bg="#F5F5F5", font=("Arial", 10))
            separator.pack(side=tk.LEFT, padx=2)

    def _on_history_click(self, verse_ref):
        self._display_verse(verse_ref)

    def update_status(self, message, color):
        self.status_label.config(text=f"Status: {message}", fg=color)


if __name__ == '__main__':
    root = tk.Tk()
    app = VoiceBibleApp(root)
    root.mainloop()
