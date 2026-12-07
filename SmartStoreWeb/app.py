from flask import Flask, render_template, request, redirect, url_for, flash
from dal import InventoryDAL
from business import InventoryBusiness

app = Flask(__name__)
app.secret_key = "smartstore_secret_key"

dal = InventoryDAL()
biz = InventoryBusiness(dal)


@app.route("/")
def dashboard():
    data = biz.load_dashboard()
    return render_template("dashboard.html", active="dashboard", **data)


# --- HALAMAN KATEGORI ---
@app.route("/kategori", methods=["GET", "POST"])
def kategori():
    if request.method == "POST":
        mode = request.form.get("mode", "create")
        try:
            id_kat = int(request.form["id_kategori"])
            nama_kat = request.form["nama_kategori"]
            biz.simpan_kategori(mode, id_kat, nama_kat)
            flash("Data kategori berhasil disimpan!" if mode == "create" else "Data kategori berhasil diperbarui!", "success")
            return redirect(url_for("kategori"))
        except Exception as e:
            flash(str(e), "error")

    edit_id = request.args.get("edit", type=int)
    edit_item = dal.get_kategori_by_id(edit_id) if edit_id else None
    items = dal.get_all_kategori()
    return render_template("kategori.html", active="kategori", items=items, edit_item=edit_item)


@app.route("/kategori/delete/<int:id_kategori>", methods=["POST"])
def delete_kategori(id_kategori):
    try:
        dal.delete_kategori(id_kategori)
        flash(f"Kategori ID {id_kategori} berhasil dihapus.", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("kategori"))


# --- HALAMAN PRODUK ---
@app.route("/produk", methods=["GET", "POST"])
def produk():
    if request.method == "POST":
        mode = request.form.get("mode", "create")
        try:
            data = {
                "id_produk": int(request.form["id_produk"]),
                "id_kategori": int(request.form["id_kategori"]),
                "nama_produk": request.form["nama_produk"].strip(),
                "sku": request.form["sku"].strip(),
                "harga_beli": float(request.form["harga_beli"]),
                "harga_jual": float(request.form["harga_jual"]),
                "stok_minimal": int(request.form["stok_minimal"]),
                "stok_aktual": int(request.form["stok_aktual"]),
            }
            biz.simpan_produk(mode, data)
            flash("Produk baru berhasil ditambahkan!" if mode == "create" else "Data produk berhasil diperbarui!", "success")
            return redirect(url_for("produk"))
        except Exception as e:
            flash(str(e), "error")

    edit_id = request.args.get("edit", type=int)
    edit_item = dal.get_produk_by_id(edit_id) if edit_id else None
    items = dal.get_all_produk()
    kategori_list = dal.get_all_kategori()
    return render_template("produk.html", active="produk", items=items, kategori_list=kategori_list, edit_item=edit_item)


@app.route("/produk/delete/<int:id_produk>", methods=["POST"])
def delete_produk(id_produk):
    try:
        dal.delete_produk(id_produk)
        flash(f"Produk ID {id_produk} berhasil dihapus.", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("produk"))


# --- HALAMAN SUPPLIER ---
@app.route("/supplier", methods=["GET", "POST"])
def supplier():
    if request.method == "POST":
        mode = request.form.get("mode", "create")
        try:
            data = {
                "id_supplier": int(request.form["id_supplier"]),
                "nama_supplier": request.form["nama_supplier"].strip(),
                "kontak": request.form["kontak"].strip(),
                "nomor_telepon": request.form["nomor_telepon"].strip(),
            }
            biz.simpan_supplier(mode, data)
            flash("Supplier baru berhasil ditambahkan!" if mode == "create" else "Data supplier berhasil diperbarui!", "success")
            return redirect(url_for("supplier"))
        except Exception as e:
            flash(str(e), "error")

    edit_id = request.args.get("edit", type=int)
    edit_item = dal.get_supplier_by_id(edit_id) if edit_id else None
    items = dal.get_all_supplier()
    return render_template("supplier.html", active="supplier", items=items, edit_item=edit_item)


@app.route("/supplier/delete/<int:id_supplier>", methods=["POST"])
def delete_supplier(id_supplier):
    try:
        dal.delete_supplier(id_supplier)
        flash(f"Supplier ID {id_supplier} berhasil dihapus.", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("supplier"))


# --- HALAMAN TRANSAKSI ---
@app.route("/transaksi", methods=["GET", "POST"])
def transaksi():
    if request.method == "POST":
        try:
            id_trx = int(request.form["id_transaksi"])
            id_prod = int(request.form["id_produk"])
            id_sup = int(request.form["id_supplier"])
            jenis = request.form["jenis_transaksi"]
            jml = int(request.form["jumlah"])
            biz.proses_transaksi(id_trx, id_prod, id_sup, jenis, jml)
            flash(f"Transaksi {jenis.upper()} berhasil dicatat & stok produk otomatis diperbarui!", "success")
            return redirect(url_for("transaksi"))
        except Exception as e:
            flash(str(e), "error")

    items = dal.get_all_transaksi()
    produk_list = dal.get_all_produk()
    supplier_list = dal.get_all_supplier()
    return render_template("transaksi.html", active="transaksi", items=items, produk_list=produk_list, supplier_list=supplier_list)


if __name__ == "__main__":
    app.run(debug=True)
