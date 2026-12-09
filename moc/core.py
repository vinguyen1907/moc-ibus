# -*- coding: utf-8 -*-
"""Lõi xử lý tiếng Việt của bộ gõ Mộc (không phụ thuộc IBus).

Ý tưởng chính:
  * Mỗi từ được lưu dưới dạng danh sách chữ cái "gốc" (a-z) kèm dấu phụ
    (^ mũ, ( trăng, + móc, - gạch ngang của đ) và MỘT thanh điệu riêng.
  * Vị trí đặt thanh điệu được tính lại mỗi lần hiển thị theo quy tắc chính
    tả, nên người dùng có thể gõ dấu ở bất kỳ đâu trong từ (gõ tự do).
  * Nếu kết quả không phải âm tiết tiếng Việt hợp lệ (và bật kiểm tra chính
    tả) thì trả lại đúng các phím đã gõ, ví dụ "windows", "expression".
"""

# ---------------------------------------------------------------------------
# Bảng ký tự
# ---------------------------------------------------------------------------

# thanh điệu: 0 ngang, 1 sắc, 2 huyền, 3 hỏi, 4 ngã, 5 nặng
TONE_TABLE = {
    'a': 'aáàảãạ', 'ă': 'ăắằẳẵặ', 'â': 'âấầẩẫậ',
    'e': 'eéèẻẽẹ', 'ê': 'êếềểễệ',
    'i': 'iíìỉĩị',
    'o': 'oóòỏõọ', 'ô': 'ôốồổỗộ', 'ơ': 'ơớờởỡợ',
    'u': 'uúùủũụ', 'ư': 'ưứừửữự',
    'y': 'yýỳỷỹỵ',
}

MOD_CHAR = {
    ('a', '^'): 'â', ('a', '('): 'ă', ('e', '^'): 'ê', ('o', '^'): 'ô',
    ('o', '+'): 'ơ', ('u', '+'): 'ư', ('d', '-'): 'đ',
}

# ký tự (thường) -> (gốc, dấu phụ, thanh điệu)
DECOMPOSE = {}
for _v, _forms in TONE_TABLE.items():
    for _t, _c in enumerate(_forms):
        _base, _mod = _v, ''
        for (_b, _m), _mc in MOD_CHAR.items():
            if _mc == _v:
                _base, _mod = _b, _m
        DECOMPOSE[_c] = (_base, _mod, _t)
DECOMPOSE['đ'] = ('d', '-', 0)

VOWELS = set(TONE_TABLE.keys())

INITIALS = sorted([
    'b', 'c', 'ch', 'd', 'đ', 'g', 'gh', 'gi', 'h', 'k', 'kh', 'l', 'm', 'n',
    'ng', 'ngh', 'nh', 'p', 'ph', 'q', 'qu', 'r', 's', 't', 'th', 'tr', 'v', 'x',
], key=len, reverse=True)

FINALS = {'', 'c', 'ch', 'm', 'n', 'ng', 'nh', 'p', 't'}
STOP_FINALS = {'c', 'ch', 'p', 't'}

# Cụm nguyên âm hợp lệ -> có được phép đi kèm phụ âm cuối hay không
VALID_CLUSTERS = {
    'a': True, 'ă': True, 'â': True, 'e': True, 'ê': True, 'i': True,
    'o': True, 'ô': True, 'ơ': True, 'u': True, 'ư': True,
    'y': True,   # quýt, quỳnh
    'ai': False, 'ao': False, 'au': False, 'ay': False, 'âu': False,
    'ây': False, 'eo': False, 'êu': False, 'ia': False, 'iê': True,
    'iêu': False,  # nhiều, hiểu, điều
    'iu': False, 'oa': True, 'oă': True, 'oe': True, 'oi': False,
    'ôi': False, 'ơi': False, 'oo': True, 'ôô': True, 'ua': False,
    'uâ': True, 'uê': True, 'ui': False, 'uô': True, 'uơ': False,
    'uy': True, 'ưa': False, 'ưi': False, 'ươ': True, 'ưu': False,
    'yê': True,
    'oai': False, 'oao': False, 'oay': False, 'oeo': False, 'uây': False,
    'uôi': False, 'uya': False, 'uyê': True, 'uyu': False, 'ươi': False,
    'ươu': False, 'yêu': False,
}


def _plain(ch):
    """Bỏ dấu phụ: 'ư' -> 'u'."""
    d = DECOMPOSE.get(ch)
    return d[0] if d else ch


