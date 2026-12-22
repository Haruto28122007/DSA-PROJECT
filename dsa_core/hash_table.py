from dsa_core.models import normalize_patient_id
class CustomHashTable:
    LOAD_FACTOR_THRESHOLD = 0.75 # Mở rộng bảng băm 75%
    def __init__(self, initial_capacity=16):
        if initial_capacity < 4:
            initial_capacity = 4
        self._capacity = initial_capacity  
        self._size = 0                    
        self._keys = []                   
        self._buckets = []                
        for i in range(self._capacity):
            self._buckets.append([])

    def _hash(self, key): # Hàm băm chuyển mã bệnh nhân thành vị trí lưu
        hash_value = 0
        for character in key:
            hash_value = (hash_value * 31 + ord(character)) % self._capacity
        return hash_value

    def _resize(self): # Tự động mở rộng bảng băm
        old_buckets = self._buckets # Lưu bảng băm cũ
        self._capacity = self._capacity * 2
        self._buckets = []
        for i in range(self._capacity):
            self._buckets.append([])
        for bucket in old_buckets: #Tính lại vị trí và nạp dữ liệu vào bảng mới
            for key, value in bucket:
                index = self._hash(key)
                self._buckets[index].append((key, value))
    # Cập nhật hồ sơ bệnh nhân            
    def put(self, key, value):
        key = normalize_patient_id(key) # Chuẩn hóa thành chữ in hoa
        if not key:# Kiểm tra mã bệnh nhân trống
            raise ValueError("Mã bệnh nhân không được để trống.")
        index = self._hash(key) # Tìm vị trí lưu bệnh nhân
        bucket = self._buckets[index]
        for i in range(len(bucket)): # Kiểm tra mã bệnh nhân đã tồn tại chưa
            stored_key = bucket[i][0]
            if stored_key == key:
                bucket[i] = (key, value)
                return
        load_factor = (self._size + 1) / self._capacity # Tính hệ số tải nếu thêm bệnh nhân mới
        if load_factor > self.LOAD_FACTOR_THRESHOLD:
            self._resize()
            index = self._hash(key)
        self._buckets[index].append((key, value))
        self._keys.append(key)
        self._size += 1
# Tìm kiếm thông tin bằng mã bệnh nhân
    def get(self, key):
        key = normalize_patient_id(key)
        index = self._hash(key)
        bucket = self._buckets[index]
        for stored_key, value in bucket:
            if stored_key == key:
                return value
        return None
# Kiểm tra mã bệnh nhân có tồn tại hay không
    def contains(self, key):
        key = normalize_patient_id(key)
        index = self._hash(key)
        bucket = self._buckets[index]
        for stored_key, value in bucket:
            if stored_key == key:
                return True
        return False

    def values(self):
        patient_list = []
        for key in self._keys:
            patient = self.get(key)
            patient_list.append(patient)
        return patient_list

    def __len__(self):
        return self._size
        
    def get_patient(self, patient_id):
        if not patient_id:
            return None
        patient = self.get(patient_id)
        return patient
