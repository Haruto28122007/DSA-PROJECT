"""REQ-5. Mỗi nút lưu các mã có cùng tiền tố theo thứ tự chèn."""
from unicodedata import normalize
from dsa_core.models import normalize_patient_id


def normalized_name(text):
    return normalize("NFC", " ".join(text.split()).casefold())


class TrieNode:
    __slots__ = ("children", "ids")

    def __init__(self):
        self.children = {}
        self.ids = []


class CustomTrie:
    def __init__(self):
        self.root = TrieNode()
        self._names = {}

    def insert(self, full_name: str, patient_id: str) -> None:
        name = normalized_name(full_name)
        # [MÃ IN HOA | Duy] Tránh lưu hai mã chỉ khác hoa/thường tại cùng nút.
        pid = normalize_patient_id(patient_id)
        if not name or not pid:
            raise ValueError("Tên và mã bệnh nhân phải khác rỗng.")
        if pid in self._names:
            if self._names[pid] != name:
                raise ValueError("Mã đã gắn với tên khác.")
            return
        node = self.root
        for char in name:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
            node.ids.append(pid)
        self._names[pid] = name

    def search_prefix(self, prefix: str, limit: int = 20) -> list:
        if type(limit) is not int:
            raise TypeError("Giới hạn phải là số nguyên.")
        key = normalized_name(prefix)
        if not key or limit <= 0:
            return []
        node = self.root
        for char in key:
            node = node.children.get(char)
            if node is None:
                return []
        return node.ids[:limit]
