<div align="center">

# 📜 Midnight Archive

### AI-Powered File Intelligence — Built with Google Gemini 3 Flash

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.56+-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-3%20Flash-4285F4?logo=google&logoColor=white)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

<br>

*Categorize, search, and manage your digital collection — automatically.*

</div>

---

## 📖 Description

**Midnight Archive** is a premium AI-powered file management system with a bespoke dark editorial UI. Upload any file — the **Gemini 3 Flash** model reads its filename, classifies it into a category, generates searchable tags, and physically organizes it into folders. Duplicates are blocked at the gate via MD5 hashing. Every record lives in a local SQLite database with full CRUD support.

---

## ✨ Features

### 🤖 AI-Powered Categorization
- Google **Gemini 3 Flash (Preview)** analyzes file names and assigns one of six categories: `Documents`, `Images`, `Videos`, `Audio`, `Code`, or `Others`.
- Generates **3 descriptive search tags** per file for discoverability.
- Files are physically organized into `Organized_Files/{Category}/` subfolders.

### 🔒 Duplicate Detection
- Every uploaded file is hashed with **MD5** before storage.
- Identical content (even under different names) is **blocked** with a clear error message.

### 🔍 Semantic Search
- Case-insensitive full-text search across **filenames** and **AI-generated tags** using SQL wildcards.
- Instant results rendered as styled cards — no tables.

### 🎨 Midnight Archive UI
- **Cormorant Garamond** serif headers + **Outfit** body text — no default fonts.
- Deep void background (`#0A0A0C`), parchment text (`#EAE6DF`), archival red accents (`#D63C2A`).
- Default Streamlit chrome (header, menu, footer) fully hidden.
- Card-based dashboard with hover animations — zero `st.dataframe` or `st.table`.

---

## 🛠️ Tech Stack

| Layer        | Technology                                                         |
| ------------ | ------------------------------------------------------------------ |
| **Frontend** | [Streamlit](https://streamlit.io) — Custom-themed editorial UI     |
| **AI Model** | [Google Gemini 3 Flash](https://ai.google.dev) — File intelligence |
| **Database** | SQLite3 — Embedded metadata storage                                |
| **Data**     | [Pandas](https://pandas.pydata.org) — Query and display            |
| **Hashing**  | hashlib (MD5) — Duplicate detection                                |
| **Config**   | python-dotenv — Secure API key loading                             |
| **Language** | Python 3.9+                                                        |

---

## 🚀 How to Run Locally

### Prerequisites
- **Python 3.9+** installed.
- A **Gemini API Key** — free at [Google AI Studio](https://aistudio.google.com/app/apikey).

### Step 1 — Clone & Enter

```bash
git clone https://github.com/your-username/midnight-archive.git
cd midnight-archive
```

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 — Set API Key (optional)

Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_api_key_here
```
Or simply paste it into the sidebar when the app loads.

### Step 4 — Launch

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 📁 Project Structure

```
midnight-archive/
├── app.py                  # Main Streamlit app (Midnight Archive theme)
├── create_demo_files.py    # Generates 10 test files for quick demo
├── requirements.txt        # Python dependencies
├── .env                    # API key (gitignored)
├── README.md               # This file
├── file_manager.db         # SQLite database (auto-created)
├── Organized_Files/        # AI-sorted file storage (auto-created)
│   ├── Documents/
│   ├── Images/
│   ├── Videos/
│   ├── Audio/
│   ├── Code/
│   └── Others/
└── Demo_Files/             # Test files from create_demo_files.py
```

---

## 🧪 Quick Demo

Generate 10 test files and upload them to see AI categorization in action:

```bash
python create_demo_files.py
```

Then upload files like `Q3_Financial_Report.pdf`, `python_script.py`, or `funny_cat.mp4` from the `Demo_Files/` folder through the app.

---

## 📄 License

This project is open-source under the [MIT License](LICENSE).

---

<div align="center">

**Midnight Archive v1.0 · Gemini 3 Flash**

</div>
