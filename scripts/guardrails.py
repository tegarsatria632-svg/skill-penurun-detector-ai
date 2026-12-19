import re
import statistics
import unicodedata
from typing import Any

# Reference labels such as Tabel 2.1, Gambar 4, Persamaan 3, Lampiran A.
_REFERENCE_RE = re.compile(
    r"\b(?:Tabel|Gambar|Grafik|Bagan|Persamaan|Lampiran)\s+[A-Z0-9]+(?:\.\d+)*\b"
)

# Resolution specs (640x640 px) and numeric measurements/units across scientific fields.
_RESOLUTION_RE = re.compile(r"\b\d+\s?[x×\u00d7]\s?\d+(?:\s?px)?\b", re.IGNORECASE)
_MEASUREMENT_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s?(?:%|°C|°F|(?:\b(?:mm|cm|m|km|um|nm|mg|g|kg|ml|mL|L|ms|s|Hz|kHz|MHz|GHz|dB|RPM|K|mAP|FPS|px|GB|MB|KB|TB|V|mV|A|mA|W|kW|Pa|kPa|MPa|GPa|N|J|kJ|mol|mmol|ppm|ppb)\b))"
)
# Protect domain-general sample/population counts (e.g. 250 emiten, 120 responden, 50 epoch, 80 pasien).
_QUANTITY_COUNT_RE = re.compile(
    r"\b\d+(?:[.,]\d+)?\s+(?:responden|emiten|sampel|pasien|siswa|mahasiswa|perusahaan|dokumen|citra|gambar|kasus|orang|balita|peserta|subjek|epoch|iterasi)\b",
    re.IGNORECASE,
)

# Academic citations and inline statistical expressions.
_CITATION_RE = re.compile(
    r"\([A-Z][A-Za-zÀ-ÿ\s.&,\-]+\d{4}[a-z]?(?:;\s*[A-Z][A-Za-zÀ-ÿ\s.&,\-]+\d{4}[a-z]?)*\)"
    r"|\[(?:\d+(?:\s*[-,]\s*\d+)*)\]"
)
_STAT_RE = re.compile(
    r"\b(?:p\s*[<>=]\s*0?[.,]\d+|R\^?2\s*=\s*0?[.,]\d+|r\s*=\s*-?0?[.,]\d+|N\s*=\s*\d+|n\s*=\s*\d+|OR\s*=\s*\d+[.,]\d+|CI\s*95%)\b",
    re.IGNORECASE,
)

# Acronyms, mixed-case identifiers, and generalized 2-to-4-part hyphenated foreign/scientific terms.
# Uses negative lookaround instead of \b so compounds like 'end-to-end' are NEVER sliced into 'to-end'.
_ACRONYM_TECH_RE = re.compile(
    r"(?<![A-Za-z0-9\-])(?:[A-Z]{2,}[0-9a-zA-Z\-]*|[a-z]{1,2}[A-Z][a-zA-Z0-9\-]*)(?![A-Za-z0-9\-])"
)
_HYPHENATED_SCIENTIFIC_RE = re.compile(
    r"(?<![A-Za-z0-9\-])(?:"
    r"[a-zA-Z]{2,12}-(?:to|of-the|by|for|in|on|at)-[a-zA-Z]{2,12}"
    r"|(?:[A-Za-z][0-9]|[a-zA-Z]{1,12})-(?:score|fold|test|value|square|gram|ray|tuning|recall|time|blind|control|sectional|efficacy|based|benefit|strain|linear|parametric|situ|vivo|vitro|hoc|priori|posteriori|learning|scaling|pooling|matching|making|oriented|driven|aware|free|level|stage|step|pass|shot|modal|lingual|domain|class|label|task|layer|scale|rate|size|box|set|net|tree|mean|median|norm|rank|ratio|index|factor|model|check|split)"
    r")(?![A-Za-z0-9\-])",
    re.IGNORECASE,
)
_TITLE_CASE_PHRASE_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+(?:of|on|in|and|to|for|the)?\s*[A-Z][a-z]+)+\b")

# Common cross-domain foreign/Latin terms (supplemented dynamically by glossary + morphology).
CROSS_DOMAIN_FOREIGN_TERMS = {
    "convolutional neural network", "recurrent neural network", "support vector machine",
    "deep learning", "machine learning", "random forest", "transfer learning",
    "feature extraction", "data augmentation", "neural network", "bounding box",
    "batch size", "learning rate", "ground truth", "fine-tuning", "overfitting",
    "underfitting", "dataset", "epoch", "loss", "precision", "recall", "f1-score",
    "precision-recall", "cross-validation", "k-fold", "p-value", "t-test", "z-score",
    "chi-square", "odds ratio", "hazard ratio", "purposive sampling", "random sampling",
    "snowball sampling", "in vitro", "in vivo", "ex vivo", "in situ", "ad hoc",
    "a priori", "a posteriori", "post hoc", "et al.", "status quo", "mens rea",
    "actus reus", "ultra vires", "lex specialis", "return on equity", "return on assets",
    "cash flow", "moral hazard", "market share", "supply chain", "value chain",
    "self-efficacy", "coping mechanism", "cognitive dissonance", "blended learning",
    "problem-based learning", "project-based learning", "finite element", "real-time",
    "end-to-end", "baseline", "benchmark", "pipeline", "framework", "inference",
    "backpropagation", "dropout", "pooling", "screening", "double-blind", "case-control",
    "cross-sectional", "cost-benefit", "stress-strain", "n-gram", "linear", "processing",
    "training", "upload",
}

# Pure Indonesian words/openers excluded from Title Case technical phrase locking.
_NON_TECH_TITLE_FIRST_WORDS = {
    "Pada", "Dalam", "Berdasarkan", "Secara", "Oleh", "Hasil", "Metode", "Penelitian",
    "Pendekatan", "Penggunaan", "Pemanfaatan", "Meskipun", "Walaupun", "Namun",
    "Selain", "Lebih", "Hal", "Tabel", "Gambar", "Grafik", "Bagan", "Persamaan",
    "Lampiran", "Bab", "Subbab", "Universitas", "Fakultas", "Kementerian", "Puskesmas",
    "Indonesia", "Bahasa", "Sedangkan", "Sementara", "Dengan", "Untuk", "Dari",
    "Ketika", "Apabila", "Karena", "Sehingga", "Setelah", "Sebelum", "Melalui",
    "Sampel", "Populasi", "Pengumpulan", "Analisis", "Evaluasi", "Implementasi",
}

