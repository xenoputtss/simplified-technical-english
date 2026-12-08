#!/usr/bin/env python3
"""ste_check.py - a check tool for ASD-STE100 Simplified Technical English.

This tool finds violations of the STE writing rules in text or Markdown.
The rule numbers agree with ASD-STE100 Issue 9 (2025).
It uses only the Python standard library.

Usage:
    python3 ste_check.py [--mode procedural|descriptive|mixed] FILE...
    cat draft.txt | python3 ste_check.py --mode procedural

The tool ignores code blocks, inline code, URLs, and YAML frontmatter.
Exit code 0 = no errors. Exit code 1 = one or more errors.
"""

import argparse
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- constants

# Rule 3.5: the only approved "-ing" words in the STE dictionary.
ING_APPROVED = {
    "mating", "missing", "remaining",          # adjectives
    "lighting", "opening", "routing", "servicing",  # nouns
    "something",                               # pronoun
    "during",                                  # preposition
}

# Words that end in "ing" where "ing" is not a verb suffix.
ING_NOT_SUFFIX = {
    "ring", "spring", "string", "king", "thing", "wing", "sing",
    "bring", "sting", "swing", "nothing", "anything", "everything",
    "something", "bearing", "ceiling", "morning", "evening",
}

# Rule 3.2 and the dictionary: approved auxiliary verbs are CAN, MUST, WILL.
BANNED_MODALS = {"should", "would", "may", "might", "shall", "ought"}

# GR-3 and GR-7: pronouns that are not in the dictionary.
GENDER_PRONOUNS = {"he", "she", "him", "her", "his", "hers", "himself", "herself"}

# GR-6: Latin abbreviations.
LATIN_ABBREVIATION = re.compile(r"\b(?:e\.g\.|i\.e\.|etc\.|et al\.|viz\.|cf\.)", re.IGNORECASE)

# The dictionary gives no forms for these approved verbs.
# Its examples use the regular forms.
VERBS_WITH_REGULAR_FORMS = {"activate", "deactivate"}

CONTRACTION = re.compile(
    r"\b\w+n['’]t\b|\b\w+['’](?:re|ll|ve|m)\b|"
    r"\b(?:it|that|there|what|let|who|here|he|she)['’]s\b",
    re.IGNORECASE,
)

HAVE_PARTICIPLE = re.compile(
    r"\b(?:has|have|had)\s+(?:been|\w+ed|done|made|gone|put|set|cut|kept|held|"
    r"taken|given|found|left|lost|meant|sent|shown|told|built|become|begun|"
    r"broken|brought|come|fallen|felt|got|gotten|grown|known|read|run|seen|"
    r"spoken|thrown|worn|written)\b",
    re.IGNORECASE,
)

COMPLEX_PASSIVE = re.compile(
    r"\b(?:can|will|must|could|would|should|may|might|shall)\s+"
    r"(?:not\s+)?be\s+\w+(?:ed|en)\b|"
    r"\b(?:is|are|was|were)\s+to\s+be\s+\w+(?:ed|en)\b",
    re.IGNORECASE,
)

PASSIVE_BY = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+\s+)?\w+(?:ed|en)\s+by\b",
    re.IGNORECASE,
)

BE_ING = re.compile(
    r"\b(?:is|are|was|were|be|been|am)\s+\w+ing\b", re.IGNORECASE
)

# Rule 5.3: do not put "must" before a command.
YOU_MUST = re.compile(r"\byou\s+must\b", re.IGNORECASE)

SENT_SPLIT = re.compile(r"(?<=[.!?:])\s+")
WORDISH = re.compile(r"[A-Za-z0-9'&/’°Ω%-]+")

