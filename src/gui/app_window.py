"""Giao diện Tkinter chạy thuật toán trên luồng nền để cửa sổ vẫn phản hồi khi đang tìm tuyến."""
import json
import math
from dataclasses import asdict
import queue
import threading
import tkinter as tk
import sys
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from src.core.data_loader import load_dataset, distance_matrix_from_coords
from src.core import service
from src.utils.logger import get_logger

TITLE = "Ứng dụng thuật toán Backtrack và Bat Algorithm cho bài toán TSP"


MODES = {"All": "all", "Backtrack plain": "backtrack_plain", "Backtrack pruned": "backtrack_pruned", "Discrete Bat": "bat"}


class AppWindow(tk.Tk):
    def __init__(self):
        if sys.platform == "win32":
            import ctypes
            try:
                ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
            except (AttributeError, OSError):
                pass
        super().__init__()
        self.title(TITLE)
        width = min(1280, self.winfo_screenwidth() - 80)
        height = min(900, self.winfo_screenheight() - 100)
        self.geometry(f"{width}x{height}+30+30")
        self.minsize(min(1050, width), min(760, height))
        self.configure(background="#eef2f7")
        self.tk.call("tk", "scaling", 1.333333)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background="#eef2f7")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#eef2f7", foreground="#172b4d")
        style.configure("Card.TLabel", background="#ffffff", foreground="#172b4d")
        style.configure("Muted.TLabel", background="#ffffff", foreground="#64748b")
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"))
        style.configure("Section.TLabel", font=("Segoe UI", 12, "bold"), background="#ffffff")
        style.configure("TButton", padding=(14, 9), background="#ffffff", foreground="#172b4d", borderwidth=0)
        style.map("TButton", background=[("active", "#e2e8f0")])
        style.configure("Primary.TButton", background="#2563eb", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton", background=[("disabled", "#cbd5e1"), ("active", "#1d4ed8")], foreground=[("disabled", "#64748b")])
        style.configure("Treeview", rowheight=28, background="white", fieldbackground="white", foreground="#172b4d", borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), padding=8, background="#f1f5f9")
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", "#1e40af")])
        style.configure("TNotebook", background="white", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(12, 6))
        self.dataset = None
        self.step = None
        self.show_costs = tk.BooleanVar(value=False)
        self.results = {}
        self.busy = False
        self.editing = False
        self.messages = queue.Queue()
        self.map_zoom = 1.0
        self.map_offset = [0.0, 0.0]
        self.drag_origin = None
        self.drag_moved = False
        self.page = tk.Canvas(self, background="#eef2f7", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.page.yview)
        scrollbar.pack(side="right", fill="y")
        self.page.pack(side="left", fill="both", expand=True)
        self.page.configure(yscrollcommand=scrollbar.set)
        content = ttk.Frame(self.page)
        self.content_window = self.page.create_window(0, 0, anchor="nw", window=content)
        content.bind("<Configure>", lambda event: self.page.configure(scrollregion=self.page.bbox("all")))
        self.page.bind("<Configure>", lambda event: self.page.itemconfigure(self.content_window, width=event.width))
        self.bind("<MouseWheel>", self.scroll_page)
        self.bind("<Button-4>", self.scroll_page)
        self.bind("<Button-5>", self.scroll_page)
        header = ttk.Frame(content, padding=(24, 10, 24, 6))
        header.pack(fill="x")
        ttk.Label(header, text="TSP Route Explorer", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text=TITLE).pack(anchor="w", pady=(4, 2))
        controls = ttk.Frame(content, padding=10, style="Card.TFrame")
        controls.pack(fill="x", padx=24, pady=(0, 12))
        controls.columnconfigure(0, weight=1)
        ttk.Label(controls, text="1  Choose your cities", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.samples = {name: service.DATA_DIR / name for name in service.list_datasets()["datasets"]}
        self.sample = ttk.Combobox(controls, values=list(self.samples), width=45, state="readonly")
        self.sample.grid(row=1, column=0, sticky="ew", padx=(0, 12))
        self.sample.bind("<<ComboboxSelected>>", lambda event: self.load_sample())
        self.example_note = tk.StringVar()
        self.dataset_buttons = [ttk.Button(controls, text="Open data file…", command=self.open_file), ttk.Button(controls, text="Draw a new map", command=self.new_map)]
        for column, button in enumerate(self.dataset_buttons, 1):
            button.grid(row=1, column=column, padx=4)
        ttk.Label(controls, text="Pick a sample, import JSON / CSV, or draw cities by clicking the map.", style="Muted.TLabel").grid(row=2, column=0, columnspan=3, sticky="w", pady=(8, 0))
        ttk.Label(controls, textvariable=self.example_note, style="Muted.TLabel", wraplength=1050).grid(row=3, column=0, columnspan=3, sticky="w", pady=(4, 0))
        settings = ttk.Frame(content, padding=10, style="Card.TFrame")
        settings.pack(fill="x", padx=24, pady=(0, 12))
        toolbar = ttk.Frame(settings, style="Card.TFrame")
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="2  Find a route", style="Section.TLabel").pack(side="left", padx=(0, 20))
        self.mode = ttk.Combobox(toolbar, values=list(MODES), state="readonly", width=22)
        self.mode.set("All")
        self.mode.pack(side="left")
        self.run_button = ttk.Button(toolbar, text="Run comparison", command=self.run, style="Primary.TButton")
        self.run_button.pack(side="left", padx=12)
        self.export_button = ttk.Button(toolbar, text="Export results…", command=self.export, state="disabled")
        self.export_button.pack(side="right")
        tabs = ttk.Notebook(settings)
        tabs.pack(fill="x", pady=(6, 0))
        basic = ttk.Frame(tabs, padding=6, style="Card.TFrame")
        advanced = ttk.Frame(tabs, padding=6, style="Card.TFrame")
        tabs.add(basic, text="Run settings")
        tabs.add(advanced, text="Advanced Bat settings")
        self.parameters = {}
        self.parameter_entries = []
        labels = {"start_node": "Start city (0-based)", "n_bats": "Bat population", "max_iter": "Iterations", "seed": "Random seed", "timeout_s": "Time limit (s)", "node_limit": "Search node limit", "f_min": "Min frequency", "f_max": "Max frequency", "alpha": "Loudness decay", "gamma": "Pulse growth", "loudness": "Initial loudness", "pulse_rate": "Initial pulse rate"}
        defaults = service.SolveRequest()
        for index, name in enumerate(labels):
            default = str(getattr(defaults, name))
            parent = basic if index < 6 else advanced
            slot = index % 6
            frame = ttk.Frame(parent, style="Card.TFrame")
            frame.grid(row=0, column=slot, padx=(0, 14), sticky="ew")
            parent.columnconfigure(slot, weight=1)
            ttk.Label(frame, text=labels[name], style="Muted.TLabel").pack(anchor="w", pady=(0, 5))
            variable = tk.StringVar(value=default)
            entry = ttk.Entry(frame, textvariable=variable, width=10)
            entry.pack(fill="x")
            self.parameter_entries.append(entry)
            self.parameters[name] = variable
        ttk.Label(settings, text="All runs both Backtracking modes and Bat. Start with 5–8 cities; search limits keep larger runs manageable.", style="Muted.TLabel").pack(anchor="w", pady=(10, 0))
        self.status = tk.StringVar(value="Load a dataset or create a map.")
        status_bar = ttk.Frame(content, padding=(24, 0))
        status_bar.pack(fill="x", pady=(0, 10))
        ttk.Label(status_bar, textvariable=self.status).pack(side="left")
        self.progress = ttk.Progressbar(status_bar, mode="indeterminate", length=120)
        self.progress.pack(side="right")
        results_card = ttk.Frame(content, padding=10, style="Card.TFrame")
        results_card.pack(fill="x", padx=24, pady=(0, 12))
        ttk.Label(results_card, text="3  Explore results", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        self.table = ttk.Treeview(results_card, columns=("cost", "time", "status"), height=3, selectmode="browse")
        self.table.heading("#0", text="Algorithm")
        for key, label in (("cost", "Route cost ↓"), ("time", "Runtime"), ("status", "Solution quality")):
            self.table.heading(key, text=label)
            self.table.column(key, width=150, anchor="w")
        self.table.pack(fill="x")
        ttk.Label(results_card, text="Select a row to inspect its route. Lower cost is better. Only completed Backtracking certifies the optimum.", style="Muted.TLabel").pack(anchor="w", pady=(8, 0))
        self.table.bind("<<TreeviewSelect>>", lambda event: self.show_route())
        self.route_text = tk.StringVar(value="")
        ttk.Label(results_card, textvariable=self.route_text, style="Card.TLabel", wraplength=1050).pack(anchor="w", pady=(6, 0))
        map_toolbar = ttk.Frame(content, padding=(24, 0))
        map_toolbar.pack(fill="x", pady=(0, 8))
        ttk.Button(map_toolbar, text="Previous", command=lambda: self.show_route(-1)).pack(side="left")
        ttk.Button(map_toolbar, text="Next", command=lambda: self.show_route(1)).pack(side="left")
        ttk.Button(map_toolbar, text="Full route", command=self.show_route).pack(side="left")
        ttk.Checkbutton(map_toolbar, text="Edge costs", variable=self.show_costs, command=self.draw).pack(side="left", padx=8)
        self.step_info = tk.StringVar()
        ttk.Label(map_toolbar, textvariable=self.step_info).pack(side="left")
        self.zoom_label = tk.StringVar(value="100%")
        ttk.Button(map_toolbar, text="Fit map", command=self.reset_map_view).pack(side="right")
        ttk.Button(map_toolbar, text="+", command=lambda: self.zoom_map(1.25)).pack(side="right", padx=4)
        ttk.Label(map_toolbar, textvariable=self.zoom_label, width=7, anchor="center").pack(side="right")
        ttk.Button(map_toolbar, text="−", command=lambda: self.zoom_map(0.8)).pack(side="right", padx=4)
        plots = ttk.Frame(content)
        plots.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        self.map = tk.Canvas(plots, background="white", highlightthickness=0, height=480, cursor="hand2")
        self.chart = tk.Canvas(plots, background="white", highlightthickness=0, height=480)
        for canvas in (self.map, self.chart):
            canvas.pack(side="left", fill="both", expand=True, padx=(0, 8))
            canvas.bind("<Configure>", lambda event: self.draw())
        self.map.bind("<MouseWheel>", self.map_wheel)
        self.map.bind("<Button-4>", self.map_wheel)
        self.map.bind("<Button-5>", self.map_wheel)
        self.map.bind("<ButtonPress-1>", self.start_pan)
        self.map.bind("<B1-Motion>", self.pan_map)
        self.map.bind("<ButtonRelease-1>", self.end_pan)
        self.map.bind("<Double-Button-1>", lambda event: self.reset_map_view())
        self.poll_job = self.after(80, self.poll)
        if self.samples:
            names = list(self.samples)
            preferred = "vietnam_city_visit.json"
            self.sample.current(names.index(preferred) if preferred in names else 0)
            self.load_sample()

    def set_dataset(self, dataset, label):
        self.reset_map_view(redraw=False)
        self.dataset = dataset
        self.step = None
        self.output = None
        self.parameters["start_node"].set(str(dataset.get("start_node", 0)))
        self.results.clear()
        self.table.delete(*self.table.get_children())
        self.export_button.configure(state="disabled")
        self.route_text.set("")
        self.example_note.set(" ".join(filter(None, (dataset.get("description"), dataset.get("distance_note")))))
        self.table.heading("cost", text=f"Route cost ({dataset['units']}) ↓" if dataset.get("units") else "Route cost ↓")
        self.status.set(f"{label}: {len(dataset['dist_matrix'])} cities. Matrix defines costs.")
        self.draw()

    def load_sample(self):
        if self.sample.get():
            self.load_path(self.samples[self.sample.get()])

    def load_path(self, path):
        if self.busy:
            return
        try:
            dataset = load_dataset(path)
            self.editing = False
            self.set_dataset(dataset, Path(path).name)
        except (ValueError, OSError) as error:
            messagebox.showerror("Dataset error", str(error))

    def open_file(self):
        if self.busy:
            return
        path = filedialog.askopenfilename(filetypes=[("TSP data", "*.json *.csv")])
        if path:
            self.load_path(path)

    def new_map(self):
        if not self.busy:
            self.editing = True
            self.set_dataset({"dist_matrix": [], "coords": [], "start_node": 0}, "Custom map: click to add cities")

    def add_city(self, event):
        if self.busy or not self.editing:
            return
        width, height = self.map.winfo_width(), self.map.winfo_height()
        horizontal = (event.x - width / 2 - self.map_offset[0]) / self.map_zoom + width / 2
        vertical = (event.y - height / 2 - self.map_offset[1]) / self.map_zoom + height / 2
        coords = self.dataset["coords"] + [[horizontal / max(1, width), vertical / max(1, height)]]
        zoom, offset = self.map_zoom, self.map_offset[:]
        self.set_dataset({"coords": coords, "dist_matrix": distance_matrix_from_coords(coords), "start_node": 0}, "Custom map: click to add cities")
        self.map_zoom, self.map_offset = zoom, offset
        self.zoom_label.set(f"{zoom:.0%}")
        self.draw()

    def scroll_page(self, event):
        if isinstance(event.widget, (ttk.Combobox, ttk.Treeview)):
            return
        direction = -1 if getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0 else 1
        self.page.yview_scroll(direction * 3, "units")
        return "break"

    def reset_map_view(self, redraw=True):
        self.map_zoom = 1.0
        self.map_offset = [0.0, 0.0]
        self.zoom_label.set("100%")
        if redraw:
            self.draw()

    def zoom_map(self, factor, horizontal=None, vertical=None):
        width, height = self.map.winfo_width(), self.map.winfo_height()
        horizontal = width / 2 if horizontal is None else horizontal
        vertical = height / 2 if vertical is None else vertical
        limit = 1_000_000 if self.step is not None else 32.0
        new_zoom = min(limit, max(0.25, self.map_zoom * factor))
        ratio = new_zoom / self.map_zoom
        self.map_offset = [
            horizontal - width / 2 - (horizontal - width / 2 - self.map_offset[0]) * ratio,
            vertical - height / 2 - (vertical - height / 2 - self.map_offset[1]) * ratio,
        ]
        self.map_zoom = new_zoom
        self.zoom_label.set(f"{new_zoom:.0%}")
        self.draw()

    def map_wheel(self, event):
        zoom_in = getattr(event, "num", None) == 4 or getattr(event, "delta", 0) > 0
        self.zoom_map(1.2 if zoom_in else 1 / 1.2, event.x, event.y)
        return "break"

    def start_pan(self, event):
        self.drag_origin = (event.x, event.y)
        self.drag_offset = self.map_offset[:]
        self.drag_moved = False
        self.map.configure(cursor="fleur")

    def pan_map(self, event):
        if self.drag_origin is None:
            return
        delta_x = event.x - self.drag_origin[0]
        delta_y = event.y - self.drag_origin[1]
        if abs(delta_x) + abs(delta_y) > 4:
            self.drag_moved = True
        if self.drag_moved:
            self.map_offset = [self.drag_offset[0] + delta_x, self.drag_offset[1] + delta_y]
            self.draw()

    def end_pan(self, event):
        if self.drag_origin is not None and not self.drag_moved:
            self.add_city(event)
        self.drag_origin = None
        self.map.configure(cursor="hand2")

    def run(self):
        if self.busy:
            return
        if not self.dataset or len(self.dataset["dist_matrix"]) < 2:
            messagebox.showerror("Input", "Add or load at least two cities.")
            return
        try:
            defaults = service.SolveRequest()
            options = {name: type(getattr(defaults, name))(value.get()) for name, value in self.parameters.items()}
            request = service.SolveRequest(algorithm=MODES[self.mode.get()], dist_matrix=self.dataset["dist_matrix"], **options)
        except ValueError as error:
            messagebox.showerror("Parameters", str(error))
            return
        self.output = None
        self.dataset["start_node"] = request.start_node
        self.results.clear()
        self.table.delete(*self.table.get_children())
        self.show_route()
        self.busy = True
        self.run_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.sample.configure(state="disabled")
        self.mode.configure(state="disabled")
        for widget in self.dataset_buttons + self.parameter_entries:
            widget.configure(state="disabled")
        self.progress.start(12)
        self.status.set("Solving in background…")

        def worker():
            try:
                output = service.solve(request)
                output["settings"] = asdict(request)
                self.messages.put(("output", output))
            except Exception as error:
                get_logger("gui").exception("Solver failed")
                self.messages.put(("error", str(error)))
            finally:
                self.messages.put(("done", None))

        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        while not self.messages.empty():
            name, result = self.messages.get_nowait()
            if name == "done":
                self.busy = False
                self.run_button.configure(state="normal")
                self.progress.stop()
                self.sample.configure(state="readonly")
                self.mode.configure(state="readonly")
                for widget in self.dataset_buttons + self.parameter_entries:
                    widget.configure(state="normal")
                self.export_button.configure(state="normal" if self.results else "disabled")
                gap = self.output["gap_percent"] if self.output else None
                status = "Ready. Select a result to explore." if self.results else "No results. Check your parameters and try again."
                self.status.set(f"{status} Gap: {gap:.2f}%" if gap is not None else status)
            elif name == "error":
                messagebox.showerror("Solver error", result)
            elif name == "output":
                self.output = result
                self.output["dataset"] = self.dataset
                for label, key in MODES.items():
                    if key not in self.output["results"]:
                        continue
                    entry = self.output["results"][key]
                    self.results[label] = entry
                    status = "Approximate · Bat" if key == "bat" else "Limit reached · unproven" if entry["metrics"]["stopped_early"] else "Optimal · proven"
                    self.table.insert("", "end", iid=label, text=label, values=(f"{entry['best_cost']:.6f}", f"{entry['exec_time']:.4f}s", status))
                    self.table.selection_set(label)
                self.draw()
        self.poll_job = self.after(80, self.poll)

    def destroy(self):
        if getattr(self, "poll_job", None) is not None:
            self.after_cancel(self.poll_job)
            self.poll_job = None
        super().destroy()

    def show_route(self, direction=None):
        selected = self.table.selection()
        if direction is None or not selected:
            if self.step is not None:
                self.reset_map_view(redraw=False)
            self.step = None
        else:
            total = len(self.results[selected[0]]["best_path"]) - 1
            self.step = 0 if self.step is None else max(0, min(total, self.step + direction))
        self.draw(focus_step=True)

    def focus_route_step(self, points, path, width, height):
        first = points[path[0]]
        neighbor = next((points[city] for city in path if points[city] != first), None)
        separation = math.dist(first, neighbor) if neighbor else 1
        zoom = min(1_000_000, max(8, min(width, height) * 0.55 / separation))
        visited = [points[city] for city in path[:self.step + 1]]
        offsets = []
        for size, values in zip((width, height), zip(*visited)):
            low, high = min(values), max(values)
            if high > low:
                zoom = min(zoom, (size - 140) / (high - low))
            offsets.append((size - low - high) / 2)
        self.map_zoom = zoom
        self.map_offset = [offset * zoom for offset in offsets]
        self.zoom_label.set(f"{zoom:.0%}")

    def draw(self, focus_step=False):
        self.map.delete("all")
        self.chart.delete("all")
        self.step_info.set("")
        if self.dataset is None:
            return
        count = len(self.dataset["dist_matrix"])
        coords = self.dataset["coords"]
        if coords is None:
            coords = service.synthesize_coords(count)
        selected = self.table.selection()
        result = self.results.get(selected[0]) if selected else None
        city_names = self.dataset.get("city_names", [str(city) for city in range(count)])
        if result:
            self.route_text.set(" → ".join(city_names[city] for city in result["best_path"]))
        else:
            self.route_text.set("")
        width, height = max(200, self.map.winfo_width()), max(180, self.map.winfo_height())
        if coords:
            minimum_x, minimum_y = min(point[0] for point in coords), min(point[1] for point in coords)
            range_x = max(point[0] for point in coords) - minimum_x or 1
            range_y = max(point[1] for point in coords) - minimum_y or 1
            margin = 110 if self.dataset.get("city_names") else 30
            scale = min((width - 2 * margin) / range_x, (height - 80) / range_y)
            points = [[point[0] * width, point[1] * height] for point in coords] if self.editing else [[width / 2 + (point[0] - minimum_x - range_x / 2) * scale, height / 2 + (point[1] - minimum_y - range_y / 2) * scale] for point in coords]
            visible = range(count)
            if result and self.step is not None:
                path = result["best_path"]
                visible = dict.fromkeys(path[:self.step + 1])
                if focus_step:
                    self.focus_route_step(points, path, width, height)
            points = [[(horizontal - width / 2) * self.map_zoom + width / 2 + self.map_offset[0], (vertical - height / 2) * self.map_zoom + height / 2 + self.map_offset[1]] for horizontal, vertical in points]
            if result:
                path = result["best_path"]
                total_cost = 0
                for origin, destination in zip(path, path[1:][:self.step]):
                    self.map.create_line(*points[origin], *points[destination], fill="#3b82f6", width=2, arrow=tk.LAST)
                    cost = self.dataset["dist_matrix"][origin][destination]
                    total_cost += cost
                    if self.show_costs.get():
                        midpoint = [(start + end) / 2 for start, end in zip(points[origin], points[destination])]
                        self.map.create_text(*midpoint, text=f"{cost:.2f}", fill="#9a3412")
                if self.step is not None:
                    self.step_info.set(f"Step {self.step}/{len(path)-1} · Cost {total_cost:.2f}")
            for city in visible:
                horizontal, vertical = points[city]
                color = "#f97316" if city == self.dataset["start_node"] else "#1e40af"
                self.map.create_oval(horizontal-6, vertical-6, horizontal+6, vertical+6, fill=color, outline="white", width=2)
                anchor = "se" if horizontal > width / 2 else "sw"
                offset = -10 if horizontal > width / 2 else 10
                self.map.create_text(horizontal+offset, vertical-10, anchor=anchor, text=city_names[city], fill="#334155", font=("Segoe UI", 9))
        self.map.create_text(16, 16, anchor="nw", text="ROUTE MAP   ·   Orange = start", fill="#475569", font=("Segoe UI", 10, "bold"))
        if not coords:
            self.map.create_text(width / 2, height / 2, text="Click to place your cities\nThen choose an algorithm and run.", justify="center", fill="#64748b")
        self.chart.create_text(16, 16, anchor="nw", text="COST CONVERGENCE   ·   Lower is better", fill="#475569", font=("Segoe UI", 10, "bold"))
        if not result:
            self.chart.create_text(max(200, self.chart.winfo_width()) / 2, max(180, self.chart.winfo_height()) / 2, text="Run a solver to see its progress here.", fill="#64748b")
        if result and result["history"]:
            history = result["history"]
            chart_width, chart_height = max(200, self.chart.winfo_width()), max(180, self.chart.winfo_height())
            low, high = min(history), max(history)
            plot_top, plot_bottom = 60, chart_height - 65
            for tick in range(4):
                vertical = plot_top + tick / 3 * (plot_bottom - plot_top)
                self.chart.create_line(75, vertical, chart_width-25, vertical, fill="#e2e8f0")
                self.chart.create_text(65, vertical, anchor="e", text=f"{high - tick / 3 * (high-low):.2f}", fill="#64748b", font=("Segoe UI", 8))
            points = [(75 + index / max(1, len(history)-1) * (chart_width-100), plot_top + (high-value) / (high-low or 1) * (plot_bottom-plot_top)) for index, value in enumerate(history)]
            if len(points) > 1:
                self.chart.create_line(*[coordinate for point in points for coordinate in point], fill="#2563eb", width=2)
            else:
                self.chart.create_text(*points[0], text="●", fill="#2563eb")
            axis = "Iteration" if selected[0] == "Discrete Bat" else "Improvement event"
            self.chart.create_text(75, plot_bottom+16, text="1", fill="#64748b")
            self.chart.create_text(chart_width-25, plot_bottom+16, text=str(len(history)), fill="#64748b")
            self.chart.create_text(chart_width / 2, chart_height-18, text=f"{axis}  ·  Best cost {low:.4f}", fill="#475569")

    def export(self):
        if not self.results or self.busy:
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            try:
                Path(path).write_text(json.dumps(self.output, indent=2), encoding="utf-8")
            except OSError as error:
                messagebox.showerror("Export error", str(error))