_QUOTED_OR_ITALIC_RE = re.compile(r'(?:"([^"\n]{2,50})"|\*([^*\n]{2,50})\*)')
_IGNORE_ACRONYMS = {"DI", "KE", "PT", "CV", "RI", "UU", "PP", "NO", "SD", "II", "III", "IV", "VI", "VII", "VIII", "IX", "X"}

# Indonesian prefixes that take a hyphen before a foreign root under EYD V.
_ID_AFFIXES = (
    "di|ke|se|ter|ber|me|mem|men|meng|meny|pe|pem|pen|peng|peny|"
    "non|pasca|pra|sub|antar|multi|semi|anti|ekstra|super|ultra"
)

# Morphological patterns strongly indicative of non-Indonesian English/Latin words.
_FOREIGN_MORPH_RE = re.compile(
    r"(?:ing|tion|sion|ment|ness|ity|ous|ive|ble|ful|less|ship|ward|ware|flow|work|base|line|rate|size|box|set|net|load|train|test|tune|code|link|lock|mark|cast|pack|grid|tree|step|pass|shot|fold|gram|score|value|bound|check|split|shift|scale|cache|cloud|stack|frame|graph|chain|claim|share|hedge|yield|trade|trust|fault|drift|noise|layer|batch|epoch|token|chunk|query|fetch|parse|build|debug|patch|merge|clone|scrap|crawl|screen|scam|spam|fraud|audit|chart|slide|pitch|brand|reach|churn|ratio|index|error|slope|curve|plane|field|force|shear|yield|creep|pulse|phase|width|depth|speed|range|state|space|point|order|level|class|group|stage|power|focus|sense|value|style|voice|theme|model|board|panel|modal|popup|hover|click|touch|swipe|scroll|input|output)$"
    r"|(?:sh|ch|th|ph|wh|ck|qu|gh|ee|oo|ll|ss|tt|pp|ff|zz|dd|gg|cc|bb|x)",
    re.IGNORECASE,
)

# KBBI-naturalized words that must remain upright even if they match a foreign-looking substring.
_KBBI_UPRIGHT_WORDS = {
    "sistem", "analisis", "metode", "evaluasi", "akurasi", "validasi", "implementasi",
    "algoritma", "konvensional", "signifikan", "optimal", "efisiensi", "klinis",
    "variabel", "hipotesis", "populasi", "sampel", "kuesioner", "reliabilitas",
    "validitas", "statistik", "regresi", "korelasi", "distribusi", "frekuensi",
    "komputasi", "klasifikasi", "deteksi", "segmentasi", "prediksi", "estimasi",
    "simulasi", "arsitektur", "parameter", "indikator", "instrumen", "prosedur",
    "fenomena", "konteks", "perspektif", "strategi", "struktur", "mekanisme",
    "karakteristik", "kualitas", "kuantitas", "kapasitas", "stabilitas", "integritas",
    "kompleksitas", "efektivitas", "produktivitas", "objektivitas", "komunikasi",
    "informasi", "teknologi", "ekonomi", "politik", "hukum", "sosial", "budaya",
    "pendidikan", "kesehatan", "lingkungan", "industri", "manajemen", "organisasi",
    "kebijakan", "regulasi", "publik", "nasional", "internasional", "global", "lokal",
    "modern", "tradisional", "digital", "manual", "otomatis", "eksplisit", "implisit",
    "empiris", "teoretis", "praktis", "kritis", "logis", "sistematis", "komprehensif",
    "spesifik", "primer", "sekunder", "internal", "eksternal", "positif", "negatif",
    "aktif", "pasif", "konsisten", "relevan", "akurat", "presisi", "valid", "reliabel",
    "fleksibel", "adaptif", "inovatif", "kolaboratif", "interaktif", "normatif",
    "deskriptif", "eksploratif", "komparatif", "korelatif", "kuantitatif", "kualitatif",
    "deduktif", "induktif", "observasi", "eksperimen", "survei", "dokumentasi",
    "reduksi", "replikasi", "generalisasi", "identifikasi", "modifikasi", "integrasi",
    "sinkronisasi", "optimalisasi", "normalisasi", "standardisasi", "otomatisasi",
    "transformasi", "transisi", "intervensi", "implikasi", "kontribusi", "rekomendasi",
    "inflasi", "deflasi", "resesi", "fluktuasi", "volatilitas", "likuiditas",
    "solvabilitas", "profitabilitas", "akuntabilitas", "transparansi", "skalabilitas",
    "probabilitas", "variabilitas", "sensitivitas", "spesifisitas", "prevalensi",
    "insidensi", "epidemiologi", "farmakologi", "psikologi", "sosiologi", "ekologi",
    "biologi", "genetika", "informatika", "elektronika", "telekomunikasi", "optimasi",
    "stokastik", "deterministik", "parametrik", "nonparametrik", "multivariat",
    "longitudinal", "retrospektif", "prospektif", "eksperimental", "diagnosis",
    "prognosis", "terapi", "dosis", "infeksi", "inflamasi", "mutasi", "ekstraksi",
    "fermentasi", "oksidasi", "sintesis", "konservasi", "mitigasi", "emisi", "radiasi",
    "deformasi", "korosi", "turbulensi", "laminar", "gradien", "vektor", "matriks",
    "dimensi", "fitur", "atribut", "label", "kelas", "kategori", "skor", "metrik",
    "kurva", "galat", "sinyal", "citra", "piksel", "resolusi", "kontras", "intensitas",
    "spektrum", "amplitudo", "fase", "kanal", "filter", "kernel", "objek", "target",
    "komponen", "elemen", "modul", "subsistem", "protokol", "infrastruktur", "platform",
    "server", "klien", "tabel", "kolom", "baris", "indeks", "kueri", "skema", "entitas",
    "relasi", "transaksi", "enkripsi", "autentikasi", "otorisasi", "latensi", "memori",
    "prosesor", "eksekusi", "iterasi", "rekursi", "konvergensi", "inisialisasi",
    "konfigurasi", "kalibrasi", "instalasi", "migrasi", "audit", "monitoring",
    "ekstrem", "kompleks", "refleksi", "ekspresi", "eksplorasi", "ekspektasi", "ekspor",
    "impor", "ekspansi", "ekstrak", "indeks", "teks", "konteks", "sektor", "faktor",
    "vektor", "reaktor", "detektor", "konektor", "selektor", "proyektor", "inspektor",
    "direktur", "struktur", "kultur", "tekstur", "fraktur", "postur", "figur", "fitur",
    "prosedur", "literatur", "temperatur", "miniatur", "arsitektur", "infrastruktur",
    "maksimal", "minimal", "optimal", "aktual", "faktual", "konseptual", "kontekstual",
    "struktural", "fungsional", "operasional", "profesional", "proporsional",
    "rasional", "emosional", "institusional", "konstitusional", "tradisional",
    "internasional", "nasional", "regional", "lokal", "global", "formal", "informal",
    "normal", "abnormal", "verbal", "nonverbal", "visual", "audio", "manual", "virtual",
    "aktual", "potensial", "esensial", "parsial", "spasial", "sosial", "komersial",
    "finansial", "material", "industrial", "bakterial", "aksial", "radial",
    "nonlinier", "linier", "sekuensial", "diferensial", "eksponensial", "polinomial",
    "universal", "kausal", "sentral", "netral", "lateral", "bilateral", "multilateral",
    "mineral", "general", "integral", "struktural", "natural", "kultural", "sektoral",
    "temporal", "moral", "oral", "rural", "plural", "neural", "total", "vital", "fatal",
    "mental", "dental", "frontal", "horizontal", "vertikal", "digital", "kapital",
    "hospital", "krystal", "kristal", "portal", "brutal", "ideal", "real", "legal",
    "ilegal", "lokal", "vokal", "fokal", "fisikal", "medikal", "klinikal", "optikal",
    "teknikal", "praktikal", "teoretikal", "radikal", "vertikal", "kritikal", "tipikal",
    "topikal", "etikal", "logikal", "analitikal", "statistikal", "matematikal", "empirikal",
    "sistemik", "akademik", "ekonomik", "organik", "anorganik", "mekanik", "elektronik",
    "dinamik", "statik", "optik", "akustik", "termodinamik", "aerodinamik", "hidrodinamik",
    "genetik", "kinetik", "sintetik", "estetik", "etik", "magnetik", "elektromagnetik",
    "publik", "klasik", "fisik", "kimia", "medis", "teknis", "praktis", "logis", "etis",
    "kritis", "analitis", "sintetis", "hipotetis", "teoretis", "empiris", "sistematis",
    "otomatis", "dramatis", "pragmatis", "dogmatis", "skematis", "tematis", "statis",
    "dinamis", "ekonomis", "ergonomis", "kronis", "klinis", "sinis", "teknis", "etnis",
    "basis", "krisis", "tesis", "sintesis", "hipotesis", "analisis", "katalisis",
    "hidrolisis", "elektrolisis", "dialisis", "paralisis", "dosis", "osmosis", "fibrosis",
    "trombosis", "nekrosis", "apoptosis", "mitosis", "meiosis", "simbiosis", "diagnosis",
    "prognosis", "neurosis", "psikosis", "sklerosis", "stenosis", "sianosis", "asidosis",
    "alkalosis", "ketosis", "hipnosis", "fokus", "modus", "lokal", "kasus", "status",
    "siklus", "radius", "stimulus", "konsensus", "sensus", "kampus", "korpus", "virus",
    "kursus", "khusus", "serius", "kontinu", "residu", "individu", "isu", "menu", "mutu",
}

