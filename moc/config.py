# -*- coding: utf-8 -*-
"""Đọc/ghi cấu hình và danh sách gõ tắt của Mộc."""
import json
import os

CONFIG_DIR = os.path.join(
    os.environ.get('XDG_CONFIG_HOME') or os.path.expanduser('~/.config'), 'ibus-moc')
CONFIG_FILE = os.path.join(CONFIG_DIR, 'config.json')
MACRO_FILE = os.path.join(CONFIG_DIR, 'macros.txt')

DEFAULTS = {
    'input_method': 'telex',     # 'telex' | 'vni'
    'old_style': True,           # True: hòa, thúy ; False: hoà, thuý
    'spell_check': True,         # tự khôi phục từ không phải tiếng Việt
    'macro_enabled': True,       # bật gõ tắt
    'w_standalone': True,        # Telex: gõ 'w' ra 'ư'
    'telex_brackets': False,     # Telex: '[' -> 'ơ', ']' -> 'ư'
    'preedit_underline': True,   # gạch chân chữ đang gõ
}

DEFAULT_MACROS = [
    ('vn', 'Việt Nam'),
    ('hn', 'Hà Nội'),
    ('hcm', 'Hồ Chí Minh'),
    ('tphcm', 'Thành phố Hồ Chí Minh'),
    ('sg', 'Sài Gòn'),
    ('ko', 'không'),
    ('dc', 'được'),
    ('vs', 'với'),
    ('ng', 'người'),
    ('nc', 'nước'),
    ('bt', 'bình thường'),
    ('cty', 'công ty'),
    ('kh', 'khách hàng'),
    ('cn', 'chủ nhật'),
    ('tks', 'cảm ơn'),
]

MACRO_HEADER = """\
# Danh sách gõ tắt của bộ gõ Mộc
# Mỗi dòng: <từ tắt> <nội dung thay thế>  (cách nhau bởi dấu cách hoặc Tab)
# Dùng \\n để xuống dòng trong nội dung. Dòng bắt đầu bằng # là chú thích.
# Từ tắt viết thường sẽ tự viết hoa theo: vn -> Việt Nam, Vn -> Việt Nam, VN -> VIỆT NAM
"""


def load_config():
    cfg = dict(DEFAULTS)
    try:
        with open(CONFIG_FILE, encoding='utf-8') as f:
            data = json.load(f)
        for k in DEFAULTS:
            if k in data and isinstance(data[k], type(DEFAULTS[k])):
                cfg[k] = data[k]
    except (OSError, ValueError):
        pass
    if cfg['input_method'] not in ('telex', 'vni'):
        cfg['input_method'] = 'telex'
    return cfg


def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp = CONFIG_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({k: cfg.get(k, v) for k, v in DEFAULTS.items()}, f,
                  ensure_ascii=False, indent=2)
    os.replace(tmp, CONFIG_FILE)


def _unescape(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            nxt = s[i + 1]
            out.append({'n': '\n', 't': '\t', '\\': '\\'}.get(nxt, '\\' + nxt))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)


def _escape(s):
    return s.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', '\\t')


def parse_macros(text):
    """Trả về danh sách (từ tắt, nội dung) theo thứ tự trong file."""
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split(None, 1)
        if len(parts) == 2:
            items.append((parts[0], _unescape(parts[1])))
    return items


def load_macro_list():
    try:
        with open(MACRO_FILE, encoding='utf-8') as f:
            return parse_macros(f.read())
    except FileNotFoundError:
        save_macro_list(DEFAULT_MACROS)
        return list(DEFAULT_MACROS)
    except OSError:
        return []


def load_macros():
    return dict(load_macro_list())


def save_macro_list(items):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp = MACRO_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(MACRO_HEADER)
        for k, v in items:
            k = k.strip()
            if k and not any(c.isspace() for c in k):
                f.write('%s\t%s\n' % (k, _escape(v)))
    os.replace(tmp, MACRO_FILE)


def mtimes():
    res = []
    for p in (CONFIG_FILE, MACRO_FILE):
        try:
            res.append(os.stat(p).st_mtime_ns)
        except OSError:
            res.append(0)
    return tuple(res)
