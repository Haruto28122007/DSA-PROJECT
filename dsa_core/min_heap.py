class HeapEntry:

    def __init__( self, triage_level: int, arrival_timestamp: int, seq_num: int, patient_id: str, version: int):
        self.triage_level = triage_level
        self.arrival_timestamp = arrival_timestamp
        self.seq_num = seq_num
        self.patient_id = patient_id
        self.version = version


class CustomMinHeap:
    def __init__(self):
        self.data = []

    def has_higher_priority(self, i: int, j: int):
        a = self.data[i]
        b = self.data[j]
        if a.triage_level != b.triage_level:                    # Tiêu chí 1
            if a.triage_level < b.triage_level:
                return True
            else:
                return False
        if a.arrival_timestamp != b.arrival_timestamp:          # Tiêu chí 2
            if a.arrival_timestamp < b.arrival_timestamp:
                return True
            else:
                return False
        if a.seq_num < b.seq_num:                               # Tiêu chí 3
            return True
        else:
            return False

    def swap(self, i: int, j: int):
        temp = self.data[i]
        self.data[i] = self.data[j]
        self.data[j] = temp

    def sift_up(self, idx: int):
        while idx > 0:
            parent = (idx - 1) // 2
            if self.has_higher_priority(idx, parent):
                self.swap(idx, parent)
                idx = parent
            else:
                break

    def sift_down(self, idx: int):
        n = len(self.data)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2
            if left < n and self.has_higher_priority(left, smallest):
                smallest = left
            if right < n and self.has_higher_priority(right, smallest):
                smallest = right
            if smallest != idx:
                self.swap(idx, smallest)
                idx = smallest
            else:
                break

# Thêm bệnh nhân
    def push(self, entry: HeapEntry):
        self.data.append(entry)
        self.sift_up(len(self.data) - 1)

# Lấy bệnh nhân có độ ưu tiên cao nhất
    def pop(self):
        if len(self.data) == 0:
            return None
        top = self.data[0]
        last = self.data.pop()
        if len(self.data) > 0:
            self.data[0] = last
            self.sift_down(0)
        return top
 
# Xem bệnh nhân có độ ưu tiên cao nhất
    def peek(self):
        return self.data[0] if len(self.data) > 0 else None

    def build_heap(self, entries: list):
        self.data = list(entries)
        n = len(self.data)
        for idx in range((n // 2) - 1, -1, -1):
            self.sift_down(idx)

    def is_empty(self):
        return True if len(self.data) == 0 else False

    def __len__(self):
        return len(self.data)

    def raw_entries(self):
        return list(self.data)
