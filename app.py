"""
AI-Based File Manager - Midnight Archive Edition
"""

import hashlib
import html
import os
import re
import sqlite3
from difflib import SequenceMatcher
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

try:
    from google import genai as google_genai
except ImportError:
    google_genai = None

try:
    import google.generativeai as legacy_google_genai
except ImportError:
    legacy_google_genai = None


load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORGANIZED_DIR = os.path.join(BASE_DIR, "Organized_Files")
DATABASE_PATH = os.path.join(BASE_DIR, "file_manager.db")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
CATEGORIES = ("Documents", "Images", "Videos", "Audio", "Code", "Others")
EXTENSION_CATEGORY_MAP = {
    "pdf": "Documents",
    "doc": "Documents",
    "docx": "Documents",
    "txt": "Documents",
    "rtf": "Documents",
    "ppt": "Documents",
    "pptx": "Documents",
    "xls": "Documents",
    "xlsx": "Documents",
    "csv": "Documents",
    "jpg": "Images",
    "jpeg": "Images",
    "png": "Images",
    "gif": "Images",
    "bmp": "Images",
    "webp": "Images",
    "mp4": "Videos",
    "mov": "Videos",
    "avi": "Videos",
    "mkv": "Videos",
    "wmv": "Videos",
    "mp3": "Audio",
    "wav": "Audio",
    "m4a": "Audio",
    "aac": "Audio",
    "flac": "Audio",
    "py": "Code",
    "js": "Code",
    "ts": "Code",
    "java": "Code",
    "cpp": "Code",
    "c": "Code",
    "html": "Code",
    "css": "Code",
    "json": "Code",
    "sql": "Code",
}
SEMANTIC_GROUPS = [
    {"document", "documents", "doc", "docs", "pdf", "report", "note", "notes", "certificate", "resume", "text"},
    {"image", "images", "photo", "photos", "picture", "pictures", "jpg", "jpeg", "png", "gif", "screenshot"},
    {"video", "videos", "movie", "clip", "recording", "mp4", "mov", "avi", "mkv"},
    {"audio", "song", "music", "voice", "recording", "mp3", "wav", "m4a", "aac"},
    {"code", "script", "program", "source", "python", "javascript", "java", "cpp", "sql"},
]
EMPTY_COLUMNS = ["id", "filename", "filepath", "category", "tags", "file_hash", "upload_date"]

os.makedirs(ORGANIZED_DIR, exist_ok=True)

st.set_page_config(page_title="Midnight Archive", page_icon=":card_index_dividers:", layout="wide")
st.session_state.setdefault("upload_feedback", None)
st.session_state.setdefault("celebrate_upload", False)


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Outfit:wght@300;400;500;600&display=swap');

:root {
    --void: #0A0A0C;
    --parchment: #EAE6DF;
    --red: #D63C2A;
    --border: #1A1A1A;
    --card-bg: #0F0F12;
    --muted: #6B6860;
    --success: #2D6A4F;
    --info: #355070;
}

#MainMenu, header, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {
    display: none !important;
}

html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], section[data-testid="stSidebar"] {
    background-color: var(--void) !important;
    color: var(--parchment) !important;
    font-family: 'Outfit', sans-serif !important;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0A0A0C 0%, #0E0E11 100%) !important;
    border-right: 1px solid var(--border) !important;
}

section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Cormorant Garamond', serif !important;
    color: var(--parchment) !important;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {
    color: var(--muted) !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid var(--border) !important;
    padding: 0 !important;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'Cormorant Garamond', serif !important;
    font-size: 1.25rem !important;
    font-weight: 600 !important;
    color: var(--muted) !important;
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    padding: 0.8rem 2rem !important;
    transition: all 0.3s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--parchment) !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: var(--red) !important;
    border-bottom: 2px solid var(--red) !important;
}

.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

input, .stTextInput input, [data-testid="stTextInput"] input {
    background: var(--card-bg) !important;
    color: var(--parchment) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
    padding: 0.7rem 1rem !important;
}

[data-testid="stFileUploader"] {
    background: var(--card-bg) !important;
    border: 1px dashed var(--border) !important;
    border-radius: 12px !important;
    padding: 2rem !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--red) !important;
}