_INVISIBLE_CHARS = ("\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\u00ad")
_SPECIAL_SPACES = ("\u00a0", "\u202f", "\u2009", "\u2007", "\u2008", "\u2002", "\u2003")
_SPECIAL_DASHES = ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2015", "\u2212")
_SMART_DOUBLE_QUOTES = ("\u201c", "\u201d", "\u201e", "\u00ab", "\u00bb")
_SMART_SINGLE_QUOTES = ("\u2018", "\u2019", "\u201a", "\u2032")
_DECORATIVE_SYMBOLS = ("•", "▪", "▫", "►", "▸", "★", "☆", "✓", "✔", "✕", "✖", "✗", "✘", "❖", "◆", "◇", "●", "○", "■", "□", "§", "¶", "†", "‡", "\ufe0e", "\ufe0f", "\u20e3")
_ALLOWED_SYMBOL_OTHER = {"\u00b0"}  # Preserve scientific degree sign (e.g., 37°C, 90°).
_DECORATIVE_ARROW_RE = re.compile(r"(?:->|=>|<-|[\u2190-\u21ff\u27f0-\u27ff\u2900-\u297f])")
_DECORATIVE_DIVIDER_RE = re.compile(r"(?m)^\s*[-=*_~]{3,}\s*$")

_MULTIPLY_BETWEEN_DIGITS_RE = re.compile(r"(\d)\s*[\u00d7×]\s*(\d)")
_PERCENT_SPACE_RE = re.compile(r"(\d)\s+%")
_MD_HEADING_RE = re.compile(r"(?m)^\s*#{1,6}\s+")
_MD_BOLD_RE = re.compile(r"\*\*([^*\n]+?)\*\*")
_MD_UNDER_BOLD_RE = re.compile(r"__([^_\n]+?)__")
_MD_UNDER_ITALIC_RE = re.compile(r"(?<!\w)_([^_\n]+?)_(?!\w)")

_EYD_AFFIX_SPACING_RE = re.compile(
    rf"\b({_ID_AFFIXES})\s*-\s*\*([A-Za-z][A-Za-z0-9\- ]{{1,40}})\*",
    re.IGNORECASE,
)
_WRAPPED_AFFIX_FOREIGN_RE = re.compile(
    rf"\*(?<!\w)({_ID_AFFIXES})\s*-\s*\*?([A-Za-z][A-Za-z0-9\-]{{2,35}})\*?(?!\w)\*?",
    re.IGNORECASE,
)
_BARE_AFFIX_TOKEN_RE = re.compile(
    rf"(?<!\*)\b({_ID_AFFIXES})-([A-Za-z][A-Za-z0-9\-]{{2,35}})\b(?!\*)",
    re.IGNORECASE,
)

# List line matchers for GAP-03 normalize_numbering().
_BULLET_LINE_RE = re.compile(r"^\s*(?:[-•▪▫►▸●○]|\*(?!\S*\*))\s+(.*)$")
_NUMBERED_LINE_RE = re.compile(r"^\s*(\d+)[.)]\s+(.*)$")

