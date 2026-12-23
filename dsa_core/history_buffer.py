class RecentHistoryBuffer:
    
    def __init__(self):
        self._completed_records = []

    def append(self, record) -> None:
        
        if record is None:
            raise ValueError("Bản ghi hoàn tất (record) không được là None.")
        self._completed_records.append(record)

    def get_recent(self, k: int) -> list:
       
        if not isinstance(k, int) or isinstance(k, bool):
            raise TypeError("Tham số k phải là số nguyên (int).")
        if k <= 0 or not self._completed_records:
            return []

        result = []
        start_idx = len(self._completed_records) - 1
        stop_idx = max(-1, len(self._completed_records) - 1 - k)
        for i in range(start_idx, stop_idx, -1):
            result.append(self._completed_records[i])
        return result

    def __len__(self) -> int:
        return len(self._completed_records)
