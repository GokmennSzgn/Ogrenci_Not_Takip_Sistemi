import json
from pathlib import Path
import statistics
import tkinter as tk
from tkinter import messagebox, ttk

DOSYA_YOLU = Path("notlar.json")


def harf_notu_hesapla(ortalama: float) -> str:
    if ortalama >= 90:
        return "AA"
    if ortalama >= 85:
        return "BA"
    if ortalama >= 80:
        return "BB"
    if ortalama >= 75:
        return "CB"
    if ortalama >= 65:
        return "CC"
    if ortalama >= 50:
        return "DC"
    return "FF"


class NotTakipUygulamasi:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Öğrenci Not Takip Sistemi")
        self.root.geometry("900x540")

        self.veri: dict = self.verileri_yukle()
        self._arayuz_kur()
        self.ogrenci_listesini_yenile()

    def verileri_yukle(self) -> dict:
        if not DOSYA_YOLU.exists():
            return {}
        icerik = DOSYA_YOLU.read_text(encoding="utf-8").strip()
        return json.loads(icerik) if icerik else {}

    def verileri_kaydet(self) -> None:
        DOSYA_YOLU.write_text(
            json.dumps(self.veri, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _arayuz_kur(self) -> None:
        ana_cerceve = ttk.Frame(self.root, padding=12)
        ana_cerceve.pack(fill="both", expand=True)

        # Sol panel: Öğrenci ve Not girişi
        sol = ttk.LabelFrame(ana_cerceve, text="Kayıt / Not Girişi", padding=10)
        sol.pack(side="left", fill="y", padx=(0, 10))

        ttk.Label(sol, text="Öğrenci No").grid(row=0, column=0, sticky="w")
        self.no_entry = ttk.Entry(sol, width=24)
        self.no_entry.grid(row=1, column=0, pady=(0, 8))

        ttk.Label(sol, text="Ad Soyad").grid(row=2, column=0, sticky="w")
        self.ad_entry = ttk.Entry(sol, width=24)
        self.ad_entry.grid(row=3, column=0, pady=(0, 8))

        ttk.Button(sol, text="Öğrenci Ekle", command=self.ogrenci_ekle).grid(
            row=4, column=0, sticky="ew", pady=(0, 14)
        )

        ttk.Separator(sol, orient="horizontal").grid(
            row=5, column=0, sticky="ew", pady=(0, 10)
        )

        ttk.Label(sol, text="Ders Adı").grid(row=6, column=0, sticky="w")
        self.ders_entry = ttk.Entry(sol, width=24)
        self.ders_entry.grid(row=7, column=0, pady=(0, 8))

        ttk.Label(sol, text="Vize (0-100)").grid(row=8, column=0, sticky="w")
        self.vize_entry = ttk.Entry(sol, width=24)
        self.vize_entry.grid(row=9, column=0, pady=(0, 8))

        ttk.Label(sol, text="Final (0-100)").grid(row=10, column=0, sticky="w")
        self.final_entry = ttk.Entry(sol, width=24)
        self.final_entry.grid(row=11, column=0, pady=(0, 8))

        ttk.Button(sol, text="Not Kaydet / Güncelle", command=self.not_kaydet).grid(
            row=12, column=0, sticky="ew"
        )

        # Sağ panel: Öğrenci seçimi, not tablosu ve ders istatistiği
        sag = ttk.Frame(ana_cerceve)
        sag.pack(side="right", fill="both", expand=True)

        ust_bar = ttk.Frame(sag)
        ust_bar.pack(fill="x", pady=(0, 8))

        ttk.Label(ust_bar, text="Öğrenci Seç:").pack(side="left")
        self.ogrenci_combo = ttk.Combobox(ust_bar, state="readonly", width=34)
        self.ogrenci_combo.pack(side="left", padx=8)
        self.ogrenci_combo.bind("<<ComboboxSelected>>", self.tablo_yenile)

        ttk.Button(ust_bar, text="Öğrenci Sil", command=self.ogrenci_sil).pack(
            side="left"
        )

        sutunlar = ("ders", "vize", "final", "ortalama", "harf")
        self.tablo = ttk.Treeview(sag, columns=sutunlar, show="headings", height=14)
        basliklar = {
            "ders": "Ders",
            "vize": "Vize",
            "final": "Final",
            "ortalama": "Ortalama",
            "harf": "Harf",
        }
        for col, metin in basliklar.items():
            self.tablo.heading(col, text=metin)
            self.tablo.column(col, width=110, anchor="center")
        self.tablo.pack(fill="both", expand=True)

        tablo_alt = ttk.Frame(sag)
        tablo_alt.pack(fill="x", pady=(6, 0))
        ttk.Button(tablo_alt, text="Seçili Dersi Sil", command=self.ders_sil).pack(
            side="left"
        )

        # Ders bazlı ortalama ve standart sapma
        istat_bar = ttk.LabelFrame(sag, text="Ders İstatistikleri", padding=10)
        istat_bar.pack(fill="x", pady=(10, 0))

        ttk.Label(istat_bar, text="Ders:").pack(side="left")
        self.istat_ders_entry = ttk.Entry(istat_bar, width=20)
        self.istat_ders_entry.pack(side="left", padx=6)

        ttk.Button(
            istat_bar, text="Hesapla", command=self.ders_istatistigi_goster
        ).pack(side="left")

        self.istat_label = ttk.Label(
            istat_bar, text="Ortalama: - | Standart Sapma: -"
        )
        self.istat_label.pack(side="left", padx=12)

    def _secili_ogrenci_no(self) -> str | None:
        secili = self.ogrenci_combo.get()
        if not secili:
            return None
        return secili.split(" - ", 1)[0].strip()

    def ogrenci_ekle(self) -> None:
        no = self.no_entry.get().strip()
        ad = self.ad_entry.get().strip()
        if not no or not ad:
            messagebox.showwarning("Eksik Bilgi", "Öğrenci no ve ad soyad gerekli.")
            return
        if no in self.veri:
            messagebox.showerror("Hata", "Bu öğrenci numarası zaten kayıtlı.")
            return

        self.veri[no] = {"ad": ad, "dersler": {}}
        self.verileri_kaydet()
        self.ogrenci_listesini_yenile(secili_no=no)
        self.no_entry.delete(0, tk.END)
        self.ad_entry.delete(0, tk.END)

    def ogrenci_sil(self) -> None:
        no = self._secili_ogrenci_no()
        if not no or no not in self.veri:
            messagebox.showwarning("Uyarı", "Silmek için bir öğrenci seçin.")
            return

        ad = self.veri[no]["ad"]
        onay = messagebox.askyesno(
            "Onay", f"{no} - {ad} kaydını ve tüm notlarını silmek istiyor musunuz?"
        )
        if not onay:
            return

        del self.veri[no]
        self.verileri_kaydet()
        self.ogrenci_combo.set("")
        self.ogrenci_listesini_yenile()

    def ders_sil(self) -> None:
        no = self._secili_ogrenci_no()
        if not no or no not in self.veri:
            messagebox.showwarning("Uyarı", "Önce bir öğrenci seçin.")
            return

        secili_satir = self.tablo.selection()
        if not secili_satir:
            messagebox.showwarning("Uyarı", "Tablodan silmek istediğiniz dersi seçin.")
            return

        ders_adi = str(self.tablo.item(secili_satir[0], "values")[0])
        dersler = self.veri[no].get("dersler", {})
        if ders_adi not in dersler:
            messagebox.showerror("Hata", "Ders kaydı bulunamadı.")
            return

        onay = messagebox.askyesno(
            "Onay", f"{ders_adi} dersini silmek istiyor musunuz?"
        )
        if not onay:
            return

        del dersler[ders_adi]
        self.verileri_kaydet()
        self.tablo_yenile()

    def _not_oku(self, metin: str, etiket: str) -> float | None:
        try:
            deger = float(metin.replace(",", ".").strip())
        except ValueError:
            messagebox.showerror("Hata", f"{etik} için geçerli bir sayı girin.")
            return None
        if not (0 <= deger <= 100):
            messagebox.showerror("Hata", f"{etik} notu 0-100 arasında olmalı.")
            return None
        return deger

    def not_kaydet(self) -> None:
        no = self._secili_ogrenci_no()
        if not no or no not in self.veri:
            messagebox.showwarning("Uyarı", "Önce bir öğrenci seçin.")
            return

        ders = self.ders_entry.get().strip()
        if not ders:
            messagebox.showwarning("Uyarı", "Ders adı boş olamaz.")
            return

        vize = self._not_oku(self.vize_entry.get(), "Vize")
        if vize is None:
            return
        final = self._not_oku(self.final_entry.get(), "Final")
        if final is None:
            return

        self.veri[no]["dersler"][ders] = {"vize": vize, "final": final}
        self.verileri_kaydet()
        self.tablo_yenile()
        self.ders_entry.delete(0, tk.END)
        self.vize_entry.delete(0, tk.END)
        self.final_entry.delete(0, tk.END)

    def ogrenci_listesini_yenile(self, secili_no: str | None = None) -> None:
        secenekler = [
            f"{no} - {detay['ad']}" for no, detay in self.veri.items()
        ]
        self.ogrenci_combo["values"] = secenekler

        if secili_no and secili_no in self.veri:
            self.ogrenci_combo.set(f"{secili_no} - {self.veri[secili_no]['ad']}")
        elif secenekler and not self.ogrenci_combo.get():
            self.ogrenci_combo.current(0)

        self.tablo_yenile()

    def tablo_yenile(self, _event=None) -> None:
        for satir in self.tablo.get_children():
            self.tablo.delete(satir)

        no = self._secili_ogrenci_no()
        if not no or no not in self.veri:
            return

        dersler = self.veri.get(no, {}).get("dersler", {})
        for ders_adi, notlar in dersler.items():
            ort = round(notlar["vize"] * 0.4 + notlar["final"] * 0.6, 2)
            harf = harf_notu_hesapla(ort)
            self.tablo.insert(
                "",
                "end",
                values=(ders_adi, notlar["vize"], notlar["final"], f"{ort:.2f}", harf),
            )

    def ders_istatistigi_goster(self) -> None:
        ders_hedef = self.istat_ders_entry.get().strip().lower()
        if not ders_hedef:
            messagebox.showwarning("Uyarı", "İstatistik için ders adı girin.")
            return

        ortalamalar: list[float] = []
        for detay in self.veri.values():
            for ders_adi, notlar in detay.get("dersler", {}).items():
                if ders_adi.lower() == ders_hedef:
                    ort = notlar["vize"] * 0.4 + notlar["final"] * 0.6
                    ortalamalar.append(ort)

        if not ortalamalar:
            self.istat_label.config(text="Bu ders için kayıt bulunamadı.")
            return

        ort = statistics.mean(ortalamalar)
        if len(ortalamalar) >= 2:
            std = statistics.pstdev(ortalamalar)
            std_metin = f"{std:.2f}"
        else:
            std_metin = "En az 2 öğrenci gerekli"

        self.istat_label.config(
            text=f"Ortalama: {ort:.2f} | Standart Sapma: {std_metin}"
        )


if __name__ == "__main__":
    pencere = tk.Tk()
    NotTakipUygulamasi(pencere)
    pencere.mainloop()
