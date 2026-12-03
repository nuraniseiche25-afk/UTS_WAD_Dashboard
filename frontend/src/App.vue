<script setup>
import { ref, computed, onMounted } from 'vue'

const API = 'http://127.0.0.1:8000'
const BATAS_MENIPIS = 3

const buku = ref([])
const status = ref('loading') // loading | error | success
const cari = ref('')
const urutan = ref('asc')
const tampilForm = ref(false)
const pesanForm = ref('')
const form = ref({ judul: '', penulis: '', kategori: '', stok: 0 })

async function ambilBuku() {
  status.value = 'loading'
  try {
    const res = await fetch(`${API}/buku`)
    if (!res.ok) throw new Error('Server membalas ' + res.status)
    buku.value = await res.json()
    status.value = 'success'
  } catch (e) {
    status.value = 'error'
  }
}

async function tambahBuku() {
  pesanForm.value = ''
  try {
    const res = await fetch(`${API}/buku`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        judul: form.value.judul,
        penulis: form.value.penulis,
        kategori: form.value.kategori,
        stok: form.value.stok,
      }),
    })
    if (!res.ok) throw new Error('Data tidak valid, cek semua isian')
    form.value = { judul: '', penulis: '', kategori: '', stok: 0 }
    tampilForm.value = false
    await ambilBuku()
  } catch (e) {
    pesanForm.value = e.message
  }
}

async function hapusBuku(id) {
  try {
    const res = await fetch(`${API}/buku/${id}`, { method: 'DELETE' })
    if (!res.ok) throw new Error()
    await ambilBuku()
  } catch (e) {
    alert('Gagal menghapus buku')
  }
}

const hasilCari = computed(() => {
  const kata = cari.value.toLowerCase()
  return buku.value.filter(
    (b) =>
      b.judul.toLowerCase().includes(kata) ||
      b.penulis.toLowerCase().includes(kata)
  )
})

const hasilUrut = computed(() =>
  [...hasilCari.value].sort((a, b) =>
    urutan.value === 'asc'
      ? a.judul.localeCompare(b.judul)
      : b.judul.localeCompare(a.judul)
  )
)

const totalBuku = computed(() => buku.value.length)
const menipisHabis = computed(
  () => buku.value.filter((b) => b.stok <= BATAS_MENIPIS).length
)
const jumlahKategori = computed(
  () =>
    buku.value
      .map((b) => b.kategori)
      .filter((k, i, arr) => arr.indexOf(k) === i).length
)
const totalEksemplar = computed(() =>
  buku.value.reduce((jumlah, b) => jumlah + b.stok, 0)
)

function labelStatus(stok) {
  if (stok === 0) return 'Stok Habis'
  if (stok <= BATAS_MENIPIS) return 'Menipis'
  return 'Tersedia'
}

onMounted(ambilBuku)
</script>

<template>
  <div class="halaman">
    <h1>Dashboard Perpustakaan</h1>

    <div class="tiles">
      <div class="tile"><span>Total Buku</span><b>{{ totalBuku }}</b></div>
      <div class="tile"><span>Stok Menipis + Habis</span><b>{{ menipisHabis }}</b></div>
      <div class="tile"><span>Jumlah Kategori</span><b>{{ jumlahKategori }}</b></div>
      <div class="tile"><span>Total Eksemplar</span><b>{{ totalEksemplar }}</b></div>
    </div>

    <div class="toolbar">
      <input v-model="cari" placeholder="Cari judul atau penulis..." />
      <button @click="urutan = 'asc'" :class="{ aktif: urutan === 'asc' }">A-Z</button>
      <button @click="urutan = 'desc'" :class="{ aktif: urutan === 'desc' }">Z-A</button>
      <button class="tambah" @click="tampilForm = !tampilForm">
        {{ tampilForm ? 'Tutup' : '+ Tambah Buku' }}
      </button>
    </div>

    <form v-if="tampilForm" class="form" @submit.prevent="tambahBuku">
      <input v-model="form.judul" placeholder="Judul" required />
      <input v-model="form.penulis" placeholder="Penulis" required />
      <input v-model="form.kategori" placeholder="Kategori" required />
      <input v-model.number="form.stok" type="number" min="0" placeholder="Stok" required />
      <button type="submit" class="tambah">Simpan</button>
      <p v-if="pesanForm" class="pesan-error">{{ pesanForm }}</p>
    </form>

    <p v-if="status === 'loading'" class="info">Memuat data...</p>
    <div v-else-if="status === 'error'" class="info pesan-error">
      Gagal terhubung ke backend. Pastikan server FastAPI jalan.
      <button @click="ambilBuku">Coba lagi</button>
    </div>
    <p v-else-if="hasilUrut.length === 0" class="info">Buku tidak ditemukan.</p>

    <div v-else class="tabel-bungkus">
      <table>
        <thead>
          <tr>
            <th>Judul</th><th>Penulis</th><th>Kategori</th>
            <th>Stok</th><th>Status</th><th>Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="b in hasilUrut" :key="b.id">
            <td>{{ b.judul }}</td>
            <td>{{ b.penulis }}</td>
            <td>{{ b.kategori }}</td>
            <td>{{ b.stok }}</td>
            <td>
              <span
                class="badge"
                :class="{
                  tersedia: b.stok > BATAS_MENIPIS,
                  menipis: b.stok > 0 && b.stok <= BATAS_MENIPIS,
                  habis: b.stok === 0,
                }"
              >{{ labelStatus(b.stok) }}</span>
            </td>
            <td><button class="hapus" @click="hapusBuku(b.id)">Hapus</button></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style>
body { margin: 0; font-family: Arial, sans-serif; background: #f4f6f8; color: #222; }
.halaman { max-width: 1100px; margin: 0 auto; padding: 16px; }
h1 { margin: 8px 0 16px; }
.tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
.tile { background: #fff; border-radius: 8px; padding: 14px; box-shadow: 0 1px 3px #0002; }
.tile span { display: block; font-size: 13px; color: #666; }
.tile b { font-size: 26px; }
.toolbar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.toolbar input { flex: 1 1 200px; padding: 8px; }
button { padding: 8px 14px; border: 1px solid #bbb; background: #fff; border-radius: 6px; cursor: pointer; }
button.aktif { background: #2563eb; color: #fff; border-color: #2563eb; }
button.tambah { background: #16a34a; color: #fff; border-color: #16a34a; }
button.hapus { background: #dc2626; color: #fff; border-color: #dc2626; }
.form { display: flex; flex-wrap: wrap; gap: 8px; background: #fff; padding: 12px; border-radius: 8px; margin-bottom: 12px; }
.form input { flex: 1 1 160px; padding: 8px; }
.info { background: #fff; padding: 16px; border-radius: 8px; text-align: center; }
.pesan-error { color: #b91c1c; }
.tabel-bungkus { overflow-x: auto; background: #fff; border-radius: 8px; }
table { width: 100%; border-collapse: collapse; min-width: 640px; }
th, td { padding: 10px; text-align: left; border-bottom: 1px solid #eee; }
.badge { padding: 3px 10px; border-radius: 12px; font-size: 12px; color: #fff; white-space: nowrap; }
.badge.tersedia { background: #16a34a; }
.badge.menipis { background: #d97706; }
.badge.habis { background: #dc2626; }
@media (max-width: 1023px) { .tiles { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 767px) { .tiles { grid-template-columns: 1fr 1fr; } .tile b { font-size: 22px; } }
</style>