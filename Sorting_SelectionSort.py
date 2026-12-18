# Project Sorting Pemain Sepak Bola # Menggunakan Algoritma Selection Sort # Data pemain dan jumlah penghargaan Ballon d'Or
data_pemain = [
    ["Lionel Messi", 8],
    ["Cristiano Ronaldo", 5],
    ["Michel Platini", 3],
    ["Johan Cruyff", 3],
    ["Marco van Basten", 3],
    ["Franz Beckenbauer", 2],
    ["Ronaldo Nazario", 2],
    ["Alfredo Di Stefano", 2],
    ["Kevin Keegan", 2],
    ["Karl-Heinz Rummenigge", 2],
    ["Rodri", 1],
    ["Ousmane Dembele", 1],
    ["Harry Kane", 1]
]

print("========================================")
print("  SORTING PEMAIN PERAIH BALLON D'OR")
print("          SELECTION SORT")
print("========================================")

# Menampilkan data awal
print("\nData Sebelum Diurutkan:")
for nama, jumlah in data_pemain:
    print(nama, "-", jumlah, "gelar")

# Proses Selection Sort (Descending)
n = len(data_pemain)

for i in range(n):
    max_index = i

    for j in range(i + 1, n):
        if data_pemain[j][1] > data_pemain[max_index][1]:
            max_index = j

    # Menukar posisi pemain
    data_pemain[i], data_pemain[max_index] = (
        data_pemain[max_index],
        data_pemain[i]
    )

# Menampilkan hasil pengurutan
print("\nHasil Setelah Diurutkan:")
for i, (nama, jumlah) in enumerate(data_pemain, 1):
    print(i, ".", nama, "-", jumlah, "gelar")

print("\nPengurutan Berhasil!")