# Generalized structural AI rhetoric and opener/closer cliches (v1.4.1).
_RHETORIC_CLICHE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("tidak hanya ... tetapi juga", re.compile(r"\btidak hanya\b.{1,140}\btetapi juga\b", re.IGNORECASE)),
    ("bukan hanya/sekadar ... melainkan", re.compile(r"\bbukan (?:hanya|sekadar)\b.{1,140}\bmelainkan\b", re.IGNORECASE)),
    ("menjembatani kesenjangan", re.compile(r"\bmenjembatani kesenjangan\b", re.IGNORECASE)),
    ("membuka peluang/cakrawala baru", re.compile(r"\bmembuka (?:peluang|cakrawala) baru\b", re.IGNORECASE)),
    ("kontribusi bermakna/berarti", re.compile(r"\b(?:memberikan )?kontribusi (?:yang )?(?:bermakna|berarti)\b", re.IGNORECASE)),
    ("landasan kukuh / fondasi penelitian", re.compile(r"\b(?:landasan (?:yang )?(?:kukuh|kokoh)|(?:menjadi )?fondasi bagi (?:penelitian|riset)(?: selanjutnya| masa depan)?)\b", re.IGNORECASE)),
    ("peran krusial", re.compile(r"\bperan(?:an)? (?:yang )?(?:sangat )?krusial\b", re.IGNORECASE)),
    ("pembuka era klise", re.compile(r"\b(?:di|pada|dalam|di tengah) era\b", re.IGNORECASE)),
    ("penutup/transisi klise", re.compile(r"(?m)(?:^|[.!?]\s+)(?:Secara keseluruhan|Secara umum|Dengan demikian|Sebagai penutup|Sebagai kesimpulan|Dapat disimpulkan bahwa)\b", re.IGNORECASE)),
    ("pembuka mekanis AI", re.compile(r"(?m)^(?:Berdasarkan hasil eksperimen|Hasil tersebut menunjukkan bahwa|Tidak dapat dipungkiri bahwa)", re.IGNORECASE)),
]

# Deterministic opener/closer cliche cleaners (v1.4.1).
_ERA_OPENER_RE = re.compile(
    r"(?m)^((?:Pada|Di|Dalam|Di tengah)\s+era\s+[^,.\n]{3,110},\s*)",
    re.IGNORECASE,
)
_CLICHE_SENTENCE_OPENER_RE = re.compile(
    r"(?m)(^|[.!?]\s+)(?:Secara keseluruhan|Secara umum|Dengan demikian|Sebagai penutup|Sebagai kesimpulan|Oleh karena itu,\s+dapat disimpulkan bahwa|Dapat disimpulkan bahwa|Penting untuk dicatat bahwa|Perlu dicatat bahwa|Tidak dapat dipungkiri bahwa|Tak dapat dipungkiri bahwa),?\s+",
    re.IGNORECASE,
)

# Foreign verb/adjective roots commonly glued or space-separated after Indonesian affixes across disciplines.
_FOREIGN_AFFIX_ROOTS = {
    "training", "upload", "fine-tuning", "processing", "linear", "coding", "testing",
    "scaling", "tuning", "screening", "hedging", "benchmarking", "clustering",
    "scaffolding", "sampling", "streaming", "ranking", "scoring", "tracking",
    "mapping", "matching", "pooling", "padding", "masking", "pruning", "deploy",
    "render", "filter", "scan", "crop", "label", "compile", "parse", "backup",
    "update", "install", "export", "import", "calibrate", "invasive", "operative",
    "parametric", "retroactive", "binding", "blocking", "caching", "chunking",
    "blending", "framing", "priming", "leasing", "dumping", "bundling",
    "sequencing", "staining", "blotting", "cloning", "curing", "grouting",
}

_GLUED_AFFIX_RE = re.compile(
    r"\b(di|meng|men|mem|me|ter|ber|pra|pasca|non)([a-z]{4,}(?:-[a-z]{2,})?)\b",
    re.IGNORECASE,
)
_SPACED_AFFIX_RE = re.compile(
    r"\b(di|meng|men|mem|me|ter|ber|pra|pasca|non)\s+(\*?[a-z][a-z0-9\-]{2,30}\*?)\b",
)


def _dedupe_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in items:
        cleaned = raw.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            out.append(cleaned)
    return out


def is_likely_foreign_word(
    word: str,
    indonesian_vocab: set[str] | None = None,
) -> bool:
    """Determine generically if a token is a non-KBBI foreign term across any discipline."""
    low = word.lower().strip()
    if len(low) < 3 or low.isdigit():
        return False
    if low in _KBBI_UPRIGHT_WORDS:
        return False
    if indonesian_vocab and low in indonesian_vocab:
        return False
    if low in CROSS_DOMAIN_FOREIGN_TERMS:
        return True
    # Strip common Indonesian suffixes to avoid false positives on inflected KBBI words.
    if indonesian_vocab:
        for suf in ("nya", "kan", "lah", "kah", "an", "i"):
            if low.endswith(suf) and len(low) - len(suf) >= 4 and low[:-len(suf)] in indonesian_vocab:
                return False
    return bool(_FOREIGN_MORPH_RE.search(low))


