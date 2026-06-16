import re
from typing import Dict, Any, List, Optional, Tuple

class XMLNode:
    def __init__(self, tag: str, attributes: Dict[str, str] = None, text: str = "", children: List['XMLNode'] = None):
        self.tag = tag
        self.attributes = attributes or {}
        self.text = text
        self.children = children or []

    def __repr__(self):
        return f"<{self.tag} {self.attributes} text='{self.text}' children={len(self.children)}>"


class XMLSerializer:
    @staticmethod
    def serialize(node: XMLNode, indent: int = 0) -> str:
        spaces = "  " * indent
        attr_str = " ".join([f'{k}="{v}"' for k, v in node.attributes.items()])
        if attr_str:
            attr_str = " " + attr_str

        if not node.children and not node.text:
            return f"{spaces}<{node.tag}{attr_str}/>\n"

        result = f"{spaces}<{node.tag}{attr_str}>"

        if node.text and node.text.strip():
            result += node.text

        if node.children:
            if node.text and node.text.strip():
                result += "\n"
            for child in node.children:
                result += XMLSerializer.serialize(child, indent + 1)
            result += spaces
        elif node.text and not node.text.strip():
            result += "\n" + spaces

        result += f"</{node.tag}>\n"
        return result

    @staticmethod
    def deserialize(xml_string: str) -> Tuple[Optional[XMLNode], Optional[str]]:
        lines = xml_string.split('\n')
        stack = []
        root = None
        current_line = 0

        for line_num, line in enumerate(lines, 1):
            current_line = line_num
            line = line.strip()
            if not line or line.startswith('<?') or line.startswith('<!--'):
                continue

            try:
                if line.startswith('</'):
                    if not stack:
                        return None, f"Ошибка на строке {line_num}: лишний закрывающий тег {line}"
                    closing_tag = line[2:-1].strip()
                    last_node = stack.pop()
                    if last_node.tag != closing_tag:
                        return None, f"Ошибка на строке {line_num}: несоответствие тегов: ожидался </{last_node.tag}>, найден {line}"

                elif line.endswith('/>'):
                    tag_match = re.match(r'<(\w+)([^>]*)/>', line)
                    if not tag_match:
                        return None, f"Ошибка на строке {line_num}: неверный формат самозакрывающегося тега: {line}"
                    tag = tag_match.group(1)
                    attrs = XMLSerializer._parse_attributes(tag_match.group(2))
                    node = XMLNode(tag, attrs)
                    if stack:
                        stack[-1].children.append(node)
                    else:
                        root = node

                elif line.startswith('<'):
                    tag_match = re.match(r'<(\w+)([^>]*)>', line)
                    if not tag_match:
                        return None, f"Ошибка на строке {line_num}: неверный формат открывающего тега: {line}"
                    tag = tag_match.group(1)
                    attrs = XMLSerializer._parse_attributes(tag_match.group(2))

                    text_content = line[tag_match.end():-len(f"</{tag}>")].strip() if f"</{tag}>" in line else ""
                    node = XMLNode(tag, attrs, text_content)

                    if stack:
                        stack[-1].children.append(node)
                    else:
                        root = node
                    stack.append(node)

                else:
                    if stack:
                        stack[-1].text += line

            except Exception as e:
                return None, f"Ошибка на строке {line_num}: {str(e)}"

        if stack:
            return None, f"Ошибка: незакрытые теги для {[node.tag for node in stack]} (строка {current_line})"

        return root, None

    @staticmethod
    def _parse_attributes(attr_string: str) -> Dict[str, str]:
        attrs = {}
        pattern = r'(\w+)="([^"]*)"'
        matches = re.findall(pattern, attr_string)
        for key, value in matches:
            attrs[key] = value
        return attrs

    @staticmethod
    def validate(xml_string: str) -> Tuple[bool, Optional[str]]:
        _, error = XMLSerializer.deserialize(xml_string)
        if error:
            return False, error
        return True, None