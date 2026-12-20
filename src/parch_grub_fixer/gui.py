
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk


class GrubFixerWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)

        self.set_title("Parch GRUB Fixer")
        self.set_default_size(900, 600)

        # Header bar
        header = Adw.HeaderBar()

        # Main content
        content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=0,
        )

        label = Gtk.Label(label="Welcome to Parch GRUB Fixer")
        label.set_vexpand(True)
        label.set_hexpand(True)

        content.append(label)

        # Toolbar view
        toolbar_view = Adw.ToolbarView()
        toolbar_view.add_top_bar(header)
        toolbar_view.set_content(content)

        self.set_content(toolbar_view)


class GrubFixerApplication(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="org.parchlinux.GrubFixer"
        )

    def do_activate(self):
        window = GrubFixerWindow(self)
        window.present()


def main():
    app = GrubFixerApplication()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