def extract_protected_entities(
    text: str,
    user_locked_terms: list[str] | None = None,
    indonesian_vocab: set[str] | None = None,
    glossary_foreign_terms: set[str] | None = None,
) -> dict[str, Any]:
    references = _dedupe_preserve_order(_REFERENCE_RE.findall(text))
    resolutions = _dedupe_preserve_order(
        [_MULTIPLY_BETWEEN_DIGITS_RE.sub(r"\1x\2", r) for r in _RESOLUTION_RE.findall(text)]
    )
    raw_measurements = [_PERCENT_SPACE_RE.sub(r"\1%", m) for m in _MEASUREMENT_RE.findall(text)]
    quantities = _QUANTITY_COUNT_RE.findall(text)
    measurements = _dedupe_preserve_order(
        resolutions
        + [m for m in raw_measurements if not any(m in res for res in resolutions)]
        + quantities
    )
    citations = _dedupe_preserve_order(_CITATION_RE.findall(text))
    stats = _dedupe_preserve_order(_STAT_RE.findall(text))

    auto_terms: list[str] = []
    detected_foreign_terms: list[str] = []

    # 1. Acronyms & mixed-case identifiers (CNN, ROE, WHO, ANOVA, YOLOv11, mAP, etc.)
    for match in _ACRONYM_TECH_RE.findall(text):
        if match.upper() in _IGNORE_ACRONYMS:
            continue
        auto_terms.append(match)

    # 2. Hyphenated scientific/foreign terms across any domain (F1-score, t-test, chi-square, self-efficacy, etc.)
    for match in _HYPHENATED_SCIENTIFIC_RE.findall(text):
        low = match.lower()
        # Skip Indonesian reduplication or Indonesian affix + word (handled separately).
        parts = low.split("-")
        if len(parts) == 2 and parts[0] == parts[1]:
            continue
        auto_terms.append(match)
        detected_foreign_terms.append(match)

    # 3. Title Case multi-word phrases (domain-agnostic: Deep Learning, Return on Equity, Finite Element, etc.)
    for phrase in _TITLE_CASE_PHRASE_RE.findall(text):
        words = phrase.split()
        if words[0] in _NON_TECH_TITLE_FIRST_WORDS or len(words) > 5:
            continue
        # Only auto-lock if at least one word looks foreign/technical or not plain Indonesian prose.
        content_words = [w for w in words if w.lower() not in {"of", "on", "in", "and", "to", "for", "the"}]
        if any(is_likely_foreign_word(w, indonesian_vocab) for w in content_words):
            auto_terms.append(phrase)
            detected_foreign_terms.append(phrase)

    # 4. Cross-domain foreign terms + glosarium-lintas-bidang foreign entries present in text
    term_pool = set(CROSS_DOMAIN_FOREIGN_TERMS)
    if glossary_foreign_terms:
        term_pool.update(glossary_foreign_terms)
    for term in sorted(term_pool, key=len, reverse=True):
        if len(term) < 3:
            continue
        m = re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, re.IGNORECASE)
        if m:
            matched_str = m.group(0)
            auto_terms.append(matched_str)
            if not matched_str.isupper():
                detected_foreign_terms.append(matched_str)

    # 5. Explicitly italicized spans in source text (quoted terms are NOT forced as locked terms to avoid GAP-04 hallucinations)
    for q_match in _QUOTED_OR_ITALIC_RE.finditer(text):
        if q_match.group(2):
            span_text = q_match.group(2).strip()
            if span_text and len(span_text.split()) <= 4:
                auto_terms.append(span_text)
                detected_foreign_terms.append(span_text)

    manual_terms = _dedupe_preserve_order(user_locked_terms or [])
    auto_locked_raw = _dedupe_preserve_order(auto_terms)
    # Drop any hyphenated sub-fragment (e.g. 'to-end') already covered by a longer compound ('end-to-end').
    auto_locked = [
        term for term in auto_locked_raw
        if not (
            "-" in term
            and any(
                other.lower() != term.lower()
                and (other.lower().endswith("-" + term.lower()) or other.lower().startswith(term.lower() + "-"))
                for other in auto_locked_raw
            )
        )
    ]
    all_locked_terms = _dedupe_preserve_order(manual_terms + auto_locked)
    all_foreign_terms = _dedupe_preserve_order(detected_foreign_terms)

    sync_entities = _dedupe_preserve_order(references + measurements)
    all_protected_entities = _dedupe_preserve_order(references + measurements + citations + stats)

    # Count exact occurrences of every locked term in source text for anti-hallucination validation (GAP-04).
    plain_source = text.replace("*", "")
    locked_source_counts: dict[str, int] = {}
    for term in all_locked_terms:
        locked_source_counts[term] = len(
            re.findall(rf"(?<!\w){re.escape(term)}(?!\w)", plain_source, re.IGNORECASE)
        )

    return {
        "references": references,
        "measurements": measurements,
        "citations": citations,
        "stats": stats,
        "sync_entities": sync_entities,
        "protected_entities": all_protected_entities,
        "user_locked_terms": manual_terms,
        "auto_locked_terms": auto_locked,
        "locked_terms": all_locked_terms,
        "foreign_terms": all_foreign_terms,
        "locked_source_counts": locked_source_counts,
    }


def normalize_numbering(text: str) -> str:
    """Restore missing newlines before numbered items, convert bullets to 1., 2., 3., and re-index (GAP-03, GAP-1.4.1)."""
    prepped = text.replace("\r\n", "\n")
    # Split inline 'utama:1. ...' -> 'utama:\n1. ...'
    prepped = re.sub(r":\s*(1\.\s+)", r":\n\1", prepped)
    # Split inline subsequent list items ('komputasi.2. ...') without touching decimals like 'Tabel 4.2' or '1.5 mm'.
    prepped = re.sub(
        r"(?<=[.;:!?)\"*])\s*(?=(?:[2-9]|[1-9]\d)\.\s+[A-Za-z*])",
        "\n",
        prepped,
    )

    lines = prepped.split("\n")
    output_lines: list[str] = []
    list_counter = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            list_counter = 0
            output_lines.append("")
            continue

        num_match = _NUMBERED_LINE_RE.match(line)
        bul_match = _BULLET_LINE_RE.match(line) if not num_match else None

        if num_match:
            list_counter += 1
            body = num_match.group(2).strip()
            output_lines.append(f"{list_counter}. {body}")
        elif bul_match:
            list_counter += 1
            body = bul_match.group(1).strip()
            output_lines.append(f"{list_counter}. {body}")
        else:
            list_counter = 0
            output_lines.append(line)

    return "\n".join(output_lines)


def koreksi_imbuhan_asing(
    teks: str,
    indonesian_vocab: set[str] | None = None,
) -> str:
    """Deterministically fix glued and space-separated Indonesian affix + foreign words across all fields (GAP-1.4.4)."""
    result = teks

    # Naturalized Indonesian verb form preferred for upload (OK-04 / GAP-1.4.4).
    result = re.sub(r"\bdiupload\b", lambda m: "Diunggah" if m.group(0)[0].isupper() else "diunggah", result, flags=re.IGNORECASE)

    # 1. Fix glued forms across any discipline (e.g. ditraining -> di-training, discreening -> di-screening).
    def _fix_glued(match: re.Match[str]) -> str:
        full = match.group(0)
        prefix, root = match.group(1), match.group(2)
        full_low = full.lower()
        root_low = root.lower()
        if full_low in _KBBI_UPRIGHT_WORDS or (indonesian_vocab and full_low in indonesian_vocab):
            return full
        if root_low in _KBBI_UPRIGHT_WORDS or (indonesian_vocab and root_low in indonesian_vocab):
            return full
        # Trigger on known foreign verb/adj roots, any English gerund '-ing', or hyphenated foreign root.
        if (
            root_low in _FOREIGN_AFFIX_ROOTS
            or root_low in CROSS_DOMAIN_FOREIGN_TERMS
            or (root_low.endswith("ing") and len(root_low) >= 6)
            or "-" in root_low
        ):
            return f"{prefix}-{root}"
        return full

    result = _GLUED_AFFIX_RE.sub(_fix_glued, result)

    # 2. Fix spaced forms across any discipline (e.g. 'di fine-tuning' -> 'di-fine-tuning', 'pra processing' -> 'pra-processing').
    def _fix_spaced(match: re.Match[str]) -> str:
        prefix, raw_root = match.group(1), match.group(2)
        root = raw_root.strip("*")
        root_low = root.lower()
        prefix_low = prefix.lower()

        if root_low in _KBBI_UPRIGHT_WORDS or (indonesian_vocab and root_low in indonesian_vocab):
            return match.group(0)

        is_foreign_target = (
            root_low in _FOREIGN_AFFIX_ROOTS
            or root_low in CROSS_DOMAIN_FOREIGN_TERMS
            or (root_low.endswith("ing") and len(root_low) >= 6)
            or ("-" in root_low and is_likely_foreign_word(root_low.split("-")[-1], indonesian_vocab))
            or (prefix_low in {"pra", "pasca", "non", "meng", "me", "ter"} and is_likely_foreign_word(root_low, indonesian_vocab))
        )
        if is_foreign_target:
            return f"{prefix}-{raw_root}"
        return match.group(0)

    result = _SPACED_AFFIX_RE.sub(_fix_spaced, result)
    return result


