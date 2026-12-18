import re

print("=" * 85)
print("             PROGRAM VALIDASI DATA KENDARAAN MENGGUNAKAN REGEX")
print("=" * 85)

data_kendaraan = [
    {
        "plat": "B 1234 ABC",
        "rangka": "MH1ABCDEF12345678",
        "mesin": "ABC123456",
        "merek": "Honda",
        "tipe": "Vario 160",
        "warna": "Hitam",
        "tahun": "2022",
        "cc": "160",
        "jenis": "Motor",
        "telepon": "081234567890"
    },
    {
        "plat": "F 123 AB",
        "rangka": "MHKL1234567890123",
        "mesin": "TOY123456",
        "merek": "Toyota",
        "tipe": "Avanza",
        "warna": "Putih",
        "tahun": "2021",
        "cc": "1500",
        "jenis": "Mobil",
        "telepon": "081298765432"
    },
    {
        "plat": "AB 1234 CD",
        "rangka": "MHFAB123456789012",
        "mesin": "SUZ123456",
        "merek": "Suzuki",
        "tipe": "Ertiga",
        "warna": "Silver",
        "tahun": "2019",
        "cc": "1400",
        "jenis": "Mobil",
        "telepon": "085678901234"
    },
    {
        "plat": "B 12345 ABC",
        "rangka": "MHKA1234567890123",
        "mesin": "DAI123456",
        "merek": "Daihatsu",
        "tipe": "Xenia",
        "warna": "Putih",
        "tahun": "2022",
        "cc": "1300",
        "jenis": "Mobil",
        "telepon": "081234567890"
    },
    {
        "plat": "B 8888 JK",
        "rangka": "MHFABC12345678901",
        "mesin": "HONDA@123",
        "merek": "Honda",
        "tipe": "Supra X",
        "warna": "Merah",
        "tahun": "2021",
        "cc": "125",
        "jenis": "Motor",
        "telepon": "081234567890"
    }
]

pola = {
    "plat": r"^[A-Z]{1,2}\s[0-9]{1,4}\s[A-Z]{1,3}$",
    "rangka": r"^[A-HJ-NPR-Z0-9]{17}$",
    "mesin": r"^[A-Z0-9]{5,15}$",
    "merek": r"^[a-zA-Z0-9 ]+$",
    "tipe": r"^[a-zA-Z0-9 ]+$",
    "warna": r"^[a-zA-Z ]+$",
    "tahun": r"^(19[0-9]{2}|20[0-9]{2})$",
    "cc": r"^[0-9]{2,5}$",
    "jenis": r"^(Motor|Mobil|Truk)$",
    "telepon": r"^08[0-9]{8,11}$"
}

def validasi(data, pola):
    return bool(re.fullmatch(pola, str(data)))

total_valid = 0
total_tidak_valid = 0

for nomor, kendaraan in enumerate(data_kendaraan, start=1):

    print("\n" + "=" * 85)
    print(f"DATA KENDARAAN KE-{nomor}")
    print("=" * 85)

    valid = 0
    tidak_valid = 0

    for kolom, nilai in kendaraan.items():
        status = validasi(nilai, pola[kolom])

        if status:
            print(f"{kolom.upper():<15}: {nilai:<25} [VALID]")
            valid += 1
        else:
            print(f"{kolom.upper():<15}: {nilai:<25} [TIDAK VALID]")
            tidak_valid += 1

    if tidak_valid == 0:
        print("STATUS KENDARAAN: SEMUA DATA VALID")
        total_valid += 1
    else:
        print("STATUS KENDARAAN: DATA PERLU DIPERIKSA")
        total_tidak_valid += 1

print("\n" + "=" * 85)
print("                 RINGKASAN HASIL VALIDASI")
print("=" * 85)

print("Total kendaraan       :", len(data_kendaraan))
print("Kendaraan valid       :", total_valid)
print("Kendaraan tidak valid :", total_tidak_valid)

print("=" * 85)
