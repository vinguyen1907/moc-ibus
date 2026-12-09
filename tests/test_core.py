# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from moc.core import Composer, Options, Word  # noqa: E402


def typ(keys, **kw):
    """Gõ một chuỗi phím, trả về văn bản (các từ cách nhau bởi dấu cách)."""
    macros = kw.pop('macros', {})
    c = Composer(Options(**kw), macros)
    out = []
    for ch in keys:
        if ch == ' ':
            out.append(c.finish() + ' ')
        elif ch == '<':
            c.backspace()
        else:
            c.key(ch)
    out.append(c.finish())
    return ''.join(out)


TELEX = {
    # cơ bản
    'vieejt': 'việt', 'Vieejt Nam': 'Việt Nam', 'tieengs': 'tiếng',
    'ddi': 'đi', 'dduowcj': 'được', 'nguowif': 'người', 'nguoiwf': 'người',
    'truwowngf': 'trường', 'truongwf': 'trường', 'thuowr': 'thuở',
    'huow': 'huơ', 'huouw': 'hươu', 'muwa': 'mưa', 'muaw': 'mưa',
    'quas': 'quá', 'quyf': 'quỳ', 'quoocs': 'quốc', 'gif': 'gì',
    'giaf': 'già', 'gieengs': 'giếng', 'giuwax': 'giữa', 'ginf': 'gìn',
    'hoaf': 'hòa', 'hoaf ': 'hòa ', 'thuys': 'thúy', 'hoef': 'hòe',
    'hoafn': 'hoàn', 'hoanf': 'hoàn', 'toans': 'toán', 'khuyur': 'khuỷu',
    'nguyeenx': 'nguyễn', 'chuyeenj': 'chuyện', 
    'ooong': 'oong', 'xooong': 'xoong', 'cuar': 'của', 'muaf': 'mùa',
    'kias': 'kía', 'yeeu': 'yêu', 'yeeus': 'yếu', 'ruowuj': 'rượu',
    'hoawcj': 'hoặc', 'khoer': 'khỏe', 'tuaanf': 'tuần', 'luaatj': 'luật',
    'thuee': 'thuê', 'aw': 'ă', 'w': 'ư', 'tw': 'tư', 'nhw': 'như',
    'wf': 'ừ', 'ww': 'w', 'DDaay': 'Đây', 'VIEEJT': 'VIỆT', 'TRUWOWNGF': 'TRƯỜNG',
    'mootj': 'một', 'hai': 'hai', 'baon': 'baon',
    # vần iêu, quy + phụ âm cuối
    'nhieeuf': 'nhiều', 'nhieufe': 'nhiều', 'hieeur': 'hiểu', 'ddieeuf': 'điều',
    'kieeur': 'kiểu', 'chieeuf': 'chiều', 'tieeu': 'tiêu', 'lieeuj': 'liệu',
    'thieeus': 'thiếu', 'quynhf': 'quỳnh', 'quyts': 'quýt', 'huynhf': 'huỳnh',
    # gõ dấu tự do
    'tieesng': 'tiếng', 'tiengse': 'tiếng', 'tienges': 'tiếng', 'vietje': 'việt',
    'duongw': 'dương', 'nguoiwf': 'người', 'nguoifw': 'người',
    'duwcjd': 'đực', 'hocj': 'học', 'hojc': 'học',
    # huỷ dấu
    'pussh': 'push', 'Pussh': 'Push', 'pussh!': 'push!',
    'vietss': 'viets', 'mass': 'mas', 'ass': 'as', 'aaa': 'aa', 'ddd': 'dd', 'cass': 'cas', 'aww': 'aw',
    # đổi dấu
    'asf': 'à', 'asz': 'a', 'tooi': 'tôi', 'tooisf': 'tồi',
    # khôi phục từ tiếng Anh
    'windows': 'windows', 'expression': 'expression', 'facebook': 'facebook',
    'google': 'google', 'lists': 'lists', 'string': 'string',
    'hello': 'hello', 'linux': 'linux', 'ubuntu': 'ubuntu',
    # chữ số và dấu câu
    'vieejt2026': 'việt2026', 'xin chaof, banj!': 'xin chào, bạn!',
    '(vieejt)': '(việt)',
    # xoá lùi
    'tieengs<': 'tiến', 'tieengs<g': 'tiếng', 'vieejt<<': 'vi',
    'nguoiwf<<': 'ngu', 'abc. <': 'abc. ',
    'ab.<c': 'abc',
}

VNI = {
    'vie65t': 'việt', 'Vie65t Nam': 'Việt Nam', 'tie61ng': 'tiếng',
    'd9i': 'đi', 'd9uo75c': 'được', 'nguoi72': 'người', 'truong72': 'trường',
    'thuo73': 'thuở', 'nhie6u2': 'nhiều', 'hie6u3': 'hiểu', 'quynh2': 'quỳnh', 'qua1': 'quá', 'hoa2': 'hòa', 'hoa8c5': 'hoặc',
    'a11': 'a1', 'nam 2026': 'nam 2026', 'tieng61': 'tiếng',
}


class TestTelex(unittest.TestCase):
    def test_table(self):
        for keys, exp in TELEX.items():
            with self.subTest(keys=keys):
                self.assertEqual(typ(keys), exp)

    def test_new_style(self):
        self.assertEqual(typ('hoaf', old_style=False), 'hoà')
        self.assertEqual(typ('thuys', old_style=False), 'thuý')
        self.assertEqual(typ('hoafn', old_style=False), 'hoàn')
        self.assertEqual(typ('quys', old_style=False), 'quý')

    def test_no_spell_check(self):
        self.assertNotEqual(typ('windows', spell_check=False), 'windows')


class TestVNI(unittest.TestCase):
    def test_table(self):
        for keys, exp in VNI.items():
            with self.subTest(keys=keys):
                self.assertEqual(typ(keys, input_method='vni'), exp)


class TestMacro(unittest.TestCase):
    M = {'vn': 'Việt Nam', 'ko': 'không', 'dc': 'được', 'btw': 'by the way',
         'sig': 'Trân trọng,\nAn'}

    def test_basic(self):
        self.assertEqual(typ('vn ', macros=self.M), 'Việt Nam ')
        self.assertEqual(typ('Vn ', macros=self.M), 'Việt Nam ')
        self.assertEqual(typ('VN ', macros=self.M), 'VIỆT NAM ')
        self.assertEqual(typ('ko ', macros=self.M), 'không ')
        self.assertEqual(typ('Ko ', macros=self.M), 'Không ')
        self.assertEqual(typ('vn, ', macros=self.M), 'Việt Nam, ')
        self.assertEqual(typ('(vn) ', macros=self.M), '(Việt Nam) ')
        self.assertEqual(typ('sig', macros=self.M), 'Trân trọng,\nAn')
        self.assertEqual(typ('vnx ', macros=self.M), 'vnx ')

    def test_raw_key(self):
        # "dd" hiển thị "đ", vẫn khớp gõ tắt theo phím gốc
        self.assertEqual(typ('dd', macros={'dd': 'đã'}), 'đã')


class TestRoundTrip(unittest.TestCase):
    WORDS = ('người trường được thuở hươu quốc giếng nguyễn khuỷu hoặc '
             'việt tiếng đi gì của mưa xoong yêu rượu Đây TRƯỜNG').split()

    def test_from_text(self):
        for m in ('telex', 'vni'):
            for w in self.WORDS:
                with self.subTest(m=m, w=w):
                    self.assertEqual(Word.from_text(w, Options(m)).text(), w)


if __name__ == '__main__':
    unittest.main()
