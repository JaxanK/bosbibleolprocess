import streamlit as st
import re
from bs4 import BeautifulSoup

# Mapping of full book names to short forms.
# Longer / more specific names first so they match before shorter ones.
BOOK_ABBREVS = {
    # Old Testament
    "1 Samuel": "1 Sam",
    "2 Samuel": "2 Sam",
    "1 Kings": "1 Kgs",
    "2 Kings": "2 Kgs",
    "1 Chronicles": "1 Chron",
    "2 Chronicles": "2 Chron",
    "Song of Solomon": "Song",
    "Song of Songs": "Song",
    "Genesis": "Gen",
    "Exodus": "Ex",
    "Leviticus": "Lev",
    "Numbers": "Num",
    "Deuteronomy": "Deut",
    "Joshua": "Josh",
    "Judges": "Judg",
    "Ruth": "Ruth",
    "Ezra": "Ezra",
    "Nehemiah": "Neh",
    "Esther": "Esth",
    "Job": "Job",
    "Psalms": "Ps",
    "Psalm": "Ps",
    "Proverbs": "Prov",
    "Ecclesiastes": "Eccl",
    "Isaiah": "Isa",
    "Jeremiah": "Jer",
    "Lamentations": "Lam",
    "Ezekiel": "Eze",
    "Daniel": "Dan",
    "Hosea": "Hos",
    "Joel": "Joel",
    "Amos": "Amos",
    "Obadiah": "Obad",
    "Jonah": "Jonah",
    "Micah": "Mic",
    "Nahum": "Nah",
    "Habakkuk": "Hab",
    "Zephaniah": "Zeph",
    "Haggai": "Hag",
    "Zechariah": "Zech",
    "Malachi": "Mal",
    # New Testament
    "1 Corinthians": "1 Cor",
    "2 Corinthians": "2 Cor",
    "1 Thessalonians": "1 Thess",
    "2 Thessalonians": "2 Thess",
    "1 Timothy": "1 Tim",
    "2 Timothy": "2 Tim",
    "1 Peter": "1 Pet",
    "2 Peter": "2 Pet",
    "1 John": "1 John",
    "2 John": "2 John",
    "3 John": "3 John",
    "Matthew": "Matt",
    "Mark": "Mark",
    "Luke": "Luke",
    "John": "John",
    "Acts": "Acts",
    "Romans": "Rom",
    "Galatians": "Gal",
    "Ephesians": "Eph",
    "Philippians": "Phil",
    "Colossians": "Col",
    "Titus": "Titus",
    "Philemon": "Phlm",
    "Hebrews": "Heb",
    "James": "Jas",
    "Jude": "Jude",
    "Revelations": "Rev",
    "Revelation": "Rev",
}

def shorten_book_references(text: str) -> str:
    """
    Replace full book names with short forms only when they appear as verse references
    (i.e., book name followed by a chapter:verse number pattern).
    Leaves all other occurrences untouched.
    """
    # Build a single regex that matches any full book name followed by a verse reference.
    # Pattern: book name + optional whitespace + digits + colon + digits (with optional ranges, etc.)
    book_pattern = "|".join(re.escape(name) for name in BOOK_ABBREVS.keys())
    
    # Match book name followed by optional space(s) then a chapter:verse pattern.
    # Supports: 3:17, 3:17-18, 3:17-4:2, 3, etc. (at least a number after the book).
    verse_ref_pattern = re.compile(
        #rf"\b({book_pattern})\b(\s+)(\d+(?::\d+)?(?:-\d+(?::\d+)?)?(?:,\s*\d+(?::\d+)?)*)",
        #rf"\b({book_pattern})\b(\s+)(\d+:\d+(?:-\d+(?::\d+)?)?(?:,\s*\d+(?::\d+)?)*)",
        #rf"\b({book_pattern})\b(?=\s+\d+:\d+)",
        rf"\b({book_pattern})\b(?=[ \t]+\d+:\d+)",
        re.IGNORECASE
    )
    
    def replacer(match):
        full_name = match.group(1)
        for key, abbrev in BOOK_ABBREVS.items():
            if key.lower() == full_name.lower():
                return abbrev
        return full_name
    
    return verse_ref_pattern.sub(replacer, text)


