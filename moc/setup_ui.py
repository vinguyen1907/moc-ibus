# -*- coding: utf-8 -*-
"""Cửa sổ cài đặt của bộ gõ Mộc (GTK 3)."""
import sys

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk  # noqa: E402

from . import config  # noqa: E402

OPTIONS = [
    ('old_style', 'Đặt dấu kiểu cũ (hòa, thúy, khỏe)',
     'Tắt để dùng kiểu mới: hoà, thuý, khoẻ'),
    ('spell_check', 'Tự khôi phục từ không phải tiếng Việt',
     'Ví dụ gõ "windows", "expression" sẽ giữ nguyên, không bị thêm dấu'),
    ('macro_enabled', 'Bật gõ tắt',
     'Gõ từ tắt rồi nhấn dấu cách, Enter hoặc Tab để thay thế'),
    ('w_standalone', 'Telex: gõ "w" ra "ư"', 'Ví dụ: "tw" → "tư", "nhw" → "như"'),
    ('telex_brackets', 'Telex: phím [ ra "ơ", phím ] ra "ư"', ''),
    ('preedit_underline', 'Gạch chân chữ đang gõ', ''),
]


class SetupWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title='Cài đặt bộ gõ Mộc')
        self.set_default_size(560, 520)
        self.set_border_width(12)
        self.cfg = config.load_config()

        nb = Gtk.Notebook()
        nb.append_page(self._general_page(), Gtk.Label(label='Chung'))
        nb.append_page(self._macro_page(), Gtk.Label(label='Gõ tắt'))

        btn_save = Gtk.Button(label='Lưu')
        btn_save.get_style_context().add_class('suggested-action')
        btn_save.connect('clicked', self.on_save)
        btn_close = Gtk.Button(label='Đóng')
        btn_close.connect('clicked', lambda *_: self.close())
        self.status = Gtk.Label(xalign=0)
        bar = Gtk.Box(spacing=8)
        bar.pack_start(self.status, True, True, 0)
        bar.pack_end(btn_save, False, False, 0)
        bar.pack_end(btn_close, False, False, 0)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.pack_start(nb, True, True, 0)
        box.pack_start(bar, False, False, 0)
        self.add(box)

    # ------------------------------------------------------------------
    def _general_page(self):
        grid = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        grid.set_border_width(12)

        row = Gtk.Box(spacing=12)
        row.pack_start(Gtk.Label(label='Kiểu gõ:', xalign=0), False, False, 0)
        self.rb_telex = Gtk.RadioButton.new_with_label(None, 'Telex')
        self.rb_vni = Gtk.RadioButton.new_with_label_from_widget(self.rb_telex, 'VNI')
        (self.rb_vni if self.cfg['input_method'] == 'vni' else self.rb_telex).set_active(True)
        row.pack_start(self.rb_telex, False, False, 0)
        row.pack_start(self.rb_vni, False, False, 0)
        grid.pack_start(row, False, False, 0)
        grid.pack_start(Gtk.Separator(), False, False, 4)

        self.checks = {}
        for key, label, hint in OPTIONS:
            cb = Gtk.CheckButton(label=label)
            cb.set_active(self.cfg[key])
            self.checks[key] = cb
            grid.pack_start(cb, False, False, 0)
            if hint:
                h = Gtk.Label(label=hint, xalign=0)
                h.set_margin_start(28)
                h.get_style_context().add_class('dim-label')
                grid.pack_start(h, False, False, 0)

        tip = Gtk.Label(xalign=0, wrap=True)
        tip.set_markup(
            '\n<b>Mẹo:</b> gõ dấu ở đâu trong từ cũng được (<tt>tieesng</tt>, '
            '<tt>tiengse</tt> → tiếng). Gõ phím dấu hai lần để huỷ dấu '
            '(<tt>ss</tt> → s). Chuyển giữa tiếng Việt và tiếng Anh bằng '
            '<tt>Super+Space</tt>.')
        grid.pack_start(tip, False, False, 0)
        return grid

    # ------------------------------------------------------------------
    def _macro_page(self):
        self.store = Gtk.ListStore(str, str)
        for k, v in config.load_macro_list():
            self.store.append([k, v.replace('\n', '\\n')])

        self.view = Gtk.TreeView(model=self.store)
        for col, title in ((0, 'Từ tắt'), (1, 'Thay bằng')):
            r = Gtk.CellRendererText(editable=True)
            r.connect('edited', self.on_edited, col)
            c = Gtk.TreeViewColumn(title, r, text=col)
            c.set_resizable(True)
            c.set_expand(col == 1)
            c.set_sort_column_id(col)
            self.view.append_column(c)

        sw = Gtk.ScrolledWindow()
        sw.set_vexpand(True)
        sw.add(self.view)

        add = Gtk.Button.new_from_icon_name('list-add-symbolic', Gtk.IconSize.BUTTON)
        add.set_tooltip_text('Thêm')
        add.connect('clicked', self.on_add)
        rm = Gtk.Button.new_from_icon_name('list-remove-symbolic', Gtk.IconSize.BUTTON)
        rm.set_tooltip_text('Xoá dòng đang chọn')
        rm.connect('clicked', self.on_remove)
        hint = Gtk.Label(
            label='Nhấn đúp để sửa. Dùng \\n để xuống dòng.', xalign=0)
        hint.get_style_context().add_class('dim-label')
        tools = Gtk.Box(spacing=6)
        tools.pack_start(add, False, False, 0)
        tools.pack_start(rm, False, False, 0)
        tools.pack_start(hint, True, True, 6)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.set_border_width(12)
        box.pack_start(sw, True, True, 0)
        box.pack_start(tools, False, False, 0)
        return box

    def on_edited(self, renderer, path, text, col):
        if col == 0:
            text = ''.join(text.split())
        self.store[path][col] = text

    def on_add(self, *_):
        it = self.store.append(['', ''])
        path = self.store.get_path(it)
        self.view.set_cursor(path, self.view.get_column(0), True)

    def on_remove(self, *_):
        model, it = self.view.get_selection().get_selected()
        if it:
            model.remove(it)

    # ------------------------------------------------------------------
    def on_save(self, *_):
        self.cfg['input_method'] = 'vni' if self.rb_vni.get_active() else 'telex'
        for key, cb in self.checks.items():
            self.cfg[key] = cb.get_active()
        config.save_config(self.cfg)
        items, seen = [], set()
        for k, v in self.store:
            if k and k not in seen:
                seen.add(k)
                items.append((k, v.replace('\\n', '\n')))
        config.save_macro_list(items)
        self.status.set_text('Đã lưu %d mục gõ tắt.' % len(items))


def main():
    win = SetupWindow()
    win.connect('destroy', Gtk.main_quit)
    win.show_all()
    Gtk.main()
    return 0


if __name__ == '__main__':
    sys.exit(main())
