kendaraan = [
    "B 1020 ABC",
    "B 1234 DEF",
    "B 1456 GHI",
    "B 1678 JKL",
    "B 1890 MNO",
    "B 2020 PQR",
    "B 2345 STU",
    "B 2567 VWX",
    "B 2789 YZA",
    "B 3000 BCD"
]

def linear_search(data, target):
    perbandingan = 0

    for i in range(len(data)):
        perbandingan += 1

        if data[i] == target:
            return i, perbandingan

    return -1, perbandingan


def binary_search(data, target):
    kiri = 0
    kanan = len(data) - 1
    perbandingan = 0

    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        perbandingan += 1

        if data[tengah] == target:
            return tengah, perbandingan

        elif data[tengah] < target:
            kiri = tengah + 1

        else:
            kanan = tengah - 1

    return -1, perbandingan


target = "B 2567 VWX"

print("=== SISTEM PENCARIAN KENDARAAN PARKIR ===")
print("Plat nomor dicari:", target)

hasil_linear, hitung_linear = linear_search(
    kendaraan, target
)

hasil_binary, hitung_binary = binary_search(
    kendaraan, target
)

print("\n--- HASIL LINEAR SEARCH ---")

if hasil_linear != -1:
    print("Kendaraan ditemukan pada indeks:", hasil_linear)
else:
    print("Kendaraan tidak ditemukan")

print("Jumlah perbandingan:", hitung_linear)
print("Time Complexity: O(n)")


print("\n--- HASIL BINARY SEARCH ---")

if hasil_binary != -1:
    print("Kendaraan ditemukan pada indeks:", hasil_binary)
else:
    print("Kendaraan tidak ditemukan")

print("Jumlah perbandingan:", hitung_binary)
print("Time Complexity: O(log n)")