def transform_bible_html_w_bookNames(raw_html: str) -> str:
    """
    Shortens Bible book names in verse references, then parses biblical HTML text,
    converting ordered lists to styled unordered verse lists, and prepending
    bold numbers to verse items while keeping all inner elements pristine.
    """
    # First, shorten book references in the raw text
    raw_html = shorten_book_references(raw_html)
    
    # Use html.parser which comes built-in with Python
    soup = BeautifulSoup(raw_html, "html.parser")
    
    # 1. Target all ordered lists to change them into verse-list groups
    for ol_tag in soup.find_all("ol"):
        # Detect if there's a custom start index, otherwise default to 1
        current_verse_num = int(ol_tag.get("start", 1))
        
        # Transform the <ol> container to <ul class="verse-list">
        ol_tag.name = "ul"
        ol_tag["class"] = "verse-list"
        
        # Clean up the 'start' attribute since it's no longer valid on a <ul>
        if "start" in ol_tag.attrs:
            del ol_tag["start"]
            
        # 2. Iterate through each list item inside this list
        for li_tag in ol_tag.find_all("li", recursive=False):
            # Transform the list item to <li class="verse">
            #li_tag["class"] = "verse"
            
            # Create a brand new <span> tag for our verse counter
            num_tag = soup.new_tag("span")
            num_tag["class"] = "vn"
            num_tag.string = f"{current_verse_num}"
            
            # Insert a space at the front of the <li> element (space will not be bolded)
            li_tag.insert(0, " ")

            # Safely insert the number tag at the absolute front of the <li> element
            li_tag.insert(0, num_tag)
            
            # Increment our counter for the next line
            current_verse_num += 1

    # Insert 2 spaces (like a tab) before the li elements so they are indented.
    for li_tag in soup.find_all("li"):
        li_tag.insert_before("  ")

    # Change all <i> to <em> 
    for i_tag in soup.find_all("i"):
            i_tag.name = "em"

    
            
    # Return the modified tree back as a clean string
    return str(soup)


def transform_bible_html(raw_html: str) -> str:
    """
    Parses biblical HTML text, converting ordered lists to styled unordered verse lists,
    and prepending bold numbers to verse items while keeping all inner elements pristine.
    """
    # Use html.parser which comes built-in with Python
    soup = BeautifulSoup(raw_html, "html.parser")
    
    # 1. Target all ordered lists to change them into verse-list groups
    for ol_tag in soup.find_all("ol"):
        # Detect if there's a custom start index, otherwise default to 1
        current_verse_num = int(ol_tag.get("start", 1))
        
        # Transform the <ol> container to <ul class="verse-list">
        ol_tag.name = "ul"
        ol_tag["class"] = "verse-list"
        
        # Clean up the 'start' attribute since it's no longer valid on a <ul>
        if "start" in ol_tag.attrs:
            del ol_tag["start"]
            
        # 2. Iterate through each list item inside this list
        for li_tag in ol_tag.find_all("li", recursive=False):
            # Transform the list item to <li class="verse">
            #li_tag["class"] = "verse"
            
            # Create a brand new <span> tag for our verse counter
            num_tag = soup.new_tag("span")
            num_tag["class"] = "vn"
            num_tag.string = f"{current_verse_num}"
            
            # Insert a space at the front of the <li> element (space will not be bolded)
            li_tag.insert(0, " ")

            # Safely insert the number tag at the absolute front of the <li> element
            li_tag.insert(0, num_tag)
            
            # Increment our counter for the next line
            current_verse_num += 1

    for li_tag in soup.find_all("li"):
            # Insert 2 spaces (like a tab) before the li elements so they are indented.
            li_tag.insert_before("  ")
            
    # Return the modified tree back as a clean string
    return str(soup)

# -- STREAMLIT UI LAYOUT --
st.set_page_config(page_title="Bible HTML Normalizer", layout="wide")

st.title("Scripture Format Normalizer")
st.write("Convert custom raw or ordered lists into semantic structured verse formats safely. Also shortens Bible book names in verse references (e.g. Matthew 3:17 → Matt 3:17).")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Input Raw HTML Text")
    user_input = st.text_area("Paste your source text block here:", height=450)

if user_input:
    # Run HTML parser function
    processed_output = transform_bible_html(user_input)
    processed_output2 = transform_bible_html_w_bookNames(user_input)
    
    with col2:
        st.subheader("Processed Output Text")
        st.text_area("Copy your modified text here:", value=processed_output, height=450)
        st.subheader("With Book Reference Shorten (Draft 1)")
        st.text_area("Copy your modified text here:", value=processed_output2, height=450)