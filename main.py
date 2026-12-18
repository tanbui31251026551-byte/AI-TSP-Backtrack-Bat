"""Mở ứng dụng BatTSP trên máy tính."""
from src.gui.app_window import AppWindow
from src.utils.logger import configure_logging


def main():
    configure_logging()
    AppWindow().mainloop()


if __name__ == "__main__":
    main()
