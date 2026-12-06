# -*- coding: utf-8 -*-
"""Engine IBus cho bộ gõ Mộc."""
import os
import subprocess
import sys
import time

import gi
gi.require_version('IBus', '1.0')
from gi.repository import GLib, GObject, IBus  # noqa: E402

from . import config  # noqa: E402
from .core import Composer, Options  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP_CMD = os.path.join(HERE, 'moc-setup')

M = IBus.ModifierType
SHORTCUT_MASK = (M.CONTROL_MASK | M.MOD1_MASK | M.SUPER_MASK | M.HYPER_MASK |
                 M.META_MASK | M.MOD4_MASK)

K = IBus
MODIFIER_KEYS = {
    K.KEY_Shift_L, K.KEY_Shift_R, K.KEY_Control_L, K.KEY_Control_R,
    K.KEY_Alt_L, K.KEY_Alt_R, K.KEY_Meta_L, K.KEY_Meta_R, K.KEY_Super_L,
    K.KEY_Super_R, K.KEY_Hyper_L, K.KEY_Hyper_R, K.KEY_Caps_Lock,
    K.KEY_Num_Lock, K.KEY_ISO_Level3_Shift, K.KEY_ISO_Level5_Shift,
    K.KEY_Mode_switch, K.KEY_ISO_Next_Group, K.KEY_ISO_Prev_Group,
}
PASS_AFTER_COMMIT = {
    K.KEY_Return, K.KEY_KP_Enter, K.KEY_Tab, K.KEY_ISO_Left_Tab,
}


def _log(*a):
    if os.environ.get('MOC_DEBUG'):
        print('[moc]', *a, file=sys.stderr, flush=True)