# Rule 8.6: a number together with its unit of measurement counts as one word.
UNIT = (
    r"(?:°\s?[CF]|degrees?(?:\s+(?:Celsius|Fahrenheit))?|%|percent|"
    r"[kmµnMG]?(?:m|g|l|L|V|A|W|Hz|Pa|N|J|s|Ω)|[cd]m|mm|km|kg|mg|ml|mL|"
    r"in\.|ft|lb|lbs|psi|bar|rpm|Nm|ohms?|volts?|amperes?|amps?|watts?|"
    r"hertz|meters?|liters?|grams?|kilograms?|inch(?:es)?|feet|foot|"
    r"pounds?|seconds?|minutes?|hours?|days?|weeks?|months?|years?|"
    r"min|h|ms|a\.m\.|p\.m\.)"
)
NUMBER_UNIT = re.compile(r"\b\d+(?:[.,]\d+)*\s?" + UNIT + r"(?![A-Za-z])")

# Rule 8.6: a proper noun or a title of two or more words counts as one word.
PROPER_NOUN = re.compile(
    r"(?<![.!?:]\s)(?<!^)\b[A-Z][a-z][A-Za-z0-9'’-]*"
    r"(?:\s+(?:of|and|the|for|de)\s+[A-Z][a-z][A-Za-z0-9'’-]*|\s+[A-Z][a-z][A-Za-z0-9'’-]*)+"
)

# Words that end in "ed" or "en" but are not past participles.
NOT_PARTICIPLE = {
    "red", "need", "speed", "feed", "seed", "bed", "hundred", "left",
    "open", "green", "even", "seven", "ten", "eleven", "screen", "oxygen",
    "nitrogen", "hydrogen", "kitchen", "garden", "sudden", "wooden", "golden",
}

SAFETY_START = re.compile(r"^\s*(?:\*\*)?(?:WARNING|CAUTION|DANGER)\b", re.IGNORECASE)

LIMITS = {"procedural": 20, "descriptive": 25, "mixed": 25}
NOTE_START = re.compile(r"^\s*(?:\*\*)?NOTE\b", re.IGNORECASE)


# ---------------------------------------------------------------- helpers

def strip_markdown(text):
    """Remove parts of the text that the STE rules do not control."""
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)   # frontmatter
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)          # code blocks
    text = re.sub(r"`[^`\n]+`", " CODE ", text)                      # inline code
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)             # links
    text = re.sub(r"https?://\S+", " URL ", text)                    # bare URLs
    text = re.sub(r"^>.*$", " ", text, flags=re.MULTILINE)           # block quotes
    # quoted text counts as one word and is not controlled (rule 8.6)
    text = re.sub(r"\"[^\"\n]*\"|“[^”\n]*”", " QUOTED ", text)
    return text


def count_words(sentence):
    """Count words with the STE conventions of section 8.

    A number, a number with its unit, an identifier, a proper noun,
    a hyphenated group, and text in parentheses each count as one word.
    """
    s = re.sub(r"\([^)]*\)", " PAREN ", sentence)   # rule 8.5
    s = re.sub(r"\*\*|\*|__|_|#+", " ", s)          # markdown marks
    s = NUMBER_UNIT.sub(" NUMBER ", s)              # rule 8.6
    s = PROPER_NOUN.sub(" NAME ", s)                # rule 8.6
    tokens = WORDISH.findall(s)                     # hyphenated group = 1 (rule 8.7)
    return len(tokens)


def iter_sentences(block):
    """Divide a text block into sentences."""
    for part in SENT_SPLIT.split(block):
        part = part.strip()
        if part and WORDISH.search(part):
            yield part


def load_word_list(path):
    """Read word-list.md and return the set of approved word forms."""
    approved = set()
    line_re = re.compile(
        r"^([A-Z][A-Z' .-]*[A-Z]|[A-Z])\s+\((\w+(?:, \w+)*)\)(?:\s+\[(.*)\])?\s*$"
    )
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = line_re.match(line)
        if not m:
            continue
        head, pos, forms = m.groups()
        for w in re.findall(r"[A-Z'-]+", head):
            approved.add(w.lower())
        if forms:
            for f in forms.split(","):
                for w in f.strip().split():
                    approved.add(w.lower())
        word = head.lower()
        # plurals of nouns (the plural of a countable noun is approved)
        if pos == "n":
            approved.add(word + "s")
            if word.endswith(("s", "x", "ch", "sh")):
                approved.add(word + "es")
            if word.endswith("y") and word[-2:-1] not in "aeiou":
                approved.add(word[:-1] + "ies")
        if pos == "v" and word in VERBS_WITH_REGULAR_FORMS:
            approved.add(word + "s")
            approved.add(word + ("d" if word.endswith("e") else "ed"))
    return approved


