from dsa_core.models import normalize_patient_id



class CustomHashTable:
    LOAD_FACTOR_THRESHOLD = 0.75
    def __init__(self, initial_capacity=16):
        self._capacity = max(4, initial_capacity)
        self._size = 0
        self._keys = []  
        self._buckets = [[] for _ in range(self._capacity)]

    def _hash(self, key):
        h = 0
        for ch in key:
            h = (h * 31 + ord(ch)) % self._capacity
        return h

    def _resize(self):
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        for bucket in old_buckets:
            for key, value in bucket:
                self._buckets[self._hash(key)].append((key, value))


    def put(self, key, value):
        key = normalize_patient_id(key)
        if not key:
            raise ValueError("Mã bệnh nhân không được để trống.")
        bucket = self._buckets[self._hash(key)]
        for i, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                bucket[i] = (key, value)
                return

        if (self._size + 1) / self._capacity > self.LOAD_FACTOR_THRESHOLD:
            self._resize()

        self._buckets[self._hash(key)].append((key, value))
        self._keys.append(key)
        self._size += 1


    def get(self, key):
        key = normalize_patient_id(key)
        for stored_key, value in self._buckets[self._hash(key)]:
            if stored_key == key:
                return value
        return None


    def contains(self, key):
        key = normalize_patient_id(key)
        return any(stored == key for stored, _ in self._buckets[self._hash(key)])

    def values(self):
        return [self.get(key) for key in self._keys]

    def __len__(self):
        return self._size

    def get_patient(self, patient_id):
        if not patient_id:
            return None
        return self.get(patient_id)