.stButton > button,
[data-testid="stFormSubmitButton"] > button {
    background: var(--red) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #B8321F !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(214, 60, 42, 0.3) !important;
}

.archive-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.8rem 2rem;
    margin: 0.8rem 0;
    transition: all 0.25s ease;
}

.archive-card:hover {
    transform: translateY(-2px);
    border-color: #2A2A2A;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

.archive-card .card-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.3rem;
    font-weight: 600;
    color: var(--parchment);
    margin-bottom: 0.6rem;
    word-break: break-all;
}

.archive-card .card-meta {
    font-size: 0.82rem;
    color: var(--muted);
    line-height: 1.8;
}

.archive-card .card-meta strong {
    color: var(--parchment);
}

.archive-card .card-tag {
    display: inline-block;
    background: #1A1A1E;
    color: var(--muted);
    padding: 0.2rem 0.65rem;
    border-radius: 20px;
    font-size: 0.72rem;
    margin: 0.15rem 0.2rem 0.15rem 0;
    border: 1px solid var(--border);
}

.archive-card .card-category {
    display: inline-block;
    background: rgba(214, 60, 42, 0.12);
    color: var(--red);
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
    border: 1px solid rgba(214, 60, 42, 0.2);
}

.hero {
    padding: 3rem 0 2rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2rem;
}

.hero h1 {
    font-family: 'Cormorant Garamond', serif;
    font-size: 3rem;
    font-weight: 700;
    color: var(--parchment);
    margin: 0;
    line-height: 1.1;
}

.hero p {
    color: var(--muted);
    font-size: 1rem;
    margin: 0.5rem 0 0 0;
    font-weight: 300;
}

.stat-row {
    display: flex;
    gap: 1.2rem;
    margin: 1.5rem 0 0.5rem 0;
    flex-wrap: wrap;
}

.stat-pill {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem 1.5rem;
    flex: 1;
    min-width: 140px;
    text-align: center;
}

.stat-pill .stat-val {
    font-family: 'Cormorant Garamond', serif;
    font-size: 2rem;
    font-weight: 700;
    color: var(--parchment);
}

.stat-pill .stat-label {
    font-size: 0.72rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 0.15rem;
}

.msg-success, .msg-error, .msg-info {
    padding: 1rem 1.4rem;
    border-radius: 8px;
    margin: 0.8rem 0;
    font-size: 0.92rem;
}

.msg-success {
    background: rgba(45, 106, 79, 0.15);
    border: 1px solid rgba(45, 106, 79, 0.3);
    color: #A7D5B8;
}

.msg-error {
    background: rgba(214, 60, 42, 0.12);
    border: 1px solid rgba(214, 60, 42, 0.25);
    color: #F0A8A0;
}

.msg-info {
    background: rgba(53, 80, 112, 0.18);
    border: 1px solid rgba(53, 80, 112, 0.35);
    color: #C5D6F2;
}

.section-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.6rem;
    font-weight: 600;
    color: var(--parchment);
    margin: 1.5rem 0 1rem 0;
}

.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    color: var(--muted);
}

