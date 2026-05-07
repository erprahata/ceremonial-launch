const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const cors = require('cors');

const app = express();
app.use(cors()); // Mengizinkan akses dari Frontend dan Python
app.use(express.json()); // Agar bisa menerima sinyal berupa JSON dari Python

const server = http.createServer(app);

// Inisialisasi WebSocket dengan izin CORS
const io = new Server(server, {
    cors: {
        origin: "*",
        methods: ["GET", "POST"]
    }
});

// Deteksi jika ada layar (Frontend) yang terhubung
io.on('connection', (socket) => {
    console.log(`[+] Layar Frontend terhubung: ${socket.id}`);

    socket.on('disconnect', () => {
        console.log(`[-] Layar Frontend terputus: ${socket.id}`);
    });
});

// Endpoint REST API untuk menerima sinyal "TRIGGER" dari Python
app.post('/api/trigger', (req, res) => {
    const { action } = req.body;
    
    if (action === 'LAUNCH') {
        console.log('[!] Sinyal LAUNCH diterima dari AI! Meneruskan ke layar...');
        // Tembakkan sinyal ke semua layar Frontend yang terhubung via WebSocket
        io.emit('launch_event', { status: 'success', message: 'Execute Animation!' });
        res.status(200).json({ message: 'Sinyal diteruskan' });
    } else {
        res.status(400).json({ message: 'Aksi tidak dikenal' });
    }
});

const PORT = 3000;
server.listen(PORT, () => {
    console.log(`=== Bridge Server Menyala di http://localhost:${PORT} ===`);
});