def bersihkan_klise_pembuka_penutup(teks: str) -> str:
    """Fallback cleaner that removes lingering AI era-openers and summary cliches and fixes capitalization (GAP-1.4.2)."""
    def _cap_first(fragment: str) -> str:
        # Capitalize first alphabetic char while preserving leading '*' for italic spans.
        for idx, ch in enumerate(fragment):
            if ch.isalpha():
                return fragment[:idx] + ch.upper() + fragment[idx + 1:]
        return fragment

    lines = teks.split("\n")
    cleaned_lines: list[str] = []
    for line in lines:
        updated = _ERA_OPENER_RE.sub("", line)
        if updated != line and updated:
            updated = _cap_first(updated.lstrip())

        def _strip_cliche(match: re.Match[str]) -> str:
            return match.group(1)

        prev = updated
        updated = _CLICHE_SENTENCE_OPENER_RE.sub(_strip_cliche, updated)
        if updated != prev:
            # Re-capitalize start of line or sentence after stripped cliche.
            updated = _cap_first(updated)
            updated = re.sub(
                r"([.!?]\s+)(\*?)([a-z])",
                lambda m: m.group(1) + m.group(2) + m.group(3).upper(),
                updated,
            )
        cleaned_lines.append(updated)

    return "\n".join(cleaned_lines)


def sanitize_unicode(text: str) -> tuple[str, int]:
    """Remove weird/hidden Unicode symbols, raw Markdown clutter, percent spaces, and normalize ASCII (GAP-02, GAP-05)."""
    sanitized_count = 0
    cleaned = text

    # Normalize numbering first while bullet characters like '•' can still be identified as list items.
    cleaned = normalize_numbering(cleaned)

    # PATCH-05: Convert '640 × 640' back to '640x640' and strip any stray multiplication sign.
    cleaned, mul_count = _MULTIPLY_BETWEEN_DIGITS_RE.subn(r"\1x\2", cleaned)
    sanitized_count += mul_count
    stray_mul = cleaned.count("\u00d7")
    if stray_mul:
        sanitized_count += stray_mul
        cleaned = cleaned.replace("\u00d7", "x")

    # GAP-05: Remove stray spaces before percent sign ('93,4 %' -> '93,4%').
    cleaned, pct_count = _PERCENT_SPACE_RE.subn(r"\1%", cleaned)
    sanitized_count += pct_count

    for ch in _INVISIBLE_CHARS:
        count = cleaned.count(ch)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(ch, "")

    for ch in _SPECIAL_SPACES:
        count = cleaned.count(ch)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(ch, " ")

    for ch in _SPECIAL_DASHES:
        count = cleaned.count(ch)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(ch, "-")

    for ch in _SMART_DOUBLE_QUOTES:
        count = cleaned.count(ch)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(ch, '"')

    for ch in _SMART_SINGLE_QUOTES:
        count = cleaned.count(ch)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(ch, "'")

    # GAP-02: Remove decorative dividers, arrows, emojis, icons, and non-EYD symbols (preserving degree sign °).
    cleaned, div_cnt = _DECORATIVE_DIVIDER_RE.subn("", cleaned)
    cleaned, arr_cnt = _DECORATIVE_ARROW_RE.subn(" ", cleaned)
    sanitized_count += div_cnt + arr_cnt

    for sym in _DECORATIVE_SYMBOLS:
        count = cleaned.count(sym)
        if count:
            sanitized_count += count
            cleaned = cleaned.replace(sym, "")

    filtered_chars: list[str] = []
    for ch in cleaned:
        if unicodedata.category(ch) == "So" and ch not in _ALLOWED_SYMBOL_OTHER:
            sanitized_count += 1
            continue
        filtered_chars.append(ch)
    cleaned = "".join(filtered_chars)

    # Strip raw Markdown headings (#), bold (**), and underline (__).
    cleaned, h_cnt = _MD_HEADING_RE.subn("", cleaned)
    cleaned, b_cnt = _MD_BOLD_RE.subn(r"\1", cleaned)
    cleaned, ub_cnt = _MD_UNDER_BOLD_RE.subn(r"\1", cleaned)
    cleaned, ui_cnt = _MD_UNDER_ITALIC_RE.subn(r"*\1*", cleaned)
    sanitized_count += h_cnt + b_cnt + ub_cnt + ui_cnt

    normalized = unicodedata.normalize("NFKC", cleaned)
    for ch in _SPECIAL_DASHES:
        normalized = normalized.replace(ch, "-")
    normalized = _MULTIPLY_BETWEEN_DIGITS_RE.sub(r"\1x\2", normalized).replace("\u00d7", "x")
    normalized = _PERCENT_SPACE_RE.sub(r"\1%", normalized)
    normalized = _EYD_AFFIX_SPACING_RE.sub(r"\1-*\2*", normalized)

    lines = normalized.replace("\r\n", "\n").split("\n")
    normalized = "\n".join(re.sub(r"[ \t]{2,}", " ", line).strip() for line in lines)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()

    return normalized, sanitized_count


def _repair_nested_asterisks(text: str) -> str:
    """Repair malformed nested asterisks like '*Convolutional *Neural Network*' without bridging affix hyphens."""
    repaired = text
    for _ in range(3):
        repaired = re.sub(r"\*([A-Za-z0-9]+)\s+\*([^*\n]+?)\*", r"*\1 \2*", repaired)
        repaired = re.sub(r"\*{2,}([^*\n]+?)\*{2,}", r"*\1*", repaired)
    return repaired


def _balance_line_asterisks(text: str) -> str:
    """Guarantee zero unmatched stray '*' on any line."""
    fixed_lines: list[str] = []
    for line in text.split("\n"):
        if line.count("*") % 2 != 0:
            # Keep valid *...* pairs intact and strip any leftover unpaired '*'.
            parts = re.split(r"(\*[^*\n]+?\*)", line)
            cleaned_parts = [
                p if (p.startswith("*") and p.endswith("*") and len(p) > 2) else p.replace("*", "")
                for p in parts
            ]
            line = "".join(cleaned_parts)
        fixed_lines.append(line)
    return "\n".join(fixed_lines)