_PLAIN_CLUSTERS = {}
for _c, _f in VALID_CLUSTERS.items():
    _PLAIN_CLUSTERS.setdefault(''.join(_plain(x) for x in _c), []).append((_c, _f))


def cluster_ok(cluster, has_final):
    """Cụm nguyên âm có thể (sau khi thêm dấu phụ) trở thành cụm hợp lệ?

    Cho phép trạng thái đang gõ dở, ví dụ 'uo' (chờ 'w' thành 'ươ')."""
    plain = ''.join(_plain(x) for x in cluster)
    for cand, final_ok in _PLAIN_CLUSTERS.get(plain, ()):
        if has_final and not final_ok:
            continue
        if all(c == v or c == _plain(v) for c, v in zip(cluster, cand)):
            return True
    return False


# ---------------------------------------------------------------------------
# Phân tích âm tiết
# ---------------------------------------------------------------------------

def split_syllable(s):
    """Tách chuỗi chữ thường (đã có dấu phụ, chưa có thanh) thành
    (phụ âm đầu, nguyên âm, phần còn lại). Trả về chỉ số (i, vs, ve)."""
    n = len(s)
    i = 0
    for ini in INITIALS:
        if s.startswith(ini):
            i = len(ini)
            break
    # 'gi' và 'qu': chữ i/u thuộc phụ âm đầu chỉ khi sau nó còn nguyên âm
    if s[:2] == 'gi' and (n == 2 or s[2] not in VOWELS):
        i = 1
    vs = i
    while vs < n and s[vs] not in VOWELS:
        vs += 1
    ve = vs
    while ve < n and s[ve] in VOWELS:
        ve += 1
    return i, vs, ve


def is_valid(s, tone):
    """s: chữ thường có dấu phụ (không thanh). Kiểm tra âm tiết (cho phép
    trạng thái đang gõ dở)."""
    if not s:
        return True
    i, vs, ve = split_syllable(s)
    initial = s[:i]
    if initial and initial not in INITIALS:
        return False
    if vs != i:          # có phụ âm lạ giữa phụ âm đầu và nguyên âm
        return False
    final = s[ve:]
    if final not in FINALS:
        return False
    cluster = s[vs:ve]
    if not cluster:
        # chỉ có phụ âm đầu (đang gõ dở), vd "ng", "đ", "qu"
        return not final and tone == 0
    if not cluster_ok(cluster, bool(final)):
        return False
    if final in STOP_FINALS and tone in (2, 3, 4):
        return False
    return True


def tone_position(s, old_style=True):
    """Vị trí đặt thanh điệu trong chuỗi s (chữ thường có dấu phụ)."""
    i, vs, ve = split_syllable(s)
    cl = s[vs:ve]
    if not cl:
        return None
    has_final = ve < len(s)
    if 'ơ' in cl:
        return vs + cl.index('ơ')
    marked = [k for k, ch in enumerate(cl) if ch in 'ăâêôư']
    if marked:
        return vs + marked[-1]
    if len(cl) >= 3:
        return vs + 1
    if len(cl) == 2:
        if has_final:
            return vs + 1
        if cl in ('oa', 'oe', 'uy'):
            return vs if old_style else vs + 1
        return vs
    return vs


# ---------------------------------------------------------------------------
# Một chữ cái trong từ
# ---------------------------------------------------------------------------

class Letter:
    __slots__ = ('base', 'mod', 'upper', 'from_w')

    def __init__(self, base, mod='', upper=False, from_w=False):
        self.base = base
        self.mod = mod
        self.upper = upper
        self.from_w = from_w

    def char(self):
        return MOD_CHAR.get((self.base, self.mod), self.base)

    def copy(self):
        return Letter(self.base, self.mod, self.upper, self.from_w)


TELEX_TONES = {'s': 1, 'f': 2, 'r': 3, 'x': 4, 'j': 5}
VNI_TONES = {'1': 1, '2': 2, '3': 3, '4': 4, '5': 5}


class Options:
    def __init__(self, input_method='telex', old_style=True, spell_check=True,
                 w_standalone=True, telex_brackets=False):
        self.input_method = input_method
        self.old_style = old_style
        self.spell_check = spell_check
        self.w_standalone = w_standalone
        self.telex_brackets = telex_brackets


# ---------------------------------------------------------------------------
# Một từ đang gõ
# ---------------------------------------------------------------------------