class MocEngine(IBus.Engine):
    __gtype_name__ = 'MocEngine'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._setup()

    # PyGObject có thể không gọi __init__ khi IBus tạo engine từ C
    def _setup(self):
        if getattr(self, '_ready', False):
            return
        self._ready = True
        self._mtimes = None
        self._last_check = 0.0
        self._props = None
        self.cfg = None
        self.comp = Composer()
        self._reload(force=True)

    # ------------------------------------------------------------------
    # cấu hình
    # ------------------------------------------------------------------
    def _reload(self, force=False):
        now = time.monotonic()
        if not force and now - self._last_check < 1.0:
            return
        self._last_check = now
        mt = config.mtimes()
        if not force and mt == self._mtimes:
            return
        self.cfg = config.load_config()
        macros = config.load_macros()
        self._mtimes = config.mtimes()
        c = self.cfg
        opts = Options(c['input_method'], c['old_style'], c['spell_check'],
                       c['w_standalone'], c['telex_brackets'])
        # giữ nguyên chữ đang gõ dở nếu có
        pending = self.comp.preedit() if hasattr(self, 'comp') else ''
        self.comp = Composer(opts, macros, c['macro_enabled'])
        if pending:
            self.comp.done = pending
            self.comp.done_raw = pending
        _log('config loaded', c, len(macros), 'macros')
        if self._props is not None:
            self._build_props()
            self.register_properties(self._props)

    def _save(self):
        config.save_config(self.cfg)
        self._reload(force=True)

    # ------------------------------------------------------------------
    # preedit / commit
    # ------------------------------------------------------------------
    def _update_preedit(self):
        s = self.comp.preedit()
        t = IBus.Text.new_from_string(s)
        if s:
            ul = (IBus.AttrUnderline.SINGLE if self.cfg['preedit_underline']
                  else IBus.AttrUnderline.NONE)
            attrs = IBus.AttrList()
            attrs.append(IBus.attr_underline_new(ul, 0, len(s)))
            t.set_attributes(attrs)
        self.update_preedit_text_with_mode(t, len(s), bool(s),
                                           IBus.PreeditFocusMode.COMMIT)

    def _clear_preedit(self):
        self.update_preedit_text_with_mode(IBus.Text.new_from_string(''), 0,
                                           False, IBus.PreeditFocusMode.COMMIT)

    def _commit(self, extra=''):
        """Kết thúc đoạn đang gõ (áp dụng gõ tắt) và đưa vào ứng dụng."""
        text = self.comp.finish() if not self.comp.is_empty() else ''
        text += extra
        self._clear_preedit()
        if text:
            self.commit_text(IBus.Text.new_from_string(text))

    # ------------------------------------------------------------------
    # xử lý phím
    # ------------------------------------------------------------------
    def do_process_key_event(self, keyval, keycode, state):
        self._setup()
        if state & M.RELEASE_MASK:
            return False
        if keyval in MODIFIER_KEYS:
            return False
        self._reload()

        if state & SHORTCUT_MASK:
            # Ctrl/Alt/Super + phím: chốt chữ rồi để ứng dụng xử lý phím tắt
            if not self.comp.is_empty():
                self._commit()
            return False

        if keyval == K.KEY_BackSpace:
            if self.comp.backspace():
                self._update_preedit()
                return True
            return False

        if keyval in (K.KEY_space, K.KEY_KP_Space):
            if self.comp.is_empty():
                return False
            self._commit(' ')
            return True

        if keyval in PASS_AFTER_COMMIT:
            if not self.comp.is_empty():
                self._commit()
            return False

        uc = IBus.keyval_to_unicode(keyval)
        if isinstance(uc, int):
            ch = chr(uc) if uc else ''
        else:
            ch = uc if uc and uc != '\x00' else ''
        if ch and ch.isprintable() and not ch.isspace():
            self.comp.key(ch)
            self._update_preedit()
            return True

        # phím mũi tên, Esc, Delete, Home, F1...: chốt chữ rồi chuyển tiếp
        if not self.comp.is_empty():
            self._commit()
        return False

    # ------------------------------------------------------------------
    # vòng đời
    # ------------------------------------------------------------------
    def _drop(self):
        # ibus-daemon đã tự commit preedit (chế độ COMMIT) trước khi gọi
        # reset/focus_out, nên ở đây chỉ cần xoá trạng thái.
        self.comp.reset()

    def do_focus_in(self):
        self._setup()
        self._reload(force=False)
        if self._props is None:
            self._build_props()
        self.register_properties(self._props)

    def do_focus_out(self):
        self._setup()
        self._drop()

    def do_reset(self):
        self._setup()
        self._drop()

    def do_disable(self):
        self._setup()
        self._drop()

    # ------------------------------------------------------------------
    # menu thuộc tính (trên thanh trên cùng của GNOME)
    # ------------------------------------------------------------------
    def _build_props(self):
        c = self.cfg
        P, S = IBus.PropType, IBus.PropState
        T = IBus.Text.new_from_string

        def st(b):
            return S.CHECKED if b else S.UNCHECKED

        props = IBus.PropList()
        sub = IBus.PropList()
        sub.append(IBus.Property(key='im.telex', prop_type=P.RADIO,
                                 label=T('Telex'), state=st(c['input_method'] == 'telex'),
                                 visible=True, sensitive=True))
        sub.append(IBus.Property(key='im.vni', prop_type=P.RADIO,
                                 label=T('VNI'), state=st(c['input_method'] == 'vni'),
                                 visible=True, sensitive=True))
        props.append(IBus.Property(
            key='im', prop_type=P.MENU,
            label=T('Kiểu gõ: ' + ('Telex' if c['input_method'] == 'telex' else 'VNI')),
            sub_props=sub, visible=True, sensitive=True))
        for key, label in (
                ('old_style', 'Đặt dấu kiểu cũ (hòa, thúy)'),
                ('spell_check', 'Tự khôi phục từ không phải tiếng Việt'),
                ('macro_enabled', 'Bật gõ tắt'),
                ('preedit_underline', 'Gạch chân chữ đang gõ')):
            props.append(IBus.Property(key=key, prop_type=P.TOGGLE, label=T(label),
                                       state=st(c[key]), visible=True, sensitive=True))
        props.append(IBus.Property(key='setup', prop_type=P.NORMAL,
                                   label=T('Cài đặt và quản lý gõ tắt…'),
                                   visible=True, sensitive=True))
        self._props = props

    def do_property_activate(self, key, state):
        self._setup()
        _log('property', key, state)
        if key in ('im.telex', 'im.vni'):
            if state != IBus.PropState.CHECKED:
                return
            self.cfg['input_method'] = key[3:]
            self._save()
        elif key in ('old_style', 'spell_check', 'macro_enabled', 'preedit_underline'):
            self.cfg[key] = (state == IBus.PropState.CHECKED)
            self._save()
        elif key == 'setup':
            try:
                subprocess.Popen([SETUP_CMD], start_new_session=True)
            except OSError as e:
                _log('cannot start setup', e)


# ----------------------------------------------------------------------
# khởi động
# ----------------------------------------------------------------------
COMPONENT = 'org.freedesktop.IBus.Moc'


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    IBus.init()
    bus = IBus.Bus()
    if not bus.is_connected():
        print('Không kết nối được ibus-daemon', file=sys.stderr)
        return 1
    loop = GLib.MainLoop()
    bus.connect('disconnected', lambda *_: loop.quit())
    factory = IBus.Factory.new(bus.get_connection())
    factory.add_engine('moc', GObject.type_from_name('MocEngine'))
    if '--ibus' in argv or '-i' in argv:
        bus.request_name(COMPONENT, 0)
    else:
        # chạy thủ công (gỡ lỗi): tự đăng ký component
        comp = IBus.Component(name=COMPONENT, description='Mộc',
                              version='0.1.0', license='MIT',
                              author='Mộc', homepage='', textdomain='ibus-moc')
        comp.add_engine(IBus.EngineDesc(
            name='moc', longname='Mộc (Tiếng Việt)', description='Mộc',
            language='vi', license='MIT', author='Mộc', icon='', layout='default'))
        bus.register_component(comp)
        bus.set_global_engine_async('moc', -1, None, None, None)
    loop.run()
    return 0