def perbaiki_italic_eyd(
    teks: str,
    istilah_asing: list[str] | None = None,
    indonesian_vocab: set[str] | None = None,
) -> str:
    """Nesting-safe EYD V foreign italic normalizer working across all academic disciplines (GAP-02, GAP-06)."""
    result = _repair_nested_asterisks(teks)

    # 1. Fix any wrapped '*affix-foreign*' -> 'affix-*foreign*' (e.g. '*non-linear*' -> 'non-*linear*').
    def _fix_wrapped_affix(match: re.Match[str]) -> str:
        prefix, root = match.group(1), match.group(2)
        if is_likely_foreign_word(root, indonesian_vocab):
            return f"{prefix}-*{root}*"
        return f"{prefix}-{root}"

    result = _WRAPPED_AFFIX_FOREIGN_RE.sub(_fix_wrapped_affix, result)

    # 2. Fix bare 'affix-foreign' generically for any non-KBBI foreign root (e.g. di-screening, pra-processing).
    def _fix_bare_affix(match: re.Match[str]) -> str:
        prefix, root = match.group(1), match.group(2)
        if is_likely_foreign_word(root, indonesian_vocab):
            return f"{prefix}-*{root}*"
        return match.group(0)

    # Only run bare affix fixer outside existing *...* spans.
    segs = re.split(r"(\*[^*\n]+\*)", result)
    result = "".join(
        seg if (seg.startswith("*") and seg.endswith("*") and len(seg) > 2)
        else _BARE_AFFIX_TOKEN_RE.sub(_fix_bare_affix, seg)
        for seg in segs
    )

    # 3. Repair split multi-word foreign phrases (e.g. '*feature* extraction' -> '*feature extraction*').
    candidates: list[str] = list(CROSS_DOMAIN_FOREIGN_TERMS)
    if istilah_asing:
        for term in istilah_asing:
            clean = term.strip()
            if not clean:
                continue
            # Keep pure uppercase acronyms upright (CNN, WHO, GDP, IoU, API) unless hyphenated like F1-score.
            if clean.isupper() or (re.match(r"^[A-Z0-9]+$", clean)) or clean in {"IoU", "mAP", "YOLOv11"}:
                continue
            if clean.lower() in _KBBI_UPRIGHT_WORDS:
                continue
            if clean.lower() not in {c.lower() for c in candidates}:
                candidates.append(clean)

    # Also detect any hyphenated foreign/scientific token present in output dynamically (GAP-06).
    for hyph in _HYPHENATED_SCIENTIFIC_RE.findall(result.replace("*", "")):
        if hyph.lower() not in {c.lower() for c in candidates}:
            candidates.append(hyph)

    # Self-consistency propagator: any short non-KBBI foreign phrase already italicized once by the LLM
    # is propagated consistently across all paragraphs so unseen vocabularies stay uniform.
    for span in re.findall(r"\*([^*\n]{3,40})\*", result):
        span_clean = span.strip()
        words = span_clean.split()
        if not words or len(words) > 4:
            continue
        if span_clean.isupper() or re.match(r"^(?:Tabel|Gambar|Grafik|Bagan|Persamaan|Lampiran)\b", span_clean):
            continue
        if any(is_likely_foreign_word(w, indonesian_vocab) for w in words):
            if span_clean.lower() not in {c.lower() for c in candidates}:
                candidates.append(span_clean)

    # Sort strictly longest-first so 'Convolutional Neural Network' always matches before 'Neural Network'.
    sorted_candidates = sorted(candidates, key=len, reverse=True)

    # First merge partially italicized multi-word phrases (e.g., '*feature* extraction').
    for phrase in sorted_candidates:
        if " " not in phrase:
            continue
        parts = phrase.split()
        flex = r"\s+".join(rf"\*?{re.escape(p)}\*?" for p in parts)
        if re.search(rf"\*{re.escape(parts[0])}|\*{re.escape(parts[-1])}", result, re.IGNORECASE):
            result = re.sub(
                rf"(?<!\w){flex}(?!\w)",
                lambda m: "*" + m.group(0).replace("*", "") + "*",
                result,
                flags=re.IGNORECASE,
            )

    # Wrap remaining bare foreign terms ONLY outside already-italicized *...* spans (GAP-02).
    for term in sorted_candidates:
        if term.lower() in {"non-linear", "pra-processing"}:
            continue
        segments = re.split(r"(\*[^*\n]+\*)", result)
        term_re = re.compile(rf"(?<![\w\-])({re.escape(term)})(?![\w\-])", re.IGNORECASE)
        updated: list[str] = []
        for seg in segments:
            if seg.startswith("*") and seg.endswith("*") and len(seg) > 2:
                updated.append(seg)
            else:
                updated.append(term_re.sub(r"*\1*", seg))
        result = "".join(updated)

    # 4. Keep pure uppercase acronyms and Indonesian Tabel/Gambar labels upright, clean spacing, balance '*'.
    result = re.sub(r"\*([A-Z]{2,}[0-9]*)\*", r"\1", result)
    result = re.sub(
        r"\*((?:Tabel|Gambar|Grafik|Bagan|Persamaan|Lampiran)\s+[A-Z0-9]+(?:\.\d+)*)\*",
        r"\1",
        result,
    )
    result = _repair_nested_asterisks(result)
    result = _EYD_AFFIX_SPACING_RE.sub(r"\1-*\2*", result)
    result = _balance_line_asterisks(result)
    return result


def cek_kualitas_anti_deteksi(teks_asli: str, teks_hasil: str) -> dict[str, Any]:
    """Compute local sentence-length burstiness (SD), 3-gram overlap, and AI rhetoric leaks."""
    plain_hasil = teks_hasil.replace("*", "")
    plain_asli = teks_asli.replace("*", "")

    kalimat_hasil = [
        k.strip()
        for k in re.split(r"[.!?]+", plain_hasil)
        if len(k.strip().split()) >= 3
    ]
    panjang_kalimat = [len(k.split()) for k in kalimat_hasil]
    burstiness_sd = statistics.stdev(panjang_kalimat) if len(panjang_kalimat) > 1 else 0.0

    def get_trigrams(text: str) -> set[tuple[str, str, str]]:
        words = re.findall(r"\b\w+\b", text.lower())
        if len(words) < 3:
            return set()
        return set(zip(words, words[1:], words[2:]))

    tri_asli = get_trigrams(plain_asli)
    tri_hasil = get_trigrams(plain_hasil)
    overlap = len(tri_asli & tri_hasil) / max(len(tri_asli), 1)
    overlap_pct = round(overlap * 100, 1)
    structure_change_pct = round(max(0.0, 100.0 - overlap_pct), 1)

    rhetoric_leaks = [
        label for label, rgx in _RHETORIC_CLICHE_PATTERNS if rgx.search(plain_hasil)
    ]

    perlu_retry = (
        (len(panjang_kalimat) >= 3 and burstiness_sd < 5.5)
        or overlap > 0.30
        or len(rhetoric_leaks) > 0
    )

    return {
        "burstiness_sd": round(burstiness_sd, 2),
        "sentence_count": len(panjang_kalimat),
        "trigram_overlap_pct": overlap_pct,
        "structure_change_pct": structure_change_pct,
        "rhetoric_leaks": rhetoric_leaks,
        "perlu_retry": perlu_retry,
    }


