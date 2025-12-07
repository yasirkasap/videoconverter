# Video to MP3 Converter

Modern, hızlı ve minimalist bir Video'dan MP3'e dönüştürücü web uygulaması.
YouTube, Instagram, TikTok, Twitter gibi platformlardan link ile veya kendi video dosyanızı yükleyerek sadece sesi (MP3) elde etmenizi sağlar.

## Özellikler

- **Link ile İndirme**: `yt-dlp` gücüyle popüler tüm platformları destekler.
- **Dosya Yükleme**: Yerel video dosyalarınızı yükleyip MP3'e çevirebilirsiniz.
- **Modern Tasarım**: Siyah-beyaz, göz yormayan minimalist arayüz.
- **Hızlı Dönüştürme**: Backend'de `ffmpeg` ile yüksek performanslı işlem.

## Gereksinimler

- Python 3.8+
- [FFmpeg](https://ffmpeg.org/download.html) (Sisteme kurulu ve PATH'e ekli olmalıdır)
- Internet bağlantısı (Linkten indirme için)

## Kurulum ve Çalıştırma

1. **Bağımlılıkları Yükleyin**:
   Terminali bu klasörde açın ve şu komutu çalıştırın:
   ```bash
   pip install -r requirements.txt
   ```

2. **Sunucuyu Başlatın**:
   ```bash
   uvicorn main:app --reload
   ```
   *Not: `--reload` parametresi geliştirme modu içindir, değişiklikleri canlı görürsünüz.*

3. **Uygulamayı Açın**:
   Tarayıcınızda `index.html` dosyasını açarak API ile konuşmasını sağlayın.
   
   *En iyi deneyim için `index.html`'i bir Live Server (örn. VS Code Live Server eklentisi) ile veya Python "http.server" modülüyle sunabilirsiniz ama direkt dosya olarak açsanız da API `localhost:8000`'de çalıştığı sürece çalışacaktır.*

## Deployment

Bu proje Render, Railway veya Vercel (Python runtime ile) üzerinde kolayca barındırılabilir.
Render için `Start Command`: `uvicorn main:app --host 0.0.0.0 --port $PORT` olarak ayarlanmalıdır. Ayrıca `ffmpeg`'in environment'ta kurulu olduğundan emin olunmalıdır (Docker kullanmak en garantisidir).

## Lisans

MIT
