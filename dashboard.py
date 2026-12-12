"""Local human review of chunking. No LLM, embedding, or transcription calls."""
import hashlib
import html
import json
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st
import tiktoken
from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter, TokenTextSplitter

ROOT = Path(__file__).resolve().parent


def split_text(text, method, size, overlap):
    """Return text chunks; size/overlap use the selected method's unit."""
    if not 0 <= overlap < size:
        raise ValueError("Overlap must be smaller than chunk size.")
    if method == "Fixed characters":
        splitter = CharacterTextSplitter(
            separator="", chunk_size=size, chunk_overlap=overlap,
            strip_whitespace=False,
        )
    elif method == "Recursive characters":
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=size, chunk_overlap=overlap,
            separators=[r"\n\n", r"\n", r"(?<=[.!?])\s+", r" ", ""],
            is_separator_regex=True, keep_separator="end",
        )
    else:
        splitter = TokenTextSplitter(
            encoding_name="cl100k_base", chunk_size=size, chunk_overlap=overlap,
            disallowed_special=(),
        )
    return splitter.split_text(text)


def preview(text):
    """Escape source text before rendering; documents cannot inject HTML."""
    return '<pre style="white-space:pre-wrap;overflow-wrap:anywhere">' + html.escape(text) + '</pre>'


def main():
    st.set_page_config(page_title="Chunk Review", layout="wide")
    st.title("Chunk Review")
    st.caption("Human review of PDF OCR and podcast chunks. Local processing; no API calls.")
    source = st.selectbox("Source", ["PDF OCR", "Podcast transcript", "Upload UTF-8 text"])
    pages = None
    if source == "Upload UTF-8 text":
        uploaded = st.file_uploader("Choose a .txt file", type=["txt"])
        if uploaded is None:
            st.info("Upload text to begin, or select an existing lab output.")
            return
        try:
            original = uploaded.getvalue().decode("utf-8-sig")
        except UnicodeDecodeError:
            st.error("Please use a UTF-8 text file.")
            return
        source_name = uploaded.name
    else:
        source_name = "pdf_ocr.txt" if source == "PDF OCR" else "podcast_transcript.txt"
        path = ROOT / "outputs" / source_name
        if not path.exists():
            st.info(f"Not found: outputs/{source_name}. Run the notebook preparation or upload its text output.")
            return
        original = path.read_text(encoding="utf-8")
        if source == "PDF OCR":
            st.warning("OCR may mix columns or misread words. Chunking does not repair source errors.")
            page_path = ROOT / "outputs" / "pdf_pages.json"
            if page_path.exists() and st.checkbox("Keep PDF page boundaries", value=True):
                try:
                    candidate = json.loads(page_path.read_text(encoding="utf-8"))
                    if not isinstance(candidate, list) or not all(
                        isinstance(p, dict) and isinstance(p.get("text"), str) and "page" in p
                        for p in candidate
                    ):
                        raise ValueError("Expected a list of page/text records.")
                    pages = candidate
                    original = "\n\n".join(p["text"] for p in pages)
                except (ValueError, TypeError) as error:
                    st.error(f"Cannot load page metadata: {error}")
                    return

    if not original.strip():
        st.warning("This source has no text to split.")
        return
    fingerprint = hashlib.sha256(original.encode()).hexdigest()
    method = st.sidebar.selectbox("Method", ["Fixed characters", "Recursive characters", "Tokens"])
    unit = "tokens" if method == "Tokens" else "characters"
    st.sidebar.caption(f"Size and overlap below are in {unit}. 500 tokens is not 500 characters.")
    size = int(st.sidebar.number_input("Chunk size", min_value=50, max_value=5000, value=500, step=50))
    overlap = int(st.sidebar.number_input("Requested overlap", min_value=0, max_value=4999, value=50, step=10))
    if overlap >= size:
        st.error("Overlap must be smaller than chunk size.")
        return
    st.sidebar.caption("Recursive overlap is a target, not a guarantee. Change settings to regenerate chunks.")

    records = []
    for page in pages if pages is not None else [{"page": None, "text": original}]:
        for chunk in split_text(page["text"], method, size, overlap):
            records.append({"page": page["page"], "text": chunk})
    if not records:
        st.warning("No chunks produced.")
        return
    encoding = tiktoken.get_encoding("cl100k_base")
    stats = [{"Chunk": i, "Page": r["page"], "Characters": len(r["text"]),
              "Tokens": len(encoding.encode(r["text"], disallowed_special=()))}
             for i, r in enumerate(records, 1)]
    a, b = st.columns(2)
    a.metric("Chunks", len(records))
    b.metric("Source characters", len(original))
    st.caption("Counts describe size, not quality. Human judgments below are not measured retrieval accuracy.")
    with st.expander("Chunk sizes"):
        st.dataframe(stats, width="stretch")
    selected = st.selectbox("Inspect chunk", range(len(records)), format_func=lambda i: f"Chunk {i + 1}")
    current = records[selected]
    left, right = st.columns(2)
    with left:
        st.subheader("Source text")
        display_source = next(p["text"] for p in pages if p["page"] == current["page"]) if pages else original
        if current["page"] is not None:
            st.caption(f"Page {current['page']}")
        st.text_area("Unmodified source", value=display_source, height=350, disabled=True)
    with right:
        st.subheader(f"Chunk {selected + 1}")
        st.markdown(preview(current["text"]), unsafe_allow_html=True)
        if selected + 1 < len(records):
            st.caption("Next chunk begins (first 200 characters; preview ends may be truncated)")
            st.code(records[selected + 1]["text"][:200], language=None)
        st.caption("Select a different chunk to inspect another boundary. Repeated text may be overlap.")

    settings = {"method": method, "size": size, "overlap": overlap, "unit": unit,
                "page_aware": pages is not None}
    review_key = hashlib.sha256(json.dumps([fingerprint, settings, selected], sort_keys=True).encode()).hexdigest()
    with st.form("review_" + review_key):
        st.subheader("Human assessment")
        verdict = st.radio("Decision", ["Needs review", "Usable", "Needs changes"], horizontal=True)
        issues = st.multiselect("Observed issues", ["Broken word or sentence", "Missing context", "Mixed topics", "OCR/transcription error", "Too much repetition"])
        note = st.text_area("Evidence / suggested next change", placeholder="For example: keep the definition with its explanation; try 1000 characters.")
        if st.form_submit_button("Keep assessment for export"):
            st.session_state.setdefault("reviews", []).append({
                "timestamp": datetime.now(timezone.utc).isoformat(), "source": source_name,
                "source_sha256": fingerprint, "settings": settings,
                "chunk_number": selected + 1, "page": current["page"],
                "chunk_text": current["text"], "decision": verdict, "issues": issues, "note": note,
            })
            st.success("Assessment kept for this browser session. Download it below to keep it permanently.")
    reviews = st.session_state.get("reviews", [])
    st.download_button("Download human assessments", json.dumps(reviews, ensure_ascii=False, indent=2),
                       file_name="chunk_reviews.json", mime="application/json", disabled=not reviews)
    st.download_button("Download current chunks", json.dumps({"source": source_name, "source_sha256": fingerprint,
                       "settings": settings, "chunks": records}, ensure_ascii=False, indent=2),
                       file_name="reviewed_chunk_configuration.json", mime="application/json")
    st.caption("Notes do not automatically change source text or settings. Change controls manually and assess the new result. Downloads may contain source text; review before sharing.")


if __name__ == "__main__":
    main()
