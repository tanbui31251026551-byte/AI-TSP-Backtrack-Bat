"""Kiểm tra thao tác thu phóng, kéo bản đồ và cuộn trang trên bản Desktop."""
import tkinter as tk
import unittest
from types import SimpleNamespace
from src.gui.app_window import AppWindow


class MapNavigationTests(unittest.TestCase):
    def setUp(self):
        try:
            self.app = AppWindow()
        except tk.TclError as error:
            self.skipTest(str(error))
        self.addCleanup(self.app.destroy)
        self.app.update()

    def test_pointer_zoom_and_fit(self):
        app = self.app
        width = app.map.winfo_width()
        app.zoom_map(2, 120, 150)
        self.assertAlmostEqual((120-width/2)*app.map_zoom+width/2+app.map_offset[0], 120)
        app.zoom_map(100)
        self.assertEqual(app.map_zoom, 32)
        app.reset_map_view()
        self.assertEqual(app.map_zoom, 1)
        self.assertEqual(app.map_offset, [0, 0])

    def test_pan_and_drawing_after_zoom(self):
        app = self.app
        app.new_map()
        app.zoom_map(2)
        app.start_pan(SimpleNamespace(x=100, y=100))
        app.pan_map(SimpleNamespace(x=140, y=130))
        app.end_pan(SimpleNamespace(x=140, y=130))
        self.assertEqual(app.map_offset, [40, 30])
        self.assertEqual(app.dataset["coords"], [])
        app.start_pan(SimpleNamespace(x=180, y=180))
        app.end_pan(SimpleNamespace(x=180, y=180))
        self.assertEqual(len(app.dataset["coords"]), 1)
        width = app.map.winfo_width()
        expected = ((180-width/2-40)/2+width/2)/width
        self.assertAlmostEqual(app.dataset["coords"][0][0], expected)
        self.assertEqual(app.map_zoom, 2)

    def test_page_and_map_wheel_are_separate(self):
        app = self.app
        app.page.yview_moveto(0)
        app.update()
        before = app.page.yview()
        self.assertEqual(app.map_wheel(SimpleNamespace(x=150, y=150, delta=120)), "break")
        self.assertEqual(app.page.yview(), before)
        app.scroll_page(SimpleNamespace(widget=app.chart, delta=-120))
        app.update()
        self.assertGreater(app.page.yview()[0], before[0])
        app.page.yview_moveto(1)
        app.update()
        self.assertAlmostEqual(app.page.yview()[1], 1.0)
