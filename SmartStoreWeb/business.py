class InventoryBusiness:
    def __init__(self, dal):
        self.dal = dal

    # --- Dashboard ---
    def load_dashboard(self):
        return {
            "counts": self.dal.get_dashboard_counts(),
            "stok_menipis": self.dal.get_stok_menipis(),
            "total_aset": self.dal.get_total_aset(),
        }

    # --- Kategori ---
    def simpan_kategori(self, mode, id_kategori, nama_kategori):
        if not nama_kategori or not nama_kategori.strip():
            raise ValueError("Nama kategori tidak boleh kosong.")
        if mode == "create":
            if self.dal.get_kategori_by_id(id_kategori):
                raise ValueError(f"ID Kategori {id_kategori} sudah digunakan.")
            self.dal.create_kategori(id_kategori, nama_kategori.strip())
        else:
            self.dal.update_kategori(id_kategori, nama_kategori.strip())

    # --- Produk ---
    def simpan_produk(self, mode, data):
        if data["harga_beli"] < 0 or data["harga_jual"] < 0:
            raise ValueError("Harga beli dan harga jual tidak boleh negatif.")
        if data["harga_jual"] < data["harga_beli"]:
            raise ValueError("Harga jual tidak boleh lebih rendah dari harga beli.")
        if data["stok_minimal"] < 0 or data["stok_aktual"] < 0:
            raise ValueError("Stok minimal dan stok aktual tidak boleh negatif.")

        if mode == "create":
            if self.dal.get_produk_by_id(data["id_produk"]):
                raise ValueError(f"ID Produk {data['id_produk']} sudah digunakan.")
            self.dal.create_produk(data)
        else:
            self.dal.update_produk(data["id_produk"], data)

    # --- Supplier ---
    def simpan_supplier(self, mode, data):
        if not data["nama_supplier"].strip() or not data["nomor_telepon"].strip():
            raise ValueError("Nama supplier dan nomor telepon wajib diisi.")
        if mode == "create":
            if self.dal.get_supplier_by_id(data["id_supplier"]):
                raise ValueError(f"ID Supplier {data['id_supplier']} sudah digunakan.")
            self.dal.create_supplier(data)
        else:
            self.dal.update_supplier(data["id_supplier"], data)

    # --- Transaksi ---
    def proses_transaksi(self, id_transaksi, id_produk, id_supplier, jenis_transaksi, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah transaksi harus lebih dari 0.")
        produk = self.dal.get_produk_by_id(id_produk)
        if not produk:
            raise ValueError("Produk tidak ditemukan.")
        if jenis_transaksi == "keluar" and produk.stok_aktual < jumlah:
            raise ValueError(f"Stok tidak mencukupi! Stok '{produk.nama_produk}' saat ini hanya {produk.stok_aktual} unit.")
        self.dal.create_transaksi(id_transaksi, id_produk, id_supplier, jenis_transaksi, jumlah)
