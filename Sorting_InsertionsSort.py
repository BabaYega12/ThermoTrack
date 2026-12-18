# Project Sorting Lama Waktu Parkir
# Algoritma Insertion Sort

# Data kendaraan dan lama waktu parkir (jam)
data_parkir = [
    ["Motor Beat", 5],
    ["Motor Vario", 2],
    ["Mobil Mio", 8],
    ["Motor Verza", 1],
    ["Mobil Fazzio", 4]
]

print("====================================")
print("  APLIKASI SORTING LAMA WAKTU PARKIR")
print("          INSERTION SORT")
print("====================================")

# Menampilkan data awal
print("\nData Sebelum Diurutkan:")
for nama, durasi in data_parkir:
    print(nama, "-", durasi, "jam")

# Proses Insertion Sort
for i in range(1, len(data_parkir)):
    key = data_parkir[i]
    j = i - 1

    while j >= 0 and data_parkir[j][1] > key[1]:
        data_parkir[j + 1] = data_parkir[j]
        j -= 1

    data_parkir[j + 1] = key

# Menampilkan hasil sorting
print("\nHasil Setelah Diurutkan:")
for nama, durasi in data_parkir:
    print(nama, "-", durasi, "jam")

print("\nPengurutan Berhasil!")
