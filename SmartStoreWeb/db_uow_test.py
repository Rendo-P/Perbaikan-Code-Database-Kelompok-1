from datetime import datetime
from sqlalchemy.exc import IntegrityError
from models import SessionLocal, ProductModel, TransactionModel

def demo_unit_of_work():
    print("=== PENGUJIAN UNIT OF WORK (SQLALCHEMY SESSION) ===\n")

    # SKENARIO 1: TRANSAKSI BERHASIL (ATOMIC COMMIT)
    print("1. Menguji Transaksi Berhasil (Commit)...")
    with SessionLocal() as session:
        try:
            trx_sukses = TransactionModel(
                id_transaksi=901,
                id_produk=101,
                id_supplier=3,
                jenis_transaksi="masuk",
                jumlah=5,
                waktu_transaksi=datetime.now()
            )
            session.add(trx_sukses)
            session.commit()
            produk = session.get(ProductModel, 101)
            print(f"   [COMMIT SUKSES] Transaksi ID 901 tersimpan. Stok Produk 101 otomatis menjadi: {produk.stok_aktual}\n")
        except Exception as e:
            session.rollback()
            print(f"   [ROLLBACK] Terjadi kesalahan: {e}\n")

    # SKENARIO 2: TRANSAKSI GAGAL DI TENGAH JALAN (ATOMIC ROLLBACK)
    print("2. Menguji Transaksi Gagal (Rollback Otomatis)...")
    with SessionLocal() as session:
        try:
            # Operasi 1: Menambah produk sementara yang sah
            produk_temp = ProductModel(
                id_produk=999,
                nama_produk="Produk Uji Rollback",
                sku="TST999",
                harga_beli=1000,
                harga_jual=2000,
                stok_minimal=5,
                stok_aktual=10,
                id_kategori=1
            )
            session.add(produk_temp)

            # Operasi 2: Sengaja memasukkan transaksi dengan ID Supplier tidak valid (9999) agar memicu Foreign Key Error
            trx_gagal = TransactionModel(
                id_transaksi=902,
                id_produk=101,
                id_supplier=9999,
                jenis_transaksi="masuk",
                jumlah=5
            )
            session.add(trx_gagal)
            session.commit()
        except IntegrityError as e:
            session.rollback()
            cek_produk = session.get(ProductModel, 999)
            print("   [ROLLBACK BERHASIL] Error Foreign Key terdeteksi pada operasi kedua!")
            print(f"   Verifikasi Atomicity: Apakah Produk ID 999 ikut tersimpan? -> {cek_produk} (Dibatalkan seluruhnya)\n")

if __name__ == "__main__":
    demo_unit_of_work()
