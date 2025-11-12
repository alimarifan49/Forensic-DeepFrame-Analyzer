import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import threading

# -------------------------------------------------------
# Fungsi untuk membandingkan dua video menggunakan histogram
# -------------------------------------------------------
def compare_videos(video_a_path, video_b_path, progress_callback=None):
    capA = cv2.VideoCapture(video_a_path)
    capB = cv2.VideoCapture(video_b_path)

    total_frames_a = int(capA.get(cv2.CAP_PROP_FRAME_COUNT))
    total_frames_b = int(capB.get(cv2.CAP_PROP_FRAME_COUNT))

    # ambil setiap 15 frame agar lebih ringan
    step = 15
    frame_pairs = min(total_frames_a, total_frames_b) // step

    similarities = []
    for i in range(0, frame_pairs * step, step):
        capA.set(cv2.CAP_PROP_POS_FRAMES, i)
        capB.set(cv2.CAP_PROP_POS_FRAMES, i)

        retA, frameA = capA.read()
        retB, frameB = capB.read()
        if not (retA and retB):
            break

        frameA = cv2.resize(frameA, (320, 240))
        frameB = cv2.resize(frameB, (320, 240))

        histA = cv2.calcHist([frameA], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        histB = cv2.calcHist([frameB], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        cv2.normalize(histA, histA)
        cv2.normalize(histB, histB)

        similarity = cv2.compareHist(histA, histB, cv2.HISTCMP_CORREL)
        similarities.append(similarity)

        if progress_callback:
            progress_callback(i / (frame_pairs * step) * 100)

    capA.release()
    capB.release()

    if similarities:
        avg_similarity = np.mean(similarities) * 100
    else:
        avg_similarity = 0

    return avg_similarity

# -------------------------------------------------------
# GUI Aplikasi Tkinter
# -------------------------------------------------------
class VideoComparatorApp:
    def __init__(self, master):
        self.master = master
        master.title("Video Frame Comparator - Forensik Digital")
        master.geometry("600x300")

        self.video_a_path = tk.StringVar()
        self.video_b_path = tk.StringVar()

        tk.Label(master, text="Video A:").pack(anchor='w', padx=10, pady=5)
        tk.Entry(master, textvariable=self.video_a_path, width=60).pack(anchor='w', padx=10)
        tk.Button(master, text="Pilih Video A", command=self.load_video_a).pack(anchor='w', padx=10)

        tk.Label(master, text="Video B:").pack(anchor='w', padx=10, pady=5)
        tk.Entry(master, textvariable=self.video_b_path, width=60).pack(anchor='w', padx=10)
        tk.Button(master, text="Pilih Video B", command=self.load_video_b).pack(anchor='w', padx=10)

        self.progress = ttk.Progressbar(master, length=550, mode='determinate')
        self.progress.pack(pady=15)

        self.result_label = tk.Label(master, text="Hasil: -", font=('Arial', 12, 'bold'))
        self.result_label.pack(pady=10)

        tk.Button(master, text="Proses Perbandingan", command=self.start_comparison).pack(pady=5)

    def load_video_a(self):
        path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4;*.avi;*.mov;*.mkv")])
        if path:
            self.video_a_path.set(path)

    def load_video_b(self):
        path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4;*.avi;*.mov;*.mkv")])
        if path:
            self.video_b_path.set(path)

    def update_progress(self, value):
        self.progress['value'] = value
        self.master.update_idletasks()

    def start_comparison(self):
        video_a = self.video_a_path.get()
        video_b = self.video_b_path.get()
        if not video_a or not video_b:
            messagebox.showwarning("Peringatan", "Silakan pilih kedua video terlebih dahulu!")
            return

        self.progress['value'] = 0
        self.result_label.config(text="Memproses... Mohon tunggu.")

        thread = threading.Thread(target=self.run_comparison, args=(video_a, video_b))
        thread.start()

    def run_comparison(self, video_a, video_b):
        try:
            result = compare_videos(video_a, video_b, progress_callback=self.update_progress)
            self.result_label.config(text=f"Kemiripan Rata-rata: {result:.2f}%")
        except Exception as e:
            messagebox.showerror("Error", str(e))

# -------------------------------------------------------
# Main Entry Point
# -------------------------------------------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = VideoComparatorApp(root)
    root.mainloop()