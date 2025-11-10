import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pytubefix import YouTube
import threading
import os

# Create the main window
root = tk.Tk()
root.title("YouTube Video Downloader")
root.geometry("500x400")

# Labels and inputs
tk.Label(root, text="Enter YouTube URLs (one per line for batch):").grid(row=0, column=0, padx=10, pady=10, sticky="w")
url_text = tk.Text(root, height=5, width=50)
url_text.grid(row=1, column=0, padx=10, pady=5)

tk.Label(root, text="Select Resolution:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
resolution_var = tk.StringVar(value="720p")
resolution_menu = ttk.Combobox(root, textvariable=resolution_var, values=["360p", "720p", "1080p"])
resolution_menu.grid(row=3, column=0, padx=10, pady=5)

tk.Label(root, text="Download Folder:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
folder_var = tk.StringVar(value=os.getcwd())  # Default to current directory
folder_entry = tk.Entry(root, textvariable=folder_var, width=40)
folder_entry.grid(row=5, column=0, padx=10, pady=5)
tk.Button(root, text="Browse", command=lambda: folder_var.set(filedialog.askdirectory())).grid(row=5, column=1, padx=5)

# Progress bar
progress = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate")
progress.grid(row=6, column=0, columnspan=2, padx=10, pady=10)

# Download button
download_button = tk.Button(root, text="Download", command=lambda: threading.Thread(target=download_videos).start())
download_button.grid(row=7, column=0, columnspan=2, pady=10)

def download_videos():
    urls = url_text.get("1.0", tk.END).strip().split("\n")
    resolution = resolution_var.get()
    folder = folder_var.get()
    
    if not urls or urls == ['']:
        messagebox.showerror("Error", "Please enter at least one URL.")
        return
    
    progress["value"] = 0
    total_urls = len(urls)
    completed = 0
    
    def on_progress(stream, chunk, bytes_remaining):
        total_size = stream.filesize
        bytes_downloaded = total_size - bytes_remaining
        progress["value"] = (bytes_downloaded / total_size) * 100
        root.update_idletasks()
    
    for url in urls:
        url = url.strip()
        if not url:
            continue
        try:
            yt = YouTube(url, on_progress_callback=on_progress)
            stream = yt.streams.filter(res=resolution, progressive=True).first()
            if not stream:
                messagebox.showwarning("Warning", f"No {resolution} stream available for {url}. Skipping.")
                continue
            stream.download(output_path=folder)
            completed += 1
            progress["value"] = (completed / total_urls) * 100
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download {url}: {str(e)}")
    
    messagebox.showinfo("Success", f"Downloaded {completed} out of {total_urls} videos.")
    progress["value"] = 0

# Start the GUI
root.mainloop()
