import re
from io import BytesIO

import pandas as pd
import streamlit as st

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="AEM Launch URL Converter",
    page_icon="🚀",
    layout="wide"
)

# =====================================================
# STYLING
# =====================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.hero {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    padding: 1.75rem;
    border-radius: 18px;
    color: white;
    margin-bottom: 1rem;
}

.hero h1 {
    margin: 0;
    font-size: 2.2rem;
}

.hero p {
    margin-top: 0.5rem;
    opacity: 0.9;
}

.stTextArea textarea {
    font-family: Consolas, monospace;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# CONSTANTS
# =====================================================

PREFIX = "https://author-prod-use1.aemprod.thermofisher.net/editor.html"

# =====================================================
# SESSION STATE
# =====================================================

if "results" not in st.session_state:
    st.session_state.results = None

if "input_text" not in st.session_state:
    st.session_state.input_text = ""

# =====================================================
# FUNCTIONS
# =====================================================

def build_urls(path):

    path = path.strip()

    if not path:
        return "", ""

    if path.endswith(".html"):
        path = path[:-5]

    full_url = f"{PREFIX}{path}.html"

    if "launch_copy" in path:

        first_content = path.find("/content")
        second_content = path.find("/content", first_content + 1)

        if second_content != -1:
            content_path = path[second_content:]
            content_url = f"{PREFIX}{content_path}.html"
        else:
            content_url = full_url

    else:
        content_url = full_url

    return full_url, content_url


def parse_input(text):

    rows = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        match = re.search(r'(/content/\S+)', line)

        if not match:
            continue

        path = match.group(1)
        title = line[:match.start()].strip()

        full_url, content_url = build_urls(path)

        rows.append({
            "Title": title,
            "Full Launch URL": full_url,
            "Content URL": content_url
        })

    return pd.DataFrame(rows)


def to_excel(df):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(
            writer,
            sheet_name="URLs",
            index=False
        )

    output.seek(0)

    return output

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>🚀 AEM Launch URL Converter</h1>
    <p>
        Paste rows directly from Adobe Experience Manager and generate clickable URLs.
    </p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# INPUT
# =====================================================

text = st.text_area(
    "Paste rows from AEM",
    height=300,
    key="input_text",
    placeholder="Paste rows copied directly from AEM..."
)

# =====================================================
# BUTTONS
# =====================================================

col1, col2 = st.columns([4, 1])

with col1:
    generate_clicked = st.button(
        "🚀 Generate URLs",
        use_container_width=True,
        type="primary"
    )

with col2:
    reset_clicked = st.button(
        "🔄 Reset",
        use_container_width=True
    )

# =====================================================
# RESET
# =====================================================

if reset_clicked:

    st.session_state.clear()

    st.markdown(
        """
        <script>
            window.location.reload();
        </script>
        """,
        unsafe_allow_html=True
    )

    st.rerun()

# =====================================================
# GENERATE
# =====================================================

if generate_clicked:

    if not text.strip():
        st.warning("Please paste data from AEM first.")
        st.stop()

    with st.spinner("Generating URLs..."):

        df = parse_input(text)

        if df.empty:
            st.error("No valid AEM rows detected.")
        else:
            st.session_state.results = df

# =====================================================
# RESULTS
# =====================================================

if st.session_state.results is not None:

    df = st.session_state.results

    launch_count = (
        df["Full Launch URL"]
        .str.contains("launch_copy", case=False, na=False)
        .sum()
    )

    regular_count = len(df) - launch_count

    c1, c2, c3 = st.columns(3)

    c1.metric("Rows Processed", len(df))
    c2.metric("Launch Pages", int(launch_count))
    c3.metric("Regular Pages", int(regular_count))

    st.divider()

    st.subheader("🔗 Generated Links")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=min(max(len(df) * 42 + 80, 350), 900),
        column_config={
            "Title": st.column_config.TextColumn(
                "Title",
                width="medium"
            ),
            "Full Launch URL": st.column_config.LinkColumn(
                "Full Launch URL",
                width="large"
            ),
            "Content URL": st.column_config.LinkColumn(
                "Content URL",
                width="large"
            )
        }
    )

    st.divider()

    excel_data = to_excel(df)

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📊 Download Excel",
            data=excel_data,
            file_name="aem_launch_urls.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    with col2:
        st.download_button(
            "📄 Download CSV",
            data=csv_data,
            file_name="aem_launch_urls.csv",
            mime="text/csv",
            use_container_width=True
        )
