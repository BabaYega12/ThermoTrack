
print("=" * 45)
print("       SORTING DURASI PARKIR KENDARAAN")
print("             ALGORITMA BUBBLE SORT")
print("=" * 45)

# Data kendaraan otomatis
kendaraan = [
    "B 1234 ABC",
    "B 5678 DEF",
    "B 9012 GHI",
    "B 3456 JKL",
    "B 7890 MNO"
]

durasi = [120, 45, 180, 60, 90]

# Menampilkan data awal
print("\nDATA SEBELUM DIURUTKAN")
print("-" * 45)

for i in range(len(kendaraan)):
    print(f"{kendaraan[i]} : {durasi[i]} menit")

# Proses Bubble Sort
jumlah = len(durasi)

for i in range(jumlah - 1):
    for j in range(jumlah - 1 - i):

        if durasi[j] > durasi[j + 1]:

            # Tukar durasi
            durasi[j], durasi[j + 1] = durasi[j + 1], durasi[j]

            # Tukar kendaraan
            kendaraan[j], kendaraan[j + 1] = kendaraan[j + 1], kendaraan[j]

# Menampilkan hasil pengurutan
print("\nDATA SETELAH DIURUTKAN")
print("-" * 45)

for i in range(jumlah):
    print(f"{i + 1}. {kendaraan[i]} : {durasi[i]} menit")

print("\n" + "=" * 45)
print("       PROSES SORTING BERHASIL!")
print("=" * 45)
