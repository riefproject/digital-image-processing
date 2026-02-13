WEEKS = [
    {
        "code": "W01",
        "title": "Dasar Citra",
        "topics": [{"slug": "rgb", "title": "Array RGB", "path": "/W01/rgb"}],
    },
    {
        "code": "W02",
        "title": "Operasi Piksel",
        "topics": [
            {"slug": "aritmatika", "title": "Operasi Aritmatika", "path": "/W02/aritmatika"},
            {"slug": "logika", "title": "Operasi Logika", "path": "/W02/logika"},
            {"slug": "grayscale", "title": "Konversi Grayscale", "path": "/W02/grayscale"},
            {"slug": "histogram", "title": "Histogram", "path": "/W02/histogram"},
            {"slug": "equalisasi", "title": "Histogram Equalization", "path": "/W02/equalisasi"},
            {"slug": "spesifikasi", "title": "Histogram Specification", "path": "/W02/spesifikasi"},
            {"slug": "statistik", "title": "Statistik Citra", "path": "/W02/statistik"},
        ],
    },
    {
        "code": "W03",
        "title": "Domain Spasial & Frekuensi",
        "topics": [
            {"slug": "konvolusi", "title": "Konvolusi", "path": "/W03/konvolusi"},
            {"slug": "padding", "title": "Zero Padding", "path": "/W03/padding"},
            {"slug": "filter", "title": "Low / High / Band Pass", "path": "/W03/filter"},
            {"slug": "fourier", "title": "Fourier Transform", "path": "/W03/fourier"},
            {"slug": "reduksi-noise-periodik", "title": "Reduksi Noise Periodik", "path": "/W03/reduksi-noise-periodik"},
        ],
    },
    {
        "code": "W04",
        "title": "Wajah & Dataset",
        "topics": [
            {"slug": "dataset-wajah", "title": "Dataset Wajah", "path": "/W04/dataset-wajah"},
            {"slug": "pengolahan-wajah", "title": "Noise, Denoise, Sharpen", "path": "/W04/pengolahan-wajah"},
        ],
    },
]

def build_context(request, week_code: str, topic_slug: str, page_title: str, description: str) -> dict:
    return {
        "request": request,
        "weeks": WEEKS,
        "current_week": week_code,
        "current_topic": topic_slug,
        "page_title": page_title,
        "page_description": description,
    }