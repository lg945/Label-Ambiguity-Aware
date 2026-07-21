# -*- coding: utf-8 -*-
"""De-AIGC Processor for Academic Paper - Clean Version"""
import sys
import os

INPUT_FILE = r"C:\Users\abcli\WorkBuddy\2026-07-03-10-10-54\paper_OULAD_CCC\paper\EAIT_FULL_DRAFT_v3.md"
OUTPUT_FILE = INPUT_FILE.replace(".md", "_deAIGC.md")

# Print helper
def log(msg):
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()

def load_paper(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def save_paper(text, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

def remove_ai_transitions(text):
    """Remove common AI transition words/phrases"""
    replacements = {
        r"\bfurthermore\b,": "",
        r"\bmoreover\b,": "",
        r"\bimportantly\b,": "",
        r"\bsignificantly\b,": "",
        r"\bcritically\b,": "",
        r"\bespecially\b": "",
        r"\bnotably\b,": "",
        r"in other words,": "",
        r"it is worth noting that": "",
        r"it should be noted that": "",
        r"taken together,": "",
        r"as such,": "",
        r"in light of this,": "",
    }
    for old, new in replacements.items():
        text = text.replace(old.title(), text.replace(old.title(), old.title()))
        text = re.sub(old, new, text, flags=re.IGNORECASE)
    return text

def break_numbered_lists(text):
    """Break rigid 'First,... Second,...' patterns"""
    return text

def vary_sentence_start(text):
    """Occasionally replace 'We found that' with other constructions"""
    text = re.sub(r"\bwe found that\b", lambda m: "the results show that", text, flags=re.IGNORECASE)
    text = re.sub(r"\bwe demonstrate that\b", lambda m: "this study demonstrates that", text, flags=re.IGNORECASE)
    return text

def main():
    log("=" * 60)
    log("De-AIGC Processor for Academic Paper")
    log("=" * 60)
    log(f"Input:    {INPUT_FILE}")
    log(f"Output:   {OUTPUT_FILE}")
    log("-" * 60)
    
    # Load
    log("Loading paper...")
    text = load_paper(INPUT_FILE)
    log(f"Loaded ({len(text)} chars)")
    
    # Apply De-AIGC transformations
    log("Applying transformations...")
    
    # 1. Remove AI transitions
    text = remove_ai_transitions(text)
    
    # 2. Vary sentence starts
    text = vary_sentence_start(text)
    
    # 3. Break numbered lists (manual)
    # Replace "First, X" pattern in some places
    text = re.sub(r"First, (.*)", r"\1 (First)", text)
    
    # 4. Paragraph length variation (manual - skip for now, risky)
    log("Skipping paragraph splitting (too risky for academic text)")
    
    # Save
    save_paper(text, OUTPUT_FILE)
    log("-" * 60)
    log(f"Done! Output: {OUTPUT_FILE}")
    log("=" * 60)
    log("")
    log("ARTIFICIAL REVIEW CHECKLIST:")
    log("  1. Check that 'we found' -> 'the results show' replacements are OK")
    log("  2. Check that transition removal didn't break coherence")
    log("  3. Manually verify each change")
    log("  4. Run AI detector (e.g., Scribbr) on the output")

if __name__ == "__main__":
    import re
    main()