# ---------------------------------------------------------------- checks

class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.unknown = {}

    def error(self, loc, rule, msg):
        self.errors.append((loc, rule, msg))

    def warn(self, loc, rule, msg):
        self.warnings.append((loc, rule, msg))


def check_length(sent, mode, report, loc, head):
    n = count_words(sent)
    if n > 25:
        report.error(loc, "5.1/6.3", f"sentence has {n} words (max {LIMITS[mode]}): \"{head}\"")
    elif n > 20:
        if mode == "procedural":
            report.error(loc, "5.1", f"sentence has {n} words (max 20): \"{head}\"")
        elif mode == "mixed":
            report.warn(loc, "5.1", f"sentence has {n} words (max 20 if procedural): \"{head}\"")


def last_word(match):
    """Return the last word of a regex match, in lowercase."""
    return match.group(0).split()[-1].lower()


def check_sentence(sent, mode, report, loc, safety=False):
    head = sent if len(sent) <= 60 else sent[:57] + "..."
    check_length(sent, mode, report, loc, head)

    # rule 8.5: text in parentheses also counts as a different sentence
    for inner in re.findall(r"\(([^)]*)\)", sent):
        if count_words(inner) > LIMITS[mode]:
            report.error(loc, "8.5", f"text in parentheses has more than {LIMITS[mode]} words: \"({inner[:50]}...\"")

    if ";" in sent:
        report.error(loc, "8.1", f"semicolon found: \"{head}\". Write two sentences.")

    m = CONTRACTION.search(sent)
    if m:
        report.error(loc, "4.2", f"contraction \"{m.group(0)}\": write the full words.")

    m = HAVE_PARTICIPLE.search(sent)
    if m and last_word(m) not in NOT_PARTICIPLE:
        report.error(loc, "3.4", f"auxiliary verb construction \"{m.group(0)}\": use the simple past tense.")

    m = COMPLEX_PASSIVE.search(sent)
    if m and last_word(m) not in NOT_PARTICIPLE:
        report.error(loc, "3.4", f"complex passive \"{m.group(0)}\": make the sentence active.")

    m = PASSIVE_BY.search(sent)
    if m:
        report.error(loc, "3.6", f"passive voice \"{m.group(0)}\": make the agent the subject.")

    m = BE_ING.search(sent)
    if m:
        tail = m.group(0).split()[-1].lower()
        if tail not in ING_APPROVED:
            report.error(loc, "3.5", f"progressive form \"{m.group(0)}\": use a simple tense.")

    m = LATIN_ABBREVIATION.search(sent)
    if m:
        report.warn(loc, "GR-6", f"Latin abbreviation \"{m.group(0)}\": use English words, for example \"for example\".")

    if mode == "procedural" and YOU_MUST.search(sent) and not safety:
        report.warn(loc, "5.3", "\"you must\": use the imperative, unless the instruction is important for safety.")

    for word in re.findall(r"[A-Za-z-]+", sent):
        lw = word.lower()
        if lw in BANNED_MODALS:
            report.error(
                loc, "3.2",
                f"\"{word}\" is not approved. Use \"must\" (requirement), \"can\" "
                f"(possibility), \"will\" (future), or remove it.",
            )
        elif lw == "could":
            report.warn(loc, "3.2", "\"could\" is only the past tense of \"can\". Do not use it to show possibility.")
        elif lw in GENDER_PRONOUNS and not word.isupper():
            report.warn(loc, "GR-7", f"\"{word}\" is not an approved pronoun. Use neutral words.")
        elif lw.endswith("ing") and len(lw) > 4 and not word.isupper():
            if lw not in ING_APPROVED and lw not in ING_NOT_SUFFIX:
                report.warn(
                    loc, "3.5",
                    f"\"{word}\": an \"-ing\" form is permitted only in a technical noun.",
                )


