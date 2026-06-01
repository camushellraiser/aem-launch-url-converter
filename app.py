import pandas as pd
import streamlit as st
from io import BytesIO

st.set_page_config(page_title="AEM Launch URL Converter", page_icon="🚀", layout="wide")

st.markdown("""
<style>
.hero {
    padding: 1.5rem;
    border-radius: 18px;
    background: linear-gradient(135deg,#0f172a,#1e293b);
    color: white;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

PREFIX = "https://author-prod-use1.aemprod.thermofisher.net/editor.html"

def build_urls(path):
    path = path.strip()
    if path.endswith(".html"):
        path = path[:-5]

    full_url = f"{PREFIX}{path}.html"

    if "launch_copy" in path:
        first = path.find("/content")
        second = path.find("/content", first + 1)
        if second != -1:
            content_url = f"{PREFIX}{path[second:]}.html"
        else:
            content_url = full_url
    else:
        content_url = full_url

    return full_url, content_url

def parse_input(text):
    rows = []
    for line in text.splitlines():
        cols = line.split("\\t")
        if len(cols) < 2:
            continue
        title = cols[0].strip()
        path = cols[1].strip()
        full_url, content_url = build_urls(path)
        rows.append({
            "Title": title,
            "Path": path,
            "Full Launch URL": full_url,
            "Content URL": content_url
        })
    return pd.DataFrame(rows)

def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    output.seek(0)
    return output

st.markdown('<div class="hero"><h1>🚀 AEM Launch URL Converter</h1></div>', unsafe_allow_html=True)

text = st.text_area("Paste rows here", height=250)

if st.button("Generate URLs"):
    df = parse_input(text)

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Excel",
            data=to_excel(df),
            file_name="aem_launch_urls.xlsx"
        )