def _entity_present(entity: str, output_text: str, output_plain: str) -> bool:
    if entity in output_text or entity in output_plain:
        return True
    if entity.replace(" ", "").replace("-", "").isalpha():
        return re.search(rf"(?<!\w){re.escape(entity)}(?!\w)", output_plain, re.IGNORECASE) is not None
    return False


def validate_entities(
    protected_data: dict[str, Any],
    output_text: str,
) -> dict[str, Any]:
    output_plain = output_text.replace("*", "")

    sync_entities: list[str] = protected_data.get("sync_entities", [])
    missing_entities = [
        ent for ent in sync_entities if not _entity_present(ent, output_text, output_plain)
    ]

    locked_terms: list[str] = protected_data.get("locked_terms", [])
    missing_locked = [
        term for term in locked_terms if not _entity_present(term, output_text, output_plain)
    ]

    citations_and_stats: list[str] = (
        protected_data.get("citations", []) + protected_data.get("stats", [])
    )
    missing_citations = [
        item for item in citations_and_stats if not _entity_present(item, output_text, output_plain)
    ]

    # GAP-04: Detect hallucinated extra insertions of locked terms that exceed source frequency.
    source_counts: dict[str, int] = protected_data.get("locked_source_counts", {})
    hallucinated_terms: list[str] = []
    for term in locked_terms:
        src_cnt = source_counts.get(term, 0)
        out_cnt = len(re.findall(rf"(?<!\w){re.escape(term)}(?!\w)", output_plain, re.IGNORECASE))
        # Flag if a term appears in output when absent in source, or inflates sharply (> src_cnt + 1, or multi-word > src_cnt).
        is_multi = " " in term
        if (src_cnt == 0 and out_cnt > 0) or (is_multi and out_cnt > src_cnt) or (not is_multi and out_cnt > src_cnt + 1):
            hallucinated_terms.append(f"{term} ({src_cnt}x -> {out_cnt}x)")

    return {
        "entities_total": len(sync_entities),
        "entities_matched": len(sync_entities) - len(missing_entities),
        "entities_synced": len(missing_entities) == 0,
        "missing_entities": missing_entities,
        "locked_total": len(locked_terms),
        "locked_preserved": len(locked_terms) - len(missing_locked),
        "locked_all_preserved": len(missing_locked) == 0,
        "missing_locked_terms": missing_locked,
        "missing_citations": missing_citations,
        "hallucinated_terms": hallucinated_terms,
    }


def run_pass3(
    draft_text: str,
    source_text: str | None = None,
    locked_terms: list[str] | None = None,
    plain_output: bool = False,
) -> dict[str, Any]:
    """Run full v1.4.1 deterministic Pass 3 cleanup and quality audit."""
    protected = extract_protected_entities(
        source_text if source_text is not None else draft_text,
        user_locked_terms=locked_terms,
    )
    sanitized, sanitized_count = sanitize_unicode(draft_text)
    numbered = normalize_numbering(sanitized)
    no_cliche = bersihkan_klise_pembuka_penutup(numbered)
    affix_fixed = koreksi_imbuhan_asing(no_cliche)
    foreign_candidates = list(protected.get("foreign_terms", [])) + list(protected.get("locked_terms", []))
    italic_fixed = perbaiki_italic_eyd(affix_fixed, istilah_asing=foreign_candidates)
    final_marked = normalize_numbering(italic_fixed)

    validation = validate_entities(protected, final_marked)
    anti_det = (
        cek_kualitas_anti_deteksi(source_text, final_marked)
        if source_text is not None
        else {
            "burstiness_sd": cek_kualitas_anti_deteksi(final_marked, final_marked)["burstiness_sd"],
            "trigram_overlap_pct": None,
            "structure_change_pct": None,
            "rhetoric_leaks": cek_kualitas_anti_deteksi(final_marked, final_marked)["rhetoric_leaks"],
            "perlu_retry": False,
        }
    )

    output_text = final_marked.replace("*", "") if plain_output else final_marked
    return {
        "text": output_text,
        "unicode_sanitized": sanitized_count,
        "guardrails": validation,
        "anti_detection": anti_det,
    }


def _cli() -> int:
    import argparse
    import json
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="Pass 3 deterministic guardrails and anti-detection audit for Indonesian academic text."
    )
    parser.add_argument("--input", required=True, help="Path to draft text file to clean and audit.")
    parser.add_argument("--source", default=None, help="Optional path to original source text for overlap/entity sync.")
    parser.add_argument("--output", default=None, help="Optional path to write cleaned text.")
    parser.add_argument("--locked", default="", help="Comma-separated manual locked terms.")
    parser.add_argument("--plain", action="store_true", help="Strip all markdown '*' for clean plain text.")
    parser.add_argument("--report", action="store_true", help="Print human-readable quality gate summary to stderr.")
    parser.add_argument("--json", action="store_true", help="Output full JSON payload to stdout.")
    args = parser.parse_args()

    draft_text = Path(args.input).read_text(encoding="utf-8")
    source_text = Path(args.source).read_text(encoding="utf-8") if args.source else None
    locked = [t.strip() for t in args.locked.split(",") if t.strip()]

    res = run_pass3(
        draft_text=draft_text,
        source_text=source_text,
        locked_terms=locked,
        plain_output=args.plain,
    )

    if args.output:
        Path(args.output).write_text(res["text"], encoding="utf-8")

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif not args.output:
        print(res["text"])

    if args.report:
        ad = res["anti_detection"]
        g = res["guardrails"]
        print(
            f"[GATE] burstiness_sd={ad['burstiness_sd']} | "
            f"structure_change={ad['structure_change_pct']}% | "
            f"unicode_cleaned={res['unicode_sanitized']} | "
            f"entities={g['entities_matched']}/{g['entities_total']} | "
            f"rhetoric_leaks={len(ad['rhetoric_leaks'])} | "
            f"hallucinated={len(g['hallucinated_terms'])} | "
            f"retry={ad['perlu_retry']}",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
