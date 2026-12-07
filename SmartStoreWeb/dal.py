from datetime import datetime
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from models import SessionLocal, CategoryModel, ProductModel, SupplierModel, TransactionModel


class InventoryDAL:
    # --- DASHBOARD (VIEW & RINGKASAN) ---
    def get_dashboard_counts(self):
        with SessionLocal() as session:
            return {
                "kategori": session.query(CategoryModel).count(),
                "produk": session.query(ProductModel).count(),
                "supplier": session.query(SupplierModel).count(),
                "transaksi": session.query(TransactionModel).count(),
            }

    def get_stok_menipis(self):
        with SessionLocal() as session:
            result = session.execute(text("SELECT * FROM V_StokMenipis")).mappings().all()
            return [dict(row) for row in result]

    def get_total_aset(self):
        with SessionLocal() as session:
            result = session.execute(text("SELECT * FROM V_TotalAset")).mappings().all()
            return [dict(row) for row in result]

    # --- KATEGORI CRUD ---
    def get_all_kategori(self):
        with SessionLocal() as session:
            return session.query(CategoryModel).order_by(CategoryModel.id_kategori).all()

    def get_kategori_by_id(self, id_kategori):
        with SessionLocal() as session:
            return session.get(CategoryModel, id_kategori)

    def create_kategori(self, id_kategori, nama_kategori):
        with SessionLocal() as session:
            obj = CategoryModel(id_kategori=id_kategori, nama_kategori=nama_kategori)
            session.add(obj)
            session.commit()

    def update_kategori(self, id_kategori, nama_kategori):
        with SessionLocal() as session:
            obj = session.get(CategoryModel, id_kategori)
            if not obj:
                raise ValueError("Kategori tidak ditemukan.")
            obj.nama_kategori = nama_kategori
            session.commit()

    def delete_kategori(self, id_kategori):
        with SessionLocal() as session:
            obj = session.get(CategoryModel, id_kategori)
            if not obj:
                raise ValueError("Kategori tidak ditemukan.")
            try:
                session.delete(obj)
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValueError("Gagal menghapus: Kategori ini masih digunakan oleh data pada tabel Produk!")

    # --- PRODUK CRUD ---
    def get_all_produk(self):
        with SessionLocal() as session:
            rows = (
                session.query(ProductModel, CategoryModel.nama_kategori)
                .join(CategoryModel, ProductModel.id_kategori == CategoryModel.id_kategori)
                .order_by(ProductModel.id_produk)
                .all()
            )
            hasil = []
            for p, nama_kat in rows:
                hasil.append({
                    "id_produk": p.id_produk,
                    "id_kategori": p.id_kategori,
                    "nama_kategori": nama_kat,
                    "nama_produk": p.nama_produk,
                    "sku": p.sku,
                    "harga_beli": float(p.harga_beli),
                    "harga_jual": float(p.harga_jual),
                    "stok_minimal": p.stok_minimal,
                    "stok_aktual": p.stok_aktual,
                })
            return hasil

    def get_produk_by_id(self, id_produk):
        with SessionLocal() as session:
            return session.get(ProductModel, id_produk)

    def create_produk(self, data):
        with SessionLocal() as session:
            try:
                obj = ProductModel(**data)
                session.add(obj)
                session.commit()
            except IntegrityError as e:
                session.rollback()
                raise ValueError(f"Gagal menyimpan produk (ID atau SKU sudah terdaftar / data tidak valid): {e.orig}")

    def update_produk(self, id_produk, data):
        with SessionLocal() as session:
            obj = session.get(ProductModel, id_produk)
            if not obj:
                raise ValueError("Produk tidak ditemukan.")
            try:
                obj.id_kategori = data["id_kategori"]
                obj.nama_produk = data["nama_produk"]
                obj.sku = data["sku"]
                obj.harga_beli = data["harga_beli"]
                obj.harga_jual = data["harga_jual"]
                obj.stok_minimal = data["stok_minimal"]
                obj.stok_aktual = data["stok_aktual"]
                session.commit()
            except IntegrityError as e:
                session.rollback()
                raise ValueError(f"Gagal memperbarui produk (SKU duplikat atau nilai melanggar batas): {e.orig}")

    def delete_produk(self, id_produk):
        with SessionLocal() as session:
            obj = session.get(ProductModel, id_produk)
            if not obj:
                raise ValueError("Produk tidak ditemukan.")
            try:
                session.delete(obj)
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValueError("Gagal menghapus: Produk ini masih tercatat pada riwayat tabel Transaksi Stok!")

    # --- SUPPLIER CRUD ---
    def get_all_supplier(self):
        with SessionLocal() as session:
            return session.query(SupplierModel).order_by(SupplierModel.id_supplier).all()

    def get_supplier_by_id(self, id_supplier):
        with SessionLocal() as session:
            return session.get(SupplierModel, id_supplier)

    def create_supplier(self, data):
        with SessionLocal() as session:
            try:
                obj = SupplierModel(**data)
                session.add(obj)
                session.commit()
            except IntegrityError as e:
                session.rollback()
                raise ValueError(f"Gagal menyimpan supplier (ID sudah ada): {e.orig}")

    def update_supplier(self, id_supplier, data):
        with SessionLocal() as session:
            obj = session.get(SupplierModel, id_supplier)
            if not obj:
                raise ValueError("Supplier tidak ditemukan.")
            obj.nama_supplier = data["nama_supplier"]
            obj.kontak = data["kontak"]
            obj.nomor_telepon = data["nomor_telepon"]
            session.commit()

    def delete_supplier(self, id_supplier):
        with SessionLocal() as session:
            obj = session.get(SupplierModel, id_supplier)
            if not obj:
                raise ValueError("Supplier tidak ditemukan.")
            try:
                session.delete(obj)
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValueError("Gagal menghapus: Supplier ini masih tercatat pada riwayat tabel Transaksi Stok!")

    # --- TRANSAKSI STOK (SP_TambahStok & ORM INSERT + TRIGGER) ---
    def get_all_transaksi(self):
        with SessionLocal() as session:
            rows = (
                session.query(TransactionModel, ProductModel.nama_produk, SupplierModel.nama_supplier)
                .join(ProductModel, TransactionModel.id_produk == ProductModel.id_produk)
                .join(SupplierModel, TransactionModel.id_supplier == SupplierModel.id_supplier)
                .order_by(TransactionModel.id_transaksi)
                .all()
            )
            hasil = []
            for t, nama_prod, nama_sup in rows:
                hasil.append({
                    "id_transaksi": t.id_transaksi,
                    "id_produk": t.id_produk,
                    "nama_produk": nama_prod,
                    "id_supplier": t.id_supplier,
                    "nama_supplier": nama_sup,
                    "jenis_transaksi": t.jenis_transaksi,
                    "jumlah": t.jumlah,
                    "waktu_transaksi": t.waktu_transaksi.strftime("%Y-%m-%d %H:%M:%S"),
                })
            return hasil

    def create_transaksi(self, id_transaksi, id_produk, id_supplier, jenis_transaksi, jumlah):
        with SessionLocal() as session:
            try:
                if jenis_transaksi == "masuk":
                    # Memanggil Stored Procedure SP_TambahStok (yang juga memicu Trigger)
                    session.execute(
                        text("CALL SP_TambahStok(:id_t, :id_p, :id_s, :jml)"),
                        {"id_t": id_transaksi, "id_p": id_produk, "id_s": id_supplier, "jml": jumlah}
                    )
                    session.commit()
                else:
                    # Insert via ORM untuk transaksi keluar (otomatis memicu TR_UpdateStokTransaksi)
                    trx = TransactionModel(
                        id_transaksi=id_transaksi,
                        id_produk=id_produk,
                        id_supplier=id_supplier,
                        jenis_transaksi="keluar",
                        jumlah=jumlah,
                        waktu_transaksi=datetime.now(),
                    )
                    session.add(trx)
                    session.commit()
            except Exception as e:
                session.rollback()
                raise ValueError(f"Transaksi gagal disimpan: {e}")
