#!/usr/bin/env python3
"""
Web Server untuk Peta Wisata NTB-Bima
Jalankan dengan: python server.py
"""

import http.server
import socketserver
import webbrowser
import os
from threading import Timer

# Konfigurasi
PORT = 8000
HOSTNAME = "localhost"

# HTML Content - Peta Wisata
HTML_CONTENT = """<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Peta Tempat Wisata NTB-Bima</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css" />
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; height: 100vh; display: flex; overflow: hidden; }
        .sidebar { width: 400px; background: white; box-shadow: 2px 0 10px rgba(0,0,0,0.1); overflow-y: auto; z-index: 1000; }
        .sidebar-header { background: linear-gradient(135deg, #e67e22 0%, #d35400 100%); color: white; padding: 20px; text-align: center; }
        .sidebar-header h1 { font-size: 24px; margin-bottom: 5px; }
        .form-section { padding: 20px; border-bottom: 2px solid #ecf0f1; }
        .form-section h2 { font-size: 18px; margin-bottom: 15px; color: #2c3e50; }
        .form-group { margin-bottom: 15px; }
        .form-group label { display: block; margin-bottom: 5px; font-weight: 600; color: #34495e; font-size: 14px; }
        .form-group input, .form-group select, .form-group textarea { width: 100%; padding: 10px; border: 1px solid #bdc3c7; border-radius: 5px; font-size: 14px; font-family: inherit; }
        .form-group input:focus, .form-group select:focus, .form-group textarea:focus { outline: none; border-color: #e67e22; }
        .form-group textarea { resize: vertical; min-height: 60px; }
        .btn-primary { width: 100%; padding: 12px; background: linear-gradient(135deg, #e67e22 0%, #d35400 100%); color: white; border: none; border-radius: 5px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s; }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.2); }
        .wisata-list { padding: 20px; }
        .wisata-list h2 { font-size: 18px; margin-bottom: 15px; color: #2c3e50; }
        .wisata-item { padding: 12px; background: #f8f9fa; border-left: 4px solid #e67e22; margin-bottom: 10px; cursor: pointer; border-radius: 4px; transition: all 0.3s; }
        .wisata-item:hover { background: #fff5e6; transform: translateX(5px); }
        .wisata-item h3 { font-size: 16px; color: #2c3e50; margin-bottom: 5px; }
        .wisata-item p { font-size: 13px; color: #7f8c8d; margin: 3px 0; }
        .category-badge { display: inline-block; padding: 3px 8px; background: #e67e22; color: white; border-radius: 3px; font-size: 11px; margin-top: 5px; }
        #map { flex: 1; height: 100vh; }
        .info-click { background: #fff3cd; padding: 8px; border-radius: 4px; font-size: 12px; color: #856404; margin-top: 10px; }
        .leaflet-popup-content { margin: 10px; }
        .popup-content h3 { color: #2c3e50; margin-bottom: 8px; }
        .popup-content p { margin: 5px 0; font-size: 13px; }
        .btn-delete { background: #e74c3c; color: white; border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer; font-size: 12px; margin-top: 8px; }
        .btn-delete:hover { background: #c0392b; }
        .filter-section { padding: 15px 20px; background: #ecf0f1; }
        .filter-section select { width: 100%; padding: 8px; border: 1px solid #bdc3c7; border-radius: 5px; }
        .distance-calculator { padding: 20px; background: #e8f8f5; border-top: 2px solid #16a085; }
        .distance-calculator h2 { font-size: 18px; margin-bottom: 15px; color: #2c3e50; }
        .distance-info { background: white; padding: 15px; border-radius: 8px; margin-top: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .distance-info p { margin: 8px 0; font-size: 14px; color: #2c3e50; }
        .distance-info strong { color: #16a085; }
        .btn-calculate { width: 100%; padding: 10px; background: #16a085; color: white; border: none; border-radius: 5px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.3s; margin-top: 10px; }
        .btn-calculate:hover { background: #138d75; }
        .btn-route { width: 100%; padding: 10px; background: #3498db; color: white; border: none; border-radius: 5px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.3s; margin-top: 5px; }
        .btn-route:hover { background: #2980b9; }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-header">
            <h1>🏖️ Peta Tempat Wisata</h1>
            <p>NTB - Bima</p>
        </div>
        <div class="form-section">
            <h2>Tambah Tempat Wisata</h2>
            <form id="wisataForm">
                <div class="form-group">
                    <label>Nama Tempat Wisata *</label>
                    <input type="text" id="namaWisata" placeholder="Contoh: Pantai Lakey" required>
                </div>
                <div class="form-group">
                    <label>Pilih Kategori *</label>
                    <select id="kategori" required>
                        <option value="">Pilih Kategori</option>
                        <option value="Pantai">Pantai</option>
                        <option value="Gunung">Gunung</option>
                        <option value="Air Terjun">Air Terjun</option>
                        <option value="Budaya">Budaya</option>
                        <option value="Religi">Religi</option>
                        <option value="Taman">Taman</option>
                        <option value="Museum">Museum</option>
                        <option value="Kuliner">Kuliner</option>
                        <option value="Lainnya">Lainnya</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>Alamat/Lokasi</label>
                    <textarea id="alamat" placeholder="Kecamatan Hu'u, Dompu"></textarea>
                </div>
                <div class="form-group">
                    <label>Deskripsi</label>
                    <textarea id="deskripsi" placeholder="Deskripsi singkat tempat wisata"></textarea>
                </div>
                <div class="form-group">
                    <label>Latitude *</label>
                    <input type="text" id="latitude" placeholder="Klik peta untuk isi latitude" readonly required>
                </div>
                <div class="form-group">
                    <label>Longitude *</label>
                    <input type="text" id="longitude" placeholder="Klik peta untuk isi longitude" readonly required>
                </div>
                <div class="info-click">💡 Klik peta untuk mengisi koordinat latitude & longitude</div>
                <button type="submit" class="btn-primary">Tambah Tempat Wisata</button>
            </form>
        </div>
        <div class="filter-section">
            <h2 style="font-size: 16px; margin-bottom: 10px; color: #2c3e50;">Filter Kategori</h2>
            <select id="filterKategori" onchange="filterWisata()">
                <option value="">Semua</option>
                <option value="Pantai">Pantai</option>
                <option value="Gunung">Gunung</option>
                <option value="Air Terjun">Air Terjun</option>
                <option value="Budaya">Budaya</option>
                <option value="Religi">Religi</option>
                <option value="Taman">Taman</option>
                <option value="Museum">Museum</option>
                <option value="Kuliner">Kuliner</option>
                <option value="Lainnya">Lainnya</option>
            </select>
        </div>
        <div class="distance-calculator">
            <h2>📏 Hitung Jarak</h2>
            <div class="form-group">
                <label>Titik Awal</label>
                <select id="startPoint" onchange="updateDistance()">
                    <option value="">Pilih lokasi awal</option>
                </select>
            </div>
            <div class="form-group">
                <label>Titik Tujuan</label>
                <select id="endPoint" onchange="updateDistance()">
                    <option value="">Pilih lokasi tujuan</option>
                </select>
            </div>
            <button class="btn-calculate" onclick="calculateDistance()">Hitung Jarak</button>
            <button class="btn-route" onclick="showRoute()">Tampilkan Rute</button>
            <div id="distanceResult" class="distance-info" style="display: none;">
                <p><strong>Jarak:</strong> <span id="distanceValue">-</span></p>
                <p><strong>Estimasi Waktu (Mobil 60 km/jam):</strong> <span id="timeValue">-</span></p>
            </div>
        </div>
        <div class="wisata-list">
            <h2>Daftar Tempat Wisata</h2>
            <div id="wisataListContainer"></div>
        </div>
    </div>
    <div id="map"></div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.js"></script>
    <script>
        const map = L.map('map').setView([-8.4601, 118.7224], 11);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19
        }).addTo(map);
        let wisataData = [];
        let markers = [];
        let tempMarker = null;
        let routeLine = null;
        const sampleData = [
            { nama: 'Pantai Lakey', kategori: 'Pantai', alamat: 'Kecamatan Hu\\'u, Dompu', deskripsi: 'Pantai dengan ombak tinggi, favorit para peselancar', lat: -8.8667, lng: 118.3833 },
            { nama: 'Gunung Tambora', kategori: 'Gunung', alamat: 'Kabupaten Bima & Dompu', deskripsi: 'Gunung berapi aktif dengan kaldera terbesar di dunia', lat: -8.2472, lng: 118.0061 },
            { nama: 'Pantai Wane', kategori: 'Pantai', alamat: 'Kecamatan Sape, Bima', deskripsi: 'Pantai eksotis dengan pasir putih dan air jernih', lat: -8.5333, lng: 119.0167 },
            { nama: 'Museum ASA Mbojo', kategori: 'Museum', alamat: 'Jl. Sultan Salahuddin, Kota Bima', deskripsi: 'Museum kebudayaan Bima', lat: -8.4645, lng: 118.7246 }
        ];
        sampleData.forEach(data => {
            addWisata(data.nama, data.kategori, data.alamat, data.deskripsi, data.lat, data.lng);
        });
        map.on('click', function(e) {
            document.getElementById('latitude').value = e.latlng.lat.toFixed(6);
            document.getElementById('longitude').value = e.latlng.lng.toFixed(6);
            if (tempMarker) { map.removeLayer(tempMarker); }
            tempMarker = L.marker([e.latlng.lat, e.latlng.lng], {
                icon: L.divIcon({
                    className: 'temp-marker',
                    html: '<div style="background: #e74c3c; border: 3px solid white; border-radius: 50%; width: 20px; height: 20px;"></div>',
                    iconSize: [20, 20]
                })
            }).addTo(map);
        });
        document.getElementById('wisataForm').addEventListener('submit', function(e) {
            e.preventDefault();
            const nama = document.getElementById('namaWisata').value;
            const kategori = document.getElementById('kategori').value;
            const alamat = document.getElementById('alamat').value;
            const deskripsi = document.getElementById('deskripsi').value;
            const lat = parseFloat(document.getElementById('latitude').value);
            const lng = parseFloat(document.getElementById('longitude').value);
            if (!nama || !kategori || !lat || !lng) {
                alert('Harap isi semua field yang wajib!');
                return;
            }
            addWisata(nama, kategori, alamat, deskripsi, lat, lng);
            document.getElementById('wisataForm').reset();
            if (tempMarker) {
                map.removeLayer(tempMarker);
                tempMarker = null;
            }
            alert('Tempat wisata berhasil ditambahkan!');
        });
        function addWisata(nama, kategori, alamat, deskripsi, lat, lng) {
            const wisata = { nama, kategori, alamat, deskripsi, lat, lng };
            wisataData.push(wisata);
            const marker = L.marker([lat, lng]).addTo(map);
            const popupContent = `<div class="popup-content"><h3>🏖️ ${nama}</h3><p><strong>Kategori:</strong> ${kategori}</p><p><strong>Lokasi:</strong> ${alamat || '-'}</p>${deskripsi ? `<p><strong>Deskripsi:</strong> ${deskripsi}</p>` : ''}<p><strong>Koordinat:</strong> ${lat.toFixed(4)}, ${lng.toFixed(4)}</p><button class="btn-delete" onclick="deleteWisata(${wisataData.length - 1})">Hapus</button></div>`;
            marker.bindPopup(popupContent);
            markers.push(marker);
            updateWisataList();
        }
        function updateWisataList() {
            const container = document.getElementById('wisataListContainer');
            const filter = document.getElementById('filterKategori').value;
            let filteredData = wisataData;
            if (filter) {
                filteredData = wisataData.filter(w => w.kategori === filter);
            }
            if (filteredData.length === 0) {
                container.innerHTML = '<p style="color: #7f8c8d; font-size: 14px;">Belum ada tempat wisata</p>';
                return;
            }
            container.innerHTML = filteredData.map((wisata, index) => `<div class="wisata-item" onclick="goToWisata(${wisataData.indexOf(wisata)})"><h3>${wisata.nama}</h3><p>📍 ${wisata.alamat || 'Lokasi tidak tersedia'}</p>${wisata.deskripsi ? `<p style="font-style: italic;">${wisata.deskripsi}</p>` : ''}<span class="category-badge">${wisata.kategori}</span></div>`).join('');
            updateDistanceDropdowns();
        }
        function updateDistanceDropdowns() {
            const startSelect = document.getElementById('startPoint');
            const endSelect = document.getElementById('endPoint');
            const options = wisataData.map((w, i) => `<option value="${i}">${w.nama}</option>`).join('');
            startSelect.innerHTML = '<option value="">Pilih lokasi awal</option>' + options;
            endSelect.innerHTML = '<option value="">Pilih lokasi tujuan</option>' + options;
        }
        function calculateDistance() {
            const startIdx = document.getElementById('startPoint').value;
            const endIdx = document.getElementById('endPoint').value;
            if (!startIdx || !endIdx) {
                alert('Pilih titik awal dan tujuan terlebih dahulu!');
                return;
            }
            if (startIdx === endIdx) {
                alert('Titik awal dan tujuan tidak boleh sama!');
                return;
            }
            const start = wisataData[startIdx];
            const end = wisataData[endIdx];
            const distance = getDistance(start.lat, start.lng, end.lat, end.lng);
            const time = (distance / 60).toFixed(1);
            document.getElementById('distanceValue').textContent = distance.toFixed(2) + ' km';
            document.getElementById('timeValue').textContent = time + ' jam';
            document.getElementById('distanceResult').style.display = 'block';
        }
        function getDistance(lat1, lon1, lat2, lon2) {
            const R = 6371;
            const dLat = (lat2 - lat1) * Math.PI / 180;
            const dLon = (lon2 - lon1) * Math.PI / 180;
            const a = Math.sin(dLat/2) * Math.sin(dLat/2) + Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * Math.sin(dLon/2) * Math.sin(dLon/2);
            const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
            return R * c;
        }
        function showRoute() {
            const startIdx = document.getElementById('startPoint').value;
            const endIdx = document.getElementById('endPoint').value;
            if (!startIdx || !endIdx) {
                alert('Pilih titik awal dan tujuan terlebih dahulu!');
                return;
            }
            if (startIdx === endIdx) {
                alert('Titik awal dan tujuan tidak boleh sama!');
                return;
            }
            const start = wisataData[startIdx];
            const end = wisataData[endIdx];
            if (routeLine) {
                map.removeLayer(routeLine);
            }
            routeLine = L.polyline([[start.lat, start.lng], [end.lat, end.lng]], {
                color: '#3498db',
                weight: 4,
                opacity: 0.7,
                dashArray: '10, 10'
            }).addTo(map);
            const bounds = L.latLngBounds([[start.lat, start.lng], [end.lat, end.lng]]);
            map.fitBounds(bounds, { padding: [50, 50] });
            calculateDistance();
        }
        function updateDistance() {
            const startIdx = document.getElementById('startPoint').value;
            const endIdx = document.getElementById('endPoint').value;
            if (startIdx && endIdx && startIdx !== endIdx) {
                calculateDistance();
            }
        }
        function goToWisata(index) {
            const wisata = wisataData[index];
            map.flyTo([wisata.lat, wisata.lng], 15, { duration: 1 });
            markers[index].openPopup();
        }
        function deleteWisata(index) {
            if (confirm('Yakin ingin menghapus tempat wisata ini?')) {
                map.removeLayer(markers[index]);
                wisataData.splice(index, 1);
                markers.splice(index, 1);
                updateWisataList();
                map.closePopup();
            }
        }
        function filterWisata() {
            updateWisataList();
        }
        updateWisataList();
    </script>
</body>
</html>"""

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode())
        else:
            super().do_GET()

def open_browser():
    """Buka browser otomatis setelah server jalan"""
    url = f"http://{HOSTNAME}:{PORT}"
    print(f"🌐 Membuka browser di: {url}")
    webbrowser.open(url)

def main():
    """Jalankan web server"""
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print("=" * 60)
        print("🗺️  PETA WISATA NTB-BIMA - WEB SERVER")
        print("=" * 60)
        print(f"✅ Server berjalan di: http://{HOSTNAME}:{PORT}")
        print(f"📂 Direktori: {os.getcwd()}")
        print(f"🌐 Browser akan terbuka otomatis...")
        print(f"⏹️  Tekan CTRL+C untuk menghentikan server")
        print("=" * 60)
        
        # Buka browser otomatis setelah 1.5 detik
        Timer(1.5, open_browser).start()
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n🛑 Server dihentikan.")
            print("👋 Terima kasih!")

if __name__ == "__main__":
    main()