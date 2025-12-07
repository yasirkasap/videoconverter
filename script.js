const API_URL = 'http://localhost:8001'; // Change this for production

// Tab Switcher
function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelector(`.tab-btn[onclick="switchTab('${tab}')"]`).classList.add('active');

    document.querySelectorAll('.input-section').forEach(sec => sec.classList.remove('active'));
    document.getElementById(`${tab}-section`).classList.add('active');

    // Clear errors when switching
    document.getElementById('error-message').classList.add('hidden');
    document.getElementById('result-section').classList.add('hidden');
}

// File Input Display
document.getElementById('video-file').addEventListener('change', function (e) {
    const fileName = e.target.files[0] ? e.target.files[0].name : '';
    document.getElementById('file-name-display').innerText = fileName;
});

// Format & Quality Logic
function toggleQualityGroup() {
    const format = document.getElementById('format-select').value.toUpperCase();
    const qualityGroup = document.getElementById('quality-group');

    // Update quality visibility
    if (format === 'MP4') {
        qualityGroup.classList.remove('hidden');
    } else {
        qualityGroup.classList.add('hidden');
    }

    // Update button text
    const buttons = document.querySelectorAll('.action-btn span');
    buttons.forEach(span => {
        span.innerText = `${format}'e Çevir`;
    });
}

// UI Helpers
function toggleLoading(isLoading, btn) {
    if (isLoading) {
        btn.classList.add('loading');
        btn.disabled = true;
        document.getElementById('error-message').classList.add('hidden');
        document.getElementById('result-section').classList.add('hidden');
    } else {
        btn.classList.remove('loading');
        btn.disabled = false;
    }
}

function stopLoading(btn) {
    btn.classList.remove('loading');
    btn.disabled = false;
}

function showError(msg) {
    const errDiv = document.getElementById('error-message');
    errDiv.innerText = msg;
    errDiv.classList.remove('hidden');
}

function showResult(url) {
    const resultSection = document.getElementById('result-section');
    const downloadBtn = document.getElementById('download-btn');

    // Prefix with API_URL if it's a relative path
    const fullUrl = url.startsWith('http') ? url : API_URL + url;

    downloadBtn.href = fullUrl;
    resultSection.classList.remove('hidden');
}

function resetApp() {
    document.getElementById('result-section').classList.add('hidden');
    document.getElementById('video-url').value = '';
    document.getElementById('video-file').value = '';
    document.getElementById('file-name-display').innerText = '';
    document.getElementById('error-message').classList.add('hidden');
}

// API Interactions
async function convertUrl() {
    const urlInput = document.getElementById('video-url');
    const url = urlInput.value.trim();
    const format = document.getElementById('format-select').value;
    const quality = document.getElementById('quality-select').value;
    const btn = document.querySelector('#url-section .action-btn');

    if (!url) {
        showError('Lütfen geçerli bir video bağlantısı girin.');
        return;
    }

    toggleLoading(true, btn);

    try {
        const response = await fetch(`${API_URL}/extract-from-url`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url, format: format, quality: quality })
        });

        const data = await response.json();

        if (response.ok) {
            showResult(data.download_url);
        } else {
            showError(data.error || 'Bir hata oluştu. Lütfen tekrar deneyin.');
        }
    } catch (error) {
        console.error(error);
        showError('Sunucuya bağlanılamadı.');
    } finally {
        stopLoading(btn);
    }
}

async function convertFile() {
    const fileInput = document.getElementById('video-file');
    const file = fileInput.files[0];
    const format = document.getElementById('format-select').value;
    const btn = document.querySelector('#file-section .action-btn');

    if (!file) {
        showError('Lütfen bir dosya seçin.');
        return;
    }

    toggleLoading(true, btn);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('format', format);

    try {
        const response = await fetch(`${API_URL}/extract-from-file?format=${format}`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showResult(data.download_url);
        } else {
            showError(data.error || 'Bir hata oluştu.');
        }
    } catch (error) {
        console.error(error);
        showError('Sunucuya bağlanılamadı.');
    } finally {
        stopLoading(btn);
    }
}
