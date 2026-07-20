import sqlite3
import csv
from tkinter import messagebox, filedialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *

class RadiologiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Informasi Inventaris Radiologi (Pro Edition)")
        self.root.geometry("950x700")
        
        self.init_db()
        self.setup_ui()
        self.refresh_tabel()

    # === 1. FUNGSI DATABASE ===
    def init_db(self):
        conn = sqlite3.connect("radiologi.db")
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alat_radiologi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_alat TEXT NOT NULL,
                jenis_radiasi TEXT NOT NULL,
                lokasi_ruangan TEXT NOT NULL,
                status_kondisi TEXT NOT NULL
            )
        """)
        
        cursor.execute("SELECT COUNT(*) FROM alat_radiologi")
        if cursor.fetchone()[0] == 0:
            data_awal = [
                ("X-Ray Konvensional", "Sinar-X (Pengion)", "Ruang Radiografi 1", "Baik"),
                ("CT Scan 128 Slice", "Sinar-X (Pengion)", "Ruang CT Scan", "Baik"),
                ("MRI 3 Tesla", "Magnet & Radio (Non-Pengion)", "Ruang MRI", "Baik"),
                ("USG 4D", "Ultrasonik (Non-Pengion)", "Ruang USG 1", "Perbaikan"),
            ]
            cursor.executemany(
                "INSERT INTO alat_radiologi (nama_alat, jenis_radiasi, lokasi_ruangan, status_kondisi) VALUES (?, ?, ?, ?)",
                data_awal,
            )
        conn.commit()
        conn.close()

    # === 2. DESAIN BENTUK APLIKASI (GUI) ===
    def setup_ui(self):
        # Header Title
        lbl_title = tb.Label(self.root, text="INVENTARIS RUANG RADIOLOGI", font=("Helvetica", 18, "bold"), bootstyle="primary")
        lbl_title.pack(pady=15)

        # --- Form Input Panel ---
        frame_input = tb.LabelFrame(self.root, text=" Form Data Alat ", bootstyle="info")
        frame_input.pack(fill="x", padx=20, pady=5)

        # Variabel untuk menampung ID saat diedit
        self.selected_id = tb.StringVar()

        tb.Label(frame_input, text="Nama Alat:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.entry_nama = tb.Entry(frame_input, width=30)
        self.entry_nama.grid(row=0, column=1, padx=10, pady=10)

        tb.Label(frame_input, text="Jenis Radiasi:").grid(row=0, column=2, sticky="w", padx=10, pady=10)
        self.combo_radiasi = tb.Combobox(
            frame_input, values=["Sinar-X (Pengion)", "Magnet & Radio (Non-Pengion)", "Ultrasonik (Non-Pengion)"], width=28
        )
        self.combo_radiasi.current(0)
        self.combo_radiasi.grid(row=0, column=3, padx=10, pady=10)

        tb.Label(frame_input, text="Lokasi Ruang:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.entry_lokasi = tb.Entry(frame_input, width=30)
        self.entry_lokasi.grid(row=1, column=1, padx=10, pady=10)

        tb.Label(frame_input, text="Status Kondisi:").grid(row=1, column=2, sticky="w", padx=10, pady=10)
        self.combo_status = tb.Combobox(frame_input, values=["Baik", "Perbaikan", "Rusak Total"], width=28)
        self.combo_status.current(0)
        self.combo_status.grid(row=1, column=3, padx=10, pady=10)

        # Tombol Aksi Form
        frame_btn_form = tb.Frame(frame_input)
        frame_btn_form.grid(row=2, column=0, columnspan=4, pady=10)

        tb.Button(frame_btn_form, text="Simpan Baru", bootstyle="success", command=self.tambah_alat, width=15).pack(side="left", padx=5)
        tb.Button(frame_btn_form, text="Update Data", bootstyle="warning", command=self.update_alat, width=15).pack(side="left", padx=5)
        tb.Button(frame_btn_form, text="Bersihkan Form", bootstyle="secondary-outline", command=self.clear_form, width=15).pack(side="left", padx=5)

        # --- Panel Pencarian & Tabel ---
        frame_data = tb.Frame(self.root)
        frame_data.pack(fill="both", expand=True, padx=20, pady=10)

        frame_search = tb.Frame(frame_data)
        frame_search.pack(fill="x", pady=5)
        
        tb.Label(frame_search, text="Cari Alat:", font=("Helvetica", 10, "bold")).pack(side="left", padx=5)
        self.entry_cari = tb.Entry(frame_search, width=40)
        self.entry_cari.pack(side="left", padx=5)
        self.entry_cari.bind("<KeyRelease>", self.cari_data) # Pencarian real-time

        # Tabel Modern
        kolom = ("ID", "Nama Alat", "Jenis Radiasi", "Lokasi Ruangan", "Status")
        self.tabel = tb.Treeview(frame_data, columns=kolom, show="headings", bootstyle="primary")

        self.tabel.heading("ID", text="ID")
        self.tabel.column("ID", width=50, anchor="center")
        self.tabel.heading("Nama Alat", text="Nama Alat")
        self.tabel.column("Nama Alat", width=220)
        self.tabel.heading("Jenis Radiasi", text="Jenis Radiasi")
        self.tabel.column("Jenis Radiasi", width=200)
        self.tabel.heading("Lokasi Ruangan", text="Lokasi Ruangan")
        self.tabel.column("Lokasi Ruangan", width=150)
        self.tabel.heading("Status", text="Status Kondisi")
        self.tabel.column("Status", width=120, anchor="center")

        self.tabel.pack(side="left", fill="both", expand=True)
        self.tabel.bind("<Double-1>", self.pilih_data) # Klik ganda untuk edit

        scrollbar = tb.Scrollbar(frame_data, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # --- Tombol Aksi Bawah ---
        frame_aksi = tb.Frame(self.root)
        frame_aksi.pack(fill="x", padx=20, pady=15)

        tb.Button(frame_aksi, text="Hapus Terpilih", bootstyle="danger", command=self.hapus_alat, width=15).pack(side="left", padx=5)
        tb.Button(frame_aksi, text="Export CSV", bootstyle="info", command=self.export_csv, width=15).pack(side="right", padx=5)

    # === 3. LOGIKA APLIKASI ===
    def refresh_tabel(self, keyword=""):
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        conn = sqlite3.connect("radiologi.db")
        cursor = conn.cursor()
        
        if keyword:
            cursor.execute("SELECT * FROM alat_radiologi WHERE nama_alat LIKE ? OR lokasi_ruangan LIKE ?", (f"%{keyword}%", f"%{keyword}%"))
        else:
            cursor.execute("SELECT * FROM alat_radiologi")
            
        for row in cursor.fetchall():
            # Mewarnai baris jika kondisinya Rusak/Perbaikan
            tag = "normal"
            if row[4] == "Rusak Total":
                tag = "danger"
            elif row[4] == "Perbaikan":
                tag = "warning"
                
            self.tabel.insert("", END, values=row, tags=(tag,)) # DIUBAH: tb.END -> END
            
        # Konfigurasi warna tag (Bawaan Ttkbootstrap)
        self.tabel.tag_configure("danger", background="#f8d7da")
        self.tabel.tag_configure("warning", background="#fff3cd")
        conn.close()

    def cari_data(self, event):
        self.refresh_tabel(self.entry_cari.get())

    def clear_form(self):
        self.selected_id.set("")
        self.entry_nama.delete(0, END)    # DIUBAH: tb.END -> END
        self.entry_lokasi.delete(0, END)  # DIUBAH: tb.END -> END
        self.combo_radiasi.current(0)
        self.combo_status.current(0)

    def tambah_alat(self):
        nama = self.entry_nama.get()
        radiasi = self.combo_radiasi.get()
        lokasi = self.entry_lokasi.get()
        status = self.combo_status.get()

        if not nama or not lokasi:
            messagebox.showwarning("Input Kosong", "Nama alat dan lokasi harus diisi!")
            return

        conn = sqlite3.connect("radiologi.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO alat_radiologi (nama_alat, jenis_radiasi, lokasi_ruangan, status_kondisi) VALUES (?, ?, ?, ?)",
            (nama, radiasi, lokasi, status),
        )
        conn.commit()
        conn.close()

        self.clear_form()
        self.refresh_tabel()
        messagebox.showinfo("Sukses", "Data alat baru berhasil ditambahkan!")

    def pilih_data(self, event):
        selected_item = self.tabel.selection()
        if not selected_item:
            return

        item = self.tabel.item(selected_item)
        data = item["values"]

        self.clear_form()
        self.selected_id.set(data[0])
        self.entry_nama.insert(0, data[1])
        self.combo_radiasi.set(data[2])
        self.entry_lokasi.insert(0, data[3])
        self.combo_status.set(data[4])

    def update_alat(self):
        if not self.selected_id.get():
            messagebox.showwarning("Pilih Data", "Klik ganda (double-click) pada tabel untuk memilih data yang akan diupdate!")
            return

        nama = self.entry_nama.get()
        radiasi = self.combo_radiasi.get()
        lokasi = self.entry_lokasi.get()
        status = self.combo_status.get()

        conn = sqlite3.connect("radiologi.db")
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE alat_radiologi SET nama_alat=?, jenis_radiasi=?, lokasi_ruangan=?, status_kondisi=? WHERE id=?",
            (nama, radiasi, lokasi, status, self.selected_id.get())
        )
        conn.commit()
        conn.close()

        self.clear_form()
        self.refresh_tabel()
        messagebox.showinfo("Sukses", "Data alat berhasil diperbarui!")

    def hapus_alat(self):
        selected_item = self.tabel.selection()
        if not selected_item:
            messagebox.showwarning("Pilih Data", "Pilih alat yang ingin dihapus terlebih dahulu!")
            return

        nama_alat = self.tabel.item(selected_item)["values"][1]
        id_alat = self.tabel.item(selected_item)["values"][0]

        if messagebox.askyesno("Konfirmasi", f"Yakin ingin menghapus '{nama_alat}'?"):
            conn = sqlite3.connect("radiologi.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM alat_radiologi WHERE id = ?", (id_alat,))
            conn.commit()
            conn.close()
            self.refresh_tabel()
            self.clear_form()

    def export_csv(self):
        conn = sqlite3.connect("radiologi.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM alat_radiologi")
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            messagebox.showwarning("Data Kosong", "Tidak ada data untuk diekspor.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Simpan Laporan Sebagai"
        )

        if file_path:
            with open(file_path, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Nama Alat", "Jenis Radiasi", "Lokasi Ruangan", "Status Kondisi"]) # Header
                writer.writerows(rows)
            messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke:\n{file_path}")

if __name__ == "__main__":
    root = tb.Window(themename="superhero") 
    app = RadiologiApp(root)
    root.mainloop()