class Word:
    def __init__(self, opts=None):
        self.opts = opts or Options()
        self.letters = []
        self.tone = 0
        self.keys = []      # phím đã gõ
        self.literal = []   # phím đã gõ, gộp các cặp huỷ dấu liền nhau ("ss" -> "s")
        # Chế độ chữ thường: khi từ đã trở thành không phải tiếng Việt, chốt
        # dạng chữ lúc đó và các phím sau được thêm nguyên văn.
        self.raw_mode = False
        self.raw_text = []

    def __bool__(self):
        return bool(self.letters)

    # ---- tiện ích -------------------------------------------------------
    def _norm_letters(self):
        """Bản sao các chữ cái sau khi chuẩn hoá ư/ơ:
           ưo/uơ + (thứ gì đó phía sau) -> ươ ; ươ ở cuối từ -> uơ (thuở)."""
        ls = [l.copy() for l in self.letters]
        s = ''.join(l.char() for l in ls)
        i, vs, ve = split_syllable(s)
        for k in range(vs, ve - 1):
            a, b = ls[k], ls[k + 1]
            if a.base == 'u' and b.base == 'o' and (a.mod == '+' or b.mod == '+'):
                if k + 2 < len(ls):
                    a.mod = b.mod = '+'  # "người", "dương"
                else:
                    a.mod, b.mod = '', '+'  # "thuở", "huơ"
        return ls

    def _lower_str(self, ls=None):
        ls = self.letters if ls is None else ls
        return ''.join(l.char() for l in ls)

    def _cluster(self):
        s = self._lower_str()
        _, vs, ve = split_syllable(s)
        return vs, ve

    def _valid_now(self, ignore_tone=False):
        ls = self._norm_letters()
        return is_valid(self._lower_str(ls), 0 if ignore_tone else self.tone)

    def _has_vowel(self):
        return any(l.char() in VOWELS for l in self.letters)

    # ---- hiển thị -------------------------------------------------------
    def composed(self):
        ls = self._norm_letters()
        s = self._lower_str(ls)
        out = [l.char() for l in ls]
        if self.tone:
            p = tone_position(s, self.opts.old_style)
            if p is not None:
                out[p] = TONE_TABLE[out[p]][self.tone]
        return ''.join(c.upper() if l.upper else c for c, l in zip(out, ls))

    def text(self):
        if self.raw_mode:
            return ''.join(self.raw_text)
        return self.composed()

    def raw(self):
        return ''.join(self.keys)

    # ---- nhập phím ------------------------------------------------------
    def feed(self, ch):
        """Nhập một phím (chữ cái, hoặc chữ số với VNI). Trả về False nếu
        phím không thuộc về từ này (chỉ xảy ra với chữ số VNI không áp dụng)."""
        k = ch.lower()
        prev = self.keys[-1].lower() if self.keys else None
        if self.raw_mode:
            if not ch.isalpha():
                return False
            self.keys.append(ch)
            self.literal.append(ch)
            self.raw_text.append(ch)
            self._append(ch)
            return True
        if self.opts.input_method == 'vni':
            res = self._vni(k)
            if res is None and not ch.isalpha():
                return False
        else:
            res = self._telex(k, ch)
        self.keys.append(ch)
        self.literal.append(ch)
        if res == 'undo':
            if prev == k and len(self.literal) >= 2:
                del self.literal[-2]
            self._append(ch)
        elif res == 'undo_replaced':
            if prev == k and len(self.literal) >= 2:
                del self.literal[-2]
        elif res is None:
            self._append(ch)
        if self.opts.spell_check and not self._valid_now():
            # "expression": hỏng từ "exp" -> giữ nguyên các phím đã gõ
            # "pussh": "ss" đã gộp thành "s" trước khi hỏng -> "push"
            self.raw_mode = True
            self.raw_text = list(self.literal)
        return True

    def _append(self, ch):
        k = ch.lower()
        self.letters.append(Letter(k, '', ch != k))

    # ---- Telex ----------------------------------------------------------
    def _telex(self, k, ch):
        if k in TELEX_TONES:
            return self._tone(TELEX_TONES[k])
        if k == 'z':
            return self._remove_tone()
        if k == 'w':
            return self._w(ch)
        if k in 'aeo':
            return self._circumflex(k)
        if k == 'd':
            return self._dd()
        if self.opts.telex_brackets and k in '[]':
            self.letters.append(Letter('o' if k == '[' else 'u', '+'))
            return 'applied'
        return None

    # ---- VNI ------------------------------------------------------------
    def _vni(self, k):
        if k in VNI_TONES:
            return self._tone(VNI_TONES[k])
        if k == '0':
            return self._remove_tone()
        if k == '6':
            return self._circumflex(None)
        if k == '7':
            return self._horn_breve(horn=True, breve=False)
        if k == '8':
            return self._horn_breve(horn=False, breve=True)
        if k == '9':
            return self._dd()
        return None

    # ---- các phép biến đổi ---------------------------------------------
    def _tone(self, t):
        if not self._has_vowel():
            return None
        if self.tone == t:
            self.tone = 0
            return 'undo'
        self.tone = t
        return 'applied'

    def _remove_tone(self):
        if self.tone:
            self.tone = 0
            return 'applied'
        return None

    def _try(self, changes):
        """Thử áp dụng changes = [(vị trí, dấu phụ)]. Giữ lại nếu hợp lệ."""
        old = [(p, self.letters[p].mod) for p, _ in changes]
        for p, m in changes:
            self.letters[p].mod = m
        s = self._lower_str(self._norm_letters())
        i, vs, ve = split_syllable(s)
        if cluster_ok(s[vs:ve], ve < len(s)):
            return True
        for p, m in old:
            self.letters[p].mod = m
        return False

    def _circumflex(self, k):
        vs, ve = self._cluster()
        cands = [p for p in range(vs, ve)
                 if self.letters[p].base in ('aeo' if k is None else k)]
        if not cands:
            return None
        for p in reversed(cands):
            if self.letters[p].mod != '^' and self._try([(p, '^')]):
                return 'applied'
        for p in reversed(cands):
            if self.letters[p].mod == '^':
                self.letters[p].mod = ''
                return 'undo'
        return None

    def _horn_candidates(self, horn=True, breve=True):
        vs, ve = self._cluster()
        L = self.letters
        cands = []
        if horn:
            for p in range(vs, ve - 1):
                if L[p].base == 'u' and L[p + 1].base == 'o':
                    cands.append([(p, '+'), (p + 1, '+')])
        if breve:
            cands += [[(p, '(')] for p in range(vs, ve) if L[p].base == 'a']
        if horn:
            cands += [[(p, '+')] for p in range(vs, ve) if L[p].base == 'o']
            cands += [[(p, '+')] for p in range(vs, ve) if L[p].base == 'u']
        return cands

    def _horn_breve(self, horn=True, breve=True):
        cands = self._horn_candidates(horn, breve)
        for c in cands:
            if all(self.letters[p].mod == m for p, m in c):
                continue
            if self._try(c):
                return 'applied'
        for c in cands:
            if all(self.letters[p].mod == m for p, m in c):
                for p, _ in c:
                    self.letters[p].mod = ''
                return 'undo'
        return None

    def _w(self, ch):
        L = self.letters
        # "ww" -> "w"
        if L and L[-1].from_w:
            L[-1] = Letter('w', '', ch.isupper() or L[-1].upper)
            return 'undo_replaced'
        if not self._has_vowel():
            if self.opts.w_standalone:
                L.append(Letter('u', '+', ch.isupper(), from_w=True))
                return 'applied'
            return None
        return self._horn_breve(True, True)

    def _dd(self):
        L = self.letters
        if L and L[0].base == 'd':
            if L[0].mod == '-':
                L[0].mod = ''
                return 'undo'
            L[0].mod = '-'
            return 'applied'
        return None

    # ---- xoá lùi --------------------------------------------------------
    def backspace(self):
        t = self.text()[:-1]
        w = Word.from_text(t, self.opts)
        self.letters, self.tone = w.letters, w.tone
        self.keys, self.literal = w.keys, w.literal
        self.raw_mode, self.raw_text = w.raw_mode, w.raw_text

    @staticmethod
    def from_text(text, opts=None):
        """Dựng lại trạng thái từ chuỗi hiển thị (dùng khi xoá lùi)."""
        w = Word(opts)
        telex = w.opts.input_method != 'vni'
        tone_key = ''
        for c in text:
            lc = c.lower()
            base, mod, t = DECOMPOSE.get(lc, (lc, '', 0))
            w.letters.append(Letter(base, mod, c != lc))
            keys = [base]
            if mod:
                if telex:
                    keys.append({'^': base, '(': 'w', '+': 'w', '-': 'd'}[mod])
                else:
                    keys.append({'^': '6', '(': '8', '+': '7', '-': '9'}[mod])
            if c != lc:
                keys = [x.upper() for x in keys]
            w.keys += keys
            if t:
                w.tone = t
                tone_key = ('_sfrxj' if telex else '_12345')[t]
        if tone_key:
            w.keys.append(tone_key)
        w.literal = list(w.keys)
        # nếu không phải tiếng Việt hợp lệ thì giữ nguyên dạng chữ
        if w.opts.spell_check and not w._valid_now():
            w.letters = [Letter(c.lower(), '', c != c.lower()) for c in text]
            w.tone = 0
            w.keys = list(text)
            w.literal = list(text)
            w.raw_mode = True
            w.raw_text = list(text)
        return w


