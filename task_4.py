import re

class JSONParser:
    @staticmethod
    def serialize(obj, indent=None):
        if indent is not None:
            return JSONParser._serialize_with_indent(obj, indent)
        return JSONParser._serialize(obj)

    @staticmethod
    def _serialize(obj):
        if obj is None:
            return 'null'
        elif obj is True:
            return 'true'
        elif obj is False:
            return 'false'
        elif isinstance(obj, str):
            return f'"{JSONParser._escape_string(obj)}"'
        elif isinstance(obj, (int, float)):
            return str(obj)
        elif isinstance(obj, list):
            items = [JSONParser._serialize(item) for item in obj]
            return '[' + ','.join(items) + ']'
        elif isinstance(obj, dict):
            pairs = []
            for key, value in obj.items():
                key_str = f'"{JSONParser._escape_string(str(key))}"'
                value_str = JSONParser._serialize(value)
                pairs.append(f'{key_str}:{value_str}')
            return '{' + ','.join(pairs) + '}'
        else:
            raise TypeError(f"Тип {type(obj)} не поддерживается")

    @staticmethod
    def _escape_string(s):
        escapes = {
            '\\': '\\\\',
            '"': '\\"',
            '\b': '\\b',
            '\f': '\\f',
            '\n': '\\n',
            '\r': '\\r',
            '\t': '\\t'
        }
        result = []
        for char in s:
            if char in escapes:
                result.append(escapes[char])
            elif ord(char) < 32:
                result.append(f'\\u{ord(char):04x}')
            else:
                result.append(char)
        return ''.join(result)

    @staticmethod
    def _serialize_with_indent(obj, indent):
        def _format(obj, level):
            spaces = ' ' * (indent * level)
            next_spaces = ' ' * (indent * (level + 1))

            if isinstance(obj, dict):
                if not obj:
                    return '{}'
                items = []
                for key, value in obj.items():
                    key_str = f'"{JSONParser._escape_string(str(key))}"'
                    value_str = _format(value, level + 1)
                    items.append(f'{next_spaces}{key_str}:{value_str}')
                return '{\n' + ',\n'.join(items) + f'\n{spaces}}}'

            elif isinstance(obj, list):
                if not obj:
                    return '[]'
                items = [_format(item, level + 1) for item in obj]
                return '[\n' + ',\n'.join(f'{next_spaces}{item}' for item in items) + f'\n{spaces}]'

            else:
                return JSONParser._serialize(obj)

        return _format(obj, 0)

    @staticmethod
    def deserialize(json_str):
        parser = JSONParser()
        parser.text = json_str
        parser.pos = 0
        parser.line = 1
        parser.col = 1

        result = parser._parse_value()
        parser._skip_whitespace()

        if parser.pos < len(parser.text):
            raise JSONParserError(f"Неожиданный символ после завершения парсинга", parser.line, parser.col)

        return result

    def _parse_value(self):
        self._skip_whitespace()

        if self._check_char('n'):
            return self._parse_null()
        elif self._check_char('t'):
            return self._parse_true()
        elif self._check_char('f'):
            return self._parse_false()
        elif self._check_char('"'):
            return self._parse_string()
        elif self._check_char('[') or self._is_digit():
            return self._parse_number_or_array()
        elif self._check_char('{'):
            return self._parse_object()
        else:
            raise JSONParserError(f"Неожиданный символ: {self._current_char()}", self.line, self.col)

    def _skip_whitespace(self):
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\n\r':
            if self.text[self.pos] == '\n':
                self.line += 1
                self.col = 0
            self.pos += 1
            self.col += 1

    def _current_char(self):
        if self.pos >= len(self.text):
            return None
        return self.text[self.pos]

    def _check_char(self, char):
        return self._current_char() == char

    def _advance(self):
        char = self._current_char()
        self.pos += 1
        self.col += 1
        return char

    def _parse_null(self):
        if self.text[self.pos:self.pos + 4] != 'null':
            raise JSONParserError("Ожидалось 'null'", self.line, self.col)
        self.pos += 4
        self.col += 4
        return None

    def _parse_true(self):
        if self.text[self.pos:self.pos + 4] != 'true':
            raise JSONParserError("Ожидалось 'true'", self.line, self.col)
        self.pos += 4
        self.col += 4
        return True

    def _parse_false(self):
        if self.text[self.pos:self.pos + 5] != 'false':
            raise JSONParserError("Ожидалось 'false'", self.line, self.col)
        self.pos += 5
        self.col += 5
        return False

    def _is_digit(self):
        char = self._current_char()
        return char is not None and char.isdigit()

    def _parse_number_or_array(self):
        if self._check_char('['):
            return self._parse_array()
        else:
            return self._parse_number()

    def _parse_number(self):
        start = self.pos
        if self._check_char('-'):
            self._advance()

        if self._is_digit():
            self._advance()
            while self._is_digit():
                self._advance()
        else:
            raise JSONParserError("Некорректное число", self.line, self.col)

        if self._check_char('.'):
            self._advance()
            if not self._is_digit():
                raise JSONParserError("Некорректное число после точки", self.line, self.col)
            while self._is_digit():
                self._advance()

        if self._check_char('e') or self._check_char('E'):
            self._advance()
            if self._check_char('+') or self._check_char('-'):
                self._advance()
            if not self._is_digit():
                raise JSONParserError("Некорректная экспонента", self.line, self.col)
            while self._is_digit():
                self._advance()

        number_str = self.text[start:self.pos]
        try:
            if '.' in number_str or 'e' in number_str.lower():
                return float(number_str)