def check_vocab(text, report, approved):
    for word in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", text):
        if word.isupper() or any(c.isupper() for c in word[1:]):
            continue  # acronym, identifier, or quoted text
        lw = word.lower()
        if lw in approved or lw in ING_APPROVED or len(lw) <= 1:
            continue
        if all(p in approved for p in lw.split("-") if p):
            continue
        report.unknown[lw] = report.unknown.get(lw, 0) + 1


def check_paragraph(par, mode, report, loc, approved):
    # rule 5.5: a note obeys the rules for descriptive text (max 25 words)
    if NOTE_START.match(par) and mode == "procedural":
        mode = "descriptive"
    safety = bool(SAFETY_START.match(par))
    sents = list(iter_sentences(par))
    if len(sents) > 6:
        report.error(loc, "6.6", f"paragraph has {len(sents)} sentences (max 6).")
    for s in sents:
        check_sentence(s, mode, report, loc, safety)
    if approved:
        check_vocab(par, report, approved)


def check_text(text, mode, report, name, approved):
    text = strip_markdown(text)
    paragraphs = re.split(r"\n\s*\n", text)
    for i, par in enumerate(paragraphs):
        par = par.strip()
        if not par or not WORDISH.search(par):
            continue
        # a heading or a table row is a title or quoted text (rule 8.6)
        if par.startswith("#") or par.startswith("|"):
            continue
        lines = par.splitlines()
        bullet = re.compile(r"\s*(?:[-*+]|\d+\.)\s")
        items = [l for l in lines if bullet.match(l)]
        prose = [l for l in lines if not bullet.match(l)]
        # a list item counts as its own sentence (rule 8.4)
        for l in items:
            item = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", l)
            for s in iter_sentences(item):
                check_sentence(s, mode, report, f"{name}:list")
            if approved:
                check_vocab(item, report, approved)
        if prose:
            check_paragraph("\n".join(prose), mode, report, f"{name}:par{i + 1}", approved)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Check text against the STE writing rules.")
    ap.add_argument("files", nargs="*", help="files to check (default: stdin)")
    ap.add_argument("--mode", choices=["procedural", "descriptive", "mixed"],
                    default="mixed", help="text type (default: mixed)")
    ap.add_argument("--word-list", default=None,
                    help="path to word-list.md (default: ../references/word-list.md)")
    ap.add_argument("--no-vocab", action="store_true",
                    help="do not check words against the approved word list")
    args = ap.parse_args()

    approved = None
    if not args.no_vocab:
        wl = args.word_list
        if wl is None:
            default = Path(__file__).resolve().parent.parent / "references" / "word-list.md"
            wl = default if default.exists() else None
        if wl:
            approved = load_word_list(wl)

    report = Report()
    if args.files:
        for f in args.files:
            check_text(Path(f).read_text(encoding="utf-8"), args.mode, report, f, approved)
    else:
        check_text(sys.stdin.read(), args.mode, report, "stdin", approved)

    for loc, rule, msg in report.errors:
        print(f"ERROR   {loc} [rule {rule}] {msg}")
    for loc, rule, msg in report.warnings:
        print(f"WARNING {loc} [rule {rule}] {msg}")
    if report.unknown:
        words = sorted(report.unknown, key=report.unknown.get, reverse=True)
        print(f"\nCHECK   {len(words)} words are not in the approved word list.")
        print("        Each must be an approved technical noun or technical verb:")
        for chunk in [words[i:i + 10] for i in range(0, len(words), 10)]:
            print("        " + ", ".join(chunk))

    print(f"\nResult: {len(report.errors)} errors, {len(report.warnings)} warnings.")
    if not report.errors:
        print("The text obeys the STE structural rules that this tool can check.")
        print("This tool cannot make sure that each word has its approved meaning.")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
