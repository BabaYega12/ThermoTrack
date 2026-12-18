def merge_sort(data):
    if len(data) <= 1:
        return data

    tengah = len(data) // 2

    kiri = merge_sort(data[:tengah])
    kanan = merge_sort(data[tengah:])

    hasil = []
    i = 0
    j = 0

    while i < len(kiri) and j < len(kanan):
        if kiri[i][1] <= kanan[j][1]:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])

    return hasil


tanaman = [
    ("Tomat", 90),
    ("Cabai", 120),
    ("Terong", 100),
    ("Mentimun", 50),
    ("Kacang panjang", 45),
    ("Paprika", 110)
]

print("Data sebelum diurutkan:")
for nama, hari in tanaman:
    print(nama, "-", hari, "hari")

hasil = merge_sort(tanaman)

print("\nData setelah diurutkan:")
for nama, hari in hasil:
    print(nama, "-", hari, "hari")