.empty-state .empty-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
    opacity: 0.5;
}
</style>
""",
    unsafe_allow_html=True,
)


def get_conn():
    return sqlite3.connect(DATABASE_PATH)


def init_db():
    conn = get_conn()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            filepath TEXT NOT NULL,
            category TEXT NOT NULL,
            tags TEXT,
            file_hash TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def insert_file(filename, filepath, category, tags, file_hash):
    conn = get_conn()
    conn.execute(
        "INSERT INTO files (filename, filepath, category, tags, file_hash) VALUES (?, ?, ?, ?, ?)",
        (filename, filepath, category, tags, file_hash),
    )
    conn.commit()
    conn.close()


def fetch_all():
    conn = get_conn()
    try:
        df = pd.read_sql_query("SELECT * FROM files ORDER BY upload_date DESC, id DESC", conn)
    finally:
        conn.close()

    if df.empty:
        return pd.DataFrame(columns=EMPTY_COLUMNS)
    return df.fillna("")


def hash_exists(file_hash):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM files WHERE file_hash = ?", (file_hash,))
    exists = cur.fetchone() is not None
    conn.close()
    return exists


def delete_file(file_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT filepath, filename FROM files WHERE id = ?", (file_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False, ""

    cur.execute("DELETE FROM files WHERE id = ?", (file_id,))
    conn.commit()
    conn.close()

    try:
        if os.path.exists(row[0]):
            os.remove(row[0])
    except OSError:
        pass

    return True, row[1]


def md5(data):
    return hashlib.md5(data).hexdigest()


def normalize_tokens(text):
    return [token for token in re.split(r"[^a-zA-Z0-9]+", text.lower()) if token]


def format_tag(token):
    cleaned = re.sub(r"[^a-zA-Z0-9+#]+", " ", token).strip()
    if not cleaned:
        return ""
    if cleaned.isupper() or (len(cleaned) <= 4 and " " not in cleaned):
        return cleaned.upper()
    return " ".join(part.capitalize() for part in cleaned.split())


def guess_category_from_name(filename):
    path = Path(filename)
    suffix = path.suffix.lower().lstrip(".")
    if suffix in EXTENSION_CATEGORY_MAP:
        return EXTENSION_CATEGORY_MAP[suffix]

    stem = path.stem.lower()
    keyword_map = {
        "Documents": {"report", "certificate", "invoice", "notes", "resume", "assignment", "project"},
        "Images": {"image", "photo", "picture", "scan", "screenshot", "wallpaper"},
        "Videos": {"video", "movie", "clip", "recording", "reel"},
        "Audio": {"audio", "song", "music", "voice", "podcast"},
        "Code": {"script", "code", "app", "program", "query", "backend", "frontend"},
    }
    for category, keywords in keyword_map.items():
        if any(keyword in stem for keyword in keywords):
            return category
    return "Others"


def generate_local_tags(filename, category):
    path = Path(filename)
    seeds = []
    suffix = path.suffix.lower().lstrip(".")
    singular_category = category[:-1] if category.endswith("s") else category
    seeds.extend([singular_category, category])
    if suffix:
        seeds.append(suffix)
    seeds.extend(normalize_tokens(path.stem))

    unique_tags = []
    seen = set()
    for seed in seeds:
        tag = format_tag(seed)
        lowered = tag.lower()
        if tag and lowered not in seen:
            seen.add(lowered)
            unique_tags.append(tag)

    while len(unique_tags) < 3:
        filler = ["Archive", "File", "Manager"][len(unique_tags)]
        unique_tags.append(filler)

    return unique_tags[:4]


def parse_ai_response(response_text, filename):
    if not response_text or "|" not in response_text:
        return None

    category_part, tag_part = response_text.split("|", 1)
    category = category_part.strip().title()
    if category not in CATEGORIES:
        return None

    ai_tags = [format_tag(tag) for tag in tag_part.split(",")]
    ai_tags = [tag for tag in ai_tags if tag]
    fallback_tags = generate_local_tags(filename, category)

    merged_tags = []
    seen = set()
    for tag in ai_tags + fallback_tags:
        lowered = tag.lower()
        if lowered not in seen:
            seen.add(lowered)
            merged_tags.append(tag)

    return category, ",".join(merged_tags[:4])


def build_ai_client(api_key):
    if not api_key:
        return None, "API key is optional. Local categorization is active until you add Gemini."

    if google_genai is not None:
        try:
            return {"kind": "modern", "client": google_genai.Client(api_key=api_key)}, "Gemini client ready."
        except Exception:
            pass

    if legacy_google_genai is not None:
        try:
            legacy_google_genai.configure(api_key=api_key)
            model = legacy_google_genai.GenerativeModel(GEMINI_MODEL)
            return {"kind": "legacy", "client": model}, "Gemini client ready."
        except Exception:
            pass

    return None, "Gemini SDK unavailable here, so the local classifier will keep the demo running."


def analyze_file(ai_client, filename):
    fallback_category = guess_category_from_name(filename)
    fallback_tags = ",".join(generate_local_tags(filename, fallback_category))

    if not ai_client:
        return fallback_category, fallback_tags, "Local classifier"

    prompt = (
        f"Categorize this file based only on its filename: '{filename}'. "
        "Pick exactly one category from: Documents, Images, Videos, Audio, Code, Others. "
        "Also provide 3 short search tags. Return only: Category|tag1,tag2,tag3"
    )

    try:
        if ai_client["kind"] == "modern":
            response = ai_client["client"].models.generate_content(model=GEMINI_MODEL, contents=prompt)
            response_text = getattr(response, "text", "") or ""
        else:
            response = ai_client["client"].generate_content(prompt)
            response_text = getattr(response, "text", "") or ""

        parsed = parse_ai_response(response_text.strip(), filename)
        if parsed:
            return parsed[0], parsed[1], "Gemini AI"
    except Exception:
        pass

    return fallback_category, fallback_tags, "Local classifier"


def build_unique_path(directory, filename):
    path = Path(directory) / filename
    if not path.exists():
        return str(path)

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 2
    while True:
        candidate = Path(directory) / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return str(candidate)
        counter += 1


def build_search_text(row):
    filename = str(row.get("filename", ""))
    suffix = Path(filename).suffix.lower().lstrip(".")
    parts = [
        filename,
        str(row.get("category", "")),
        str(row.get("tags", "")),
        suffix,
        Path(filename).stem,
    ]
    return " ".join(parts).lower()


def expand_query_tokens(tokens):
    expanded = set(tokens)
    for token in list(tokens):
        for group in SEMANTIC_GROUPS:
            if token in group:
                expanded.update(group)
    return expanded


def semantic_search(query, df):
    if df.empty or not query.strip():
        return pd.DataFrame(columns=list(df.columns) + ["match_score"])

    query_text = query.strip().lower()
    query_tokens = normalize_tokens(query_text)
    expanded_tokens = expand_query_tokens(query_tokens) if query_tokens else {query_text}

    matches = []
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        filename = str(row_dict.get("filename", "")).lower()
        tags = str(row_dict.get("tags", "")).lower()
        category = str(row_dict.get("category", "")).lower()
        search_text = build_search_text(row_dict)

        score = 0.0
        if query_text in filename:
            score += 10
        if query_text in tags:
            score += 8
        if query_text in search_text:
            score += 5

        for token in expanded_tokens:
            if token in filename:
                score += 4
            elif token in tags:
                score += 3
            elif token in search_text:
                score += 2

        score += SequenceMatcher(None, query_text, filename).ratio() * 3
        score += SequenceMatcher(None, query_text, tags).ratio() * 2
        score += SequenceMatcher(None, query_text, category).ratio()

        if score >= 2.5:
            row_dict["match_score"] = round(score, 2)
            matches.append(row_dict)

    if not matches:
        return pd.DataFrame(columns=list(df.columns) + ["match_score"])

    result = pd.DataFrame(matches)
    return result.sort_values(by=["match_score", "upload_date", "id"], ascending=[False, False, False], kind="stable")


def render_card(row, show_score=False):
    tags_html = ""
    for raw_tag in str(row.get("tags", "")).split(","):
        tag = raw_tag.strip()
        if tag:
            tags_html += f'<span class="card-tag">{html.escape(tag)}</span>'

    date_str = str(row.get("upload_date", ""))[:16]
    score_html = ""
    if show_score and row.get("match_score") is not None:
        score_html = f"<br><strong>Match Score:</strong> {row['match_score']}"

    return f"""
    <div class="archive-card">
        <div class="card-title">{html.escape(str(row.get('filename', 'Untitled')))}</div>
        <div class="card-meta">
            <span class="card-category">{html.escape(str(row.get('category', 'Others')))}</span><br>
            {tags_html}<br>
            <strong>ID:</strong> {html.escape(str(row.get('id', 'N/A')))}
            &nbsp; | &nbsp;
            <strong>Archived:</strong> {html.escape(date_str or 'Unknown')}
            {score_html}
        </div>
    </div>
    """


def render_upload_summary(summary):
    tags_html = "".join(
        f'<span class="card-tag">{html.escape(tag)}</span>'
        for tag in summary["tags"].split(",")
        if tag.strip()
    )
    return f"""
    <div class="archive-card">
        <div class="card-title">{html.escape(summary['filename'])}</div>
        <div class="card-meta">
            <span class="card-category">{html.escape(summary['category'])}</span><br>
            {tags_html}<br>
            <strong>Source:</strong> {html.escape(summary['source'])}<br>
            <strong>Hash:</strong> <code>{html.escape(summary['file_hash'])}</code><br>
            <strong>Saved To:</strong> {html.escape(summary['filepath'])}
        </div>
    </div>
    """


init_db()
all_df = fetch_all()
total_files = len(all_df)
category_count = all_df["category"].nunique() if total_files else 0
last_archive_date = str(all_df.iloc[0]["upload_date"])[:10] if total_files else "-"

with st.sidebar:
    st.markdown("## Archive Keys")
    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input(
        "Gemini API Key",
        value=env_key,
        type="password",
        help="Optional. The app still works with local categorization if Gemini is unavailable.",
    )
    ai_client, ai_status = build_ai_client(api_key)
    status_class = "msg-success" if ai_client else "msg-info"
    st.markdown(f'<div class="{status_class}">{html.escape(ai_status)}</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## Vault Stats")
    st.metric("Total Archived", total_files)
    st.metric("Categories", category_count)

    if total_files:
        st.markdown("#### Breakdown")
        for category, count in all_df["category"].value_counts().items():
            st.markdown(f"- **{category}**: {count}")

    st.markdown("---")
    st.markdown(
        "<p style='color:#6B6860;font-size:0.75rem;text-align:center;'>"
        "Midnight Archive v1.1 - stable upload flow"
        "</p>",
        unsafe_allow_html=True,
    )


st.markdown(
    """
<div class="hero">
    <h1>Midnight Archive</h1>
    <p>AI-powered file intelligence to categorize, search, and manage your digital collection.</p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    f"""
<div class="stat-row">
    <div class="stat-pill"><div class="stat-val">{total_files}</div><div class="stat-label">Files Archived</div></div>
    <div class="stat-pill"><div class="stat-val">{category_count}</div><div class="stat-label">Categories</div></div>
    <div class="stat-pill"><div class="stat-val">{html.escape(last_archive_date)}</div><div class="stat-label">Last Archive</div></div>
    <div class="stat-pill"><div class="stat-val">{len(os.listdir(ORGANIZED_DIR))}</div><div class="stat-label">Folders Created</div></div>
</div>
""",
    unsafe_allow_html=True,
)


tab1, tab2, tab3 = st.tabs(["Upload Archive", "Dashboard", "Semantic Search"])


with tab1:
    st.markdown('<div class="section-title">Submit to the Archive</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="msg-info">Uploads are now processed only when you click "Archive File", '
        "so the app will not re-upload the same file on rerun.</div>",
        unsafe_allow_html=True,
    )

    feedback = st.session_state.pop("upload_feedback", None)
    if feedback:
        message_class = "msg-success" if feedback["type"] == "success" else "msg-error"
        st.markdown(f'<div class="{message_class}">{html.escape(feedback["message"])}</div>', unsafe_allow_html=True)
        if feedback["type"] == "success":
            st.markdown(render_upload_summary(feedback["summary"]), unsafe_allow_html=True)

    if st.session_state.pop("celebrate_upload", False):
        st.balloons()

    with st.form("archive_upload_form", clear_on_submit=True):
        uploaded = st.file_uploader(
            "Choose a file",
            type=None,
            help="Any file type. Duplicates are detected using MD5 hashing.",
        )
        submitted = st.form_submit_button("Archive File")

    if submitted:
        if uploaded is None:
            st.markdown('<div class="msg-error">Please choose a file before clicking archive.</div>', unsafe_allow_html=True)
        else:
            file_bytes = uploaded.getvalue()
            if not file_bytes:
                st.markdown('<div class="msg-error">The selected file is empty or could not be read.</div>', unsafe_allow_html=True)
            else:
                file_hash = md5(file_bytes)
                if hash_exists(file_hash):
                    st.markdown(
                        '<div class="msg-error">Duplicate detected. This exact file is already in the archive.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    with st.spinner("Classifying and archiving your file..."):
                        category, tags, source = analyze_file(ai_client, uploaded.name)
                        category_dir = os.path.join(ORGANIZED_DIR, category)
                        os.makedirs(category_dir, exist_ok=True)
                        save_path = build_unique_path(category_dir, uploaded.name)

                        try:
                            with open(save_path, "wb") as handle:
                                handle.write(file_bytes)
                        except OSError as exc:
                            st.markdown(
                                f'<div class="msg-error">Save failed: {html.escape(str(exc))}</div>',
                                unsafe_allow_html=True,
                            )
                        else:
                            insert_file(uploaded.name, save_path, category, tags, file_hash)
                            st.session_state["upload_feedback"] = {
                                "type": "success",
                                "message": f'"{uploaded.name}" was archived successfully.',
                                "summary": {
                                    "filename": uploaded.name,
                                    "category": category,
                                    "tags": tags,
                                    "source": source,
                                    "file_hash": file_hash,
                                    "filepath": save_path,
                                },
                            }
                            st.session_state["celebrate_upload"] = True
                            st.rerun()


with tab2:
    st.markdown('<div class="section-title">Archived Files</div>', unsafe_allow_html=True)
    dashboard_df = fetch_all()

    if dashboard_df.empty:
        st.markdown(
            """
        <div class="empty-state">
            <div class="empty-icon">No files yet</div>
            <p>The archive is empty. Upload files from the Upload Archive tab.</p>
        </div>
        """,
            unsafe_allow_html=True,
        )
    else:
        for _, row in dashboard_df.iterrows():
            st.markdown(render_card(row.to_dict()), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-title">Remove from Archive</div>', unsafe_allow_html=True)
    delete_id = st.text_input("Enter File ID to delete", placeholder="e.g. 3", key="delete_input")

    if st.button("Delete File", key="delete_button"):
        if not delete_id:
            st.markdown('<div class="msg-error">Enter a file ID before deleting.</div>', unsafe_allow_html=True)
        else:
            try:
                numeric_id = int(delete_id)
            except ValueError:
                st.markdown('<div class="msg-error">File ID must be a number.</div>', unsafe_allow_html=True)
            else:
                deleted, filename = delete_file(numeric_id)
                if deleted:
                    st.markdown(
                        f'<div class="msg-success">"{html.escape(filename)}" (ID {numeric_id}) was removed from the archive.</div>',
                        unsafe_allow_html=True,
                    )
                    st.rerun()
                else:
                    st.markdown(
                        f'<div class="msg-error">No file found with ID {numeric_id}.</div>',
                        unsafe_allow_html=True,
                    )


with tab3:
    st.markdown('<div class="section-title">Search the Archive</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="msg-info">Search checks filenames, tags, categories, extensions, and related words '
        'like "photo" for images or "document" for PDFs.</div>',
        unsafe_allow_html=True,
    )
    search_query = st.text_input(
        "Search filenames, tags, and related terms",
        placeholder="e.g. certificate, photo, python, audio",
        key="search_input",
    )
    search_df = fetch_all()

    if search_query.strip():
        results = semantic_search(search_query, search_df)
        if results.empty:
            st.markdown(
                f"""
            <div class="empty-state">
                <div class="empty-icon">No match</div>
                <p>No results for "<strong>{html.escape(search_query)}</strong>". Try another keyword.</p>
            </div>
            """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<p style="color:#6B6860;font-size:0.9rem;">Found <strong style="color:#EAE6DF;">{len(results)}</strong> result(s)</p>',
                unsafe_allow_html=True,
            )
            for _, row in results.iterrows():
                st.markdown(render_card(row.to_dict(), show_score=True), unsafe_allow_html=True)
    else:
        st.markdown(
            """
        <div class="empty-state">
            <div class="empty-icon">Search ready</div>
            <p>Type a keyword to search across filenames, tags, and related file meanings.</p>
        </div>
        """,
            unsafe_allow_html=True,
        )
