from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DECIMAL, Enum, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DB_USER = "root"
DB_PASSWORD = "Dedadeda12"  # Isi password MySQL Anda jika ada, biarkan "" jika tanpa password
DB_HOST = "localhost"
DB_NAME = "smartstore_db"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class CategoryModel(Base):
    __tablename__ = "kategori"

    id_kategori = Column(Integer, primary_key=True)
    nama_kategori = Column(String(50), nullable=False)

    produk_list = relationship("ProductModel", back_populates="kategori")


class ProductModel(Base):
    __tablename__ = "produk"

    id_produk = Column(Integer, primary_key=True)
    nama_produk = Column(String(100), nullable=False)
    sku = Column(String(30), unique=True, nullable=False)
    harga_beli = Column(DECIMAL(12, 2), nullable=False)
    harga_jual = Column(DECIMAL(12, 2), nullable=False)
    stok_minimal = Column(Integer, nullable=False, default=5)
    stok_aktual = Column(Integer, nullable=False, default=0)
    id_kategori = Column(Integer, ForeignKey("kategori.id_kategori", ondelete="RESTRICT"), nullable=False)

    kategori = relationship("CategoryModel", back_populates="produk_list")
    transaksi_list = relationship("TransactionModel", back_populates="produk")


class SupplierModel(Base):
    __tablename__ = "supplier"

    id_supplier = Column(Integer, primary_key=True)
    nama_supplier = Column(String(100), nullable=False)
    kontak = Column(String(50))
    nomor_telepon = Column(String(20), nullable=False)

    transaksi_list = relationship("TransactionModel", back_populates="supplier")


class TransactionModel(Base):
    __tablename__ = "transaksi_stok"

    id_transaksi = Column(Integer, primary_key=True)
    id_produk = Column(Integer, ForeignKey("produk.id_produk", ondelete="RESTRICT"), nullable=False)
    id_supplier = Column(Integer, ForeignKey("supplier.id_supplier", ondelete="RESTRICT"), nullable=False)
    jenis_transaksi = Column(Enum("masuk", "keluar"), nullable=False)
    jumlah = Column(Integer, nullable=False)
    waktu_transaksi = Column(DateTime, nullable=False, default=datetime.now)

    produk = relationship("ProductModel", back_populates="transaksi_list")
    supplier = relationship("SupplierModel", back_populates="transaksi_list")
