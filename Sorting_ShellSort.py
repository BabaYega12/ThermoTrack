def shell_sort(data):
    n = len(data)
    gap = n // 2

    while gap > 0:
        for i in range(gap, n):
            temp = data[i]
            j = i

            while j >= gap and data[j - gap][1] > temp[1]:
                data[j] = data[j - gap]
                j -= gap

            data[j] = temp

        gap //= 2

    return data


# Data nama tanaman dan harga
tanaman = [
    ["Mawar", 25000],
    ["Anggrek", 50000],
    ["Melati", 15000],
    ["Monstera", 75000],
    ["Lidah Mertua", 30000],
    ["Aglonema", 100000],
    ["Kaktus", 20000],
    ["Kuping Gajah", 60000],
    ["Sirih Gading", 40000],
    ["Bougenville", 90000]
]

print("===================================")
print("  PROGRAM SHELL SORT TANAMAN HIAS")
print("===================================")

print("\nData sebelum diurutkan:")
for nama, harga in tanaman:
    print(f"{nama:<20} Rp{harga:,}")

shell_sort(tanaman)

print("\nData setelah diurutkan (Termurah):")
for nama, harga in tanaman:
    print(f"{nama:<20} Rp{harga:,}")

print("\nPengurutan berhasil!")
