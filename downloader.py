import yt_dlp
import os

class DownloaderService:
    @staticmethod
    def download_video(url: str, output_path: str = "downloads"):
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': f'{output_path}/%(id)s.%(ext)s',
            'noplaylist': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return {
                "id": info['id'],
                "title": info['title'],
                "path": ydl.prepare_filename(info),
                "duration": info['duration']
            }
