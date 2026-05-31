"""Simple Tkinter GUI for the Smart Quality Inspection System.

Allows selecting an image or folder, tuning a few parameters, and running the pipeline.
Displays the resulting image with bounding boxes and shows status messages.
"""
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from project_m03_pipeline import process_image


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Smart Quality Inspection - GUI')
        self.geometry('900x600')

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar(value='output')
        self.status_text = tk.StringVar(value='Idle')

        self._build()

    def _build(self):
        frm = ttk.Frame(self)
        frm.pack(fill='x', padx=8, pady=8)

        ttk.Label(frm, text='Input (file or folder):').grid(row=0, column=0, sticky='w')
        ttk.Entry(frm, textvariable=self.input_path, width=70).grid(row=0, column=1, padx=4)
        ttk.Button(frm, text='Browse File', command=self.browse_file).grid(row=0, column=2)
        ttk.Button(frm, text='Browse Folder', command=self.browse_folder).grid(row=0, column=3)

        ttk.Label(frm, text='Output folder:').grid(row=1, column=0, sticky='w', pady=6)
        ttk.Entry(frm, textvariable=self.output_path, width=70).grid(row=1, column=1, padx=4)
        ttk.Button(frm, text='Browse', command=self.browse_output).grid(row=1, column=3)

        run_btn = ttk.Button(frm, text='Run Pipeline', command=self.run_pipeline_thread)
        run_btn.grid(row=2, column=1, pady=8, sticky='w')

        ttk.Label(frm, textvariable=self.status_text).grid(row=2, column=2, sticky='w')

        # preview area
        self.preview_label = ttk.Label(self)
        self.preview_label.pack(fill='both', expand=True, padx=8, pady=8)

    def browse_file(self):
        p = filedialog.askopenfilename(filetypes=[('Images', '*.png;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff')])
        if p:
            self.input_path.set(p)

    def browse_folder(self):
        p = filedialog.askdirectory()
        if p:
            self.input_path.set(p)

    def browse_output(self):
        p = filedialog.askdirectory()
        if p:
            self.output_path.set(p)

    def run_pipeline_thread(self):
        if not self.input_path.get():
            messagebox.showwarning('Input required', 'Please select an input file or folder')
            return
        t = threading.Thread(target=self._run_pipeline, daemon=True)
        t.start()

    def _run_pipeline(self):
        self.status_text.set('Running...')
        try:
            inp = self.input_path.get()
            out_dir = self.output_path.get() or 'output'
            results = []
            if os.path.isdir(inp):
                exts = ('.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff')
                imgs = [os.path.join(inp, f) for f in os.listdir(inp) if f.lower().endswith(exts)]
                if not imgs:
                    raise RuntimeError('No images found in folder')
                for idx, p in enumerate(imgs, start=1):
                    self.status_text.set(f'Processing {idx}/{len(imgs)}')
                    r = process_image(p, out_dir=out_dir)
                    results.append(r)
            else:
                self.status_text.set('Processing 1/1')
                r = process_image(inp, out_dir=out_dir)
                results.append(r)

            # show preview of last processed image
            last = results[-1]
            out_prefix = last['out_prefix']
            preview_path = os.path.join(out_dir, f"{out_prefix}_bboxes.png")
            if os.path.exists(preview_path):
                self._show_preview(preview_path)
            self.status_text.set(f"Done - Quality: {last['quality']}")
            messagebox.showinfo('Done', f"Processing finished. Quality: {last['quality']}")
        except Exception as e:
            self.status_text.set('Error')
            messagebox.showerror('Error', str(e))

    def _show_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((860, 480))
            self.photo = ImageTk.PhotoImage(img)
            self.preview_label.configure(image=self.photo)
        except Exception as e:
            self.status_text.set('Preview error')
            messagebox.showwarning('Preview error', f'Could not open preview: {e}')


def main():
    app = App()
    app.mainloop()


if __name__ == '__main__':
    main()