# ---------------------------------------------------------------------------
# Đoạn đang soạn (từ khoảng trắng gần nhất tới con trỏ) + gõ tắt
# ---------------------------------------------------------------------------

def is_word_char(ch, opts):
    if 'a' <= ch.lower() <= 'z':
        return True
    if opts.input_method == 'telex' and opts.telex_brackets and ch in '[]':
        return True
    return False


VI_LETTERS = set('abcdefghijklmnopqrstuvwxyz') | set(DECOMPOSE.keys())

LEADING_PUNCT = '([{"\'“‘«<'
TRAILING_PUNCT = '.,;:!?)]}"\'”’»>…'


class Composer:
    """Quản lý văn bản đang soạn (preedit). Toàn bộ chữ từ khoảng trắng gần
    nhất được giữ ở preedit để có thể thay thế bằng gõ tắt khi kết thúc."""

    def __init__(self, opts=None, macros=None, macro_enabled=True):
        self.opts = opts or Options()
        self.macros = macros if macros is not None else {}
        self.macro_enabled = macro_enabled
        self.reset()

    def reset(self):
        self.done = ''
        self.done_raw = ''
        self.word = Word(self.opts)

    def is_empty(self):
        return not self.done and not self.word

    def preedit(self):
        return self.done + self.word.text()

    def _close_word(self):
        if self.word:
            self.done += self.word.text()
            self.done_raw += self.word.raw()
            self.word = Word(self.opts)

    def key(self, ch):
        if is_word_char(ch, self.opts):
            self.word.feed(ch)
            return
        if self.opts.input_method == 'vni' and ch.isdigit() and self.word:
            if self.word.feed(ch):
                return
        self._close_word()
        self.done += ch
        self.done_raw += ch

    def backspace(self):
        """Trả về False nếu không có gì để xoá (để phím đi tới ứng dụng)."""
        if self.word:
            self.word.backspace()
            return True
        if not self.done:
            return False
        self.done = self.done[:-1]
        self.done_raw = self.done[:]  # không còn giữ được phím gốc chính xác
        # cho phép sửa tiếp từ ngay trước đó
        k = len(self.done)
        while k > 0 and self.done[k - 1].lower() in VI_LETTERS:
            k -= 1
        if k < len(self.done):
            self.word = Word.from_text(self.done[k:], self.opts)
            self.done = self.done[:k]
            self.done_raw = self.done
        return True

    def finish(self):
        """Kết thúc đoạn, áp dụng gõ tắt, trả về chuỗi cần commit."""
        text = self.preedit()
        raw = self.done_raw + self.word.raw()
        self.reset()
        if self.macro_enabled and self.macros:
            for cand in (text, raw):
                exp = expand_macro(cand, self.macros)
                if exp is not None:
                    return exp
        return text


def _lookup(key, macros):
    if key in macros:
        return macros[key]
    low = key.lower()
    if low != key and low in macros:
        exp = macros[low]
        if len(key) > 1 and key.isupper():
            return exp.upper()
        if key[0].isupper():
            return exp[:1].upper() + exp[1:]
    return None


def expand_macro(text, macros):
    if not text:
        return None
    exp = _lookup(text, macros)
    if exp is not None:
        return exp
    a = 0
    while a < len(text) and text[a] in LEADING_PUNCT:
        a += 1
    b = len(text)
    while b > a and text[b - 1] in TRAILING_PUNCT:
        b -= 1
    if (a, b) != (0, len(text)) and b > a:
        exp = _lookup(text[a:b], macros)
        if exp is not None:
            return text[:a] + exp + text[b:]
    return None
