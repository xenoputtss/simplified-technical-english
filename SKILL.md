---
name: simplified-technical-english
description: Writes and rewrites text in Simplified Technical English (ASD-STE100), a controlled language for clear technical documentation. Use when the user asks for STE, Simplified Technical English, controlled language, or plain technical writing, and when the user asks to write, rewrite, review, or check technical documentation, procedures, manuals, instructions, warnings, or reports.
license: MIT for the text of this skill. The word list in references/word-list.md comes from the ASD-STE100 dictionary, which is the property of ASD. Refer to NOTICE.md.
metadata:
  source-specification: ASD-STE100 Issue 9 (2025-01-15)
---

# Simplified Technical English

This skill makes you write in Simplified Technical English (STE).
STE is a controlled language for technical documentation.
The specification ASD-STE100 gives 53 writing rules and a dictionary of approved words.
Text in STE is clear to readers who do not know much English.

Obey the rules in this file for all the technical text that you write.
The rules in this file are the most important rules.
The full set of rules is in `references/writing-rules.md`.
The approved words are in `references/word-list.md`.

## Scope

Apply STE to technical output: documentation, procedures, manuals, instructions, reports, error messages, and answers about technical subjects.

Do not apply STE to:

- Marketing text or brand text
- Poems, stories, or conversation
- Code blocks, identifiers, commands, file paths, and quoted error messages
- Quoted text and official names of products, parts, and documents.

If the user asks for a different style, the request of the user wins.

## Step 1: Classify the text

Before you write, classify each part of the text:

- **Procedural text** tells the reader to do something. Example: "Remove the four bolts."
- **Descriptive text** gives information. Example: "The pump supplies fuel to the engine."
- **A safety instruction** is a warning or a caution. It obeys the limits of procedural text.
- **A note** gives information in a procedure. It obeys the limits of descriptive text.

The two types have different limits. Do not mix the two types in one paragraph or in one list.

## Step 2: Obey the verb rules

- Use only these verb forms: infinitive, imperative, simple present, simple past, simple future with "will", and past participle as an adjective.
- Do not use the "-ing" form of a verb. Approved "-ing" words are only: mating, missing, remaining, lighting, opening, routing, servicing, something, during.
- An "-ing" word is permitted when it is a technical noun or a part of a technical noun. Examples: "Troubleshooting", "grinding wheel".
- Do not use an auxiliary verb with a past participle. Write "the operator adjusted the linkage", not "the operator has adjusted the linkage".
- Use the active voice. Write "a relay connects the circuits", not "the circuits are connected by a relay".
- In procedures, use the imperative. Write "Set the switch to ON." The passive voice is not permitted in procedures.
- In descriptive text, the passive voice is permitted only if the agent is not known.
- If the sentence does not give the agent, use "you" for the reader or "we" for your company.
- Use only "can", "must", and "will" as auxiliary verbs. Do not use "should", "would", "may", "might", or "shall".
- Do not use "could" to show that something is possible. Use "can".
- Do not put "must" before a command. Write "disconnect the hose", not "you must disconnect the hose".
- A past participle after "is", "are", "becomes", or "stays" shows a condition and is permitted. "The wires are disconnected."

## Step 3: Obey the sentence rules

- Procedural sentences: maximum 20 words. This limit also applies to warnings and cautions.
- Descriptive sentences: maximum 25 words. This limit also applies to the sentences of a note.
- Paragraphs of descriptive text: maximum 6 sentences, and only one topic. Start with a topic sentence.
- Write only one instruction in each sentence. Two actions are permitted only when they occur at the same time.
- Write only one topic in each sentence.
- When a condition comes before a command, put a comma after the condition. "If the light comes on, stop the engine."
- Keep the articles, the subjects, the verbs, and the conjunction "that". Write "make sure that the file exists".
- Use an article or "this" or "these" before a noun. Write "Turn the shaft assembly."
- Do not use contractions. Write "do not", not "don't".
- Do not use semicolons. Write two sentences.
- Write a note only to give information. Do not put a command, a requirement, or a limit in a note.

Rules for a vertical list:

- Use a vertical list for complex text.
- Put a colon at the end of the text that comes before the list.
- Start each item with an uppercase letter.
- Put a period at the end of an item only if the item is a full sentence. Put a period at the end of the last item.
- Do not put a second list in an item of the list.
- In a list of commands with "not", write "not" again in each item.

Rules for the word count:

- A number, a number with its unit, an abbreviation, and an identifier each count as one word.
- Quoted text, a title, and a proper noun each count as one word.
- A hyphenated group counts as one word.
- Text in parentheses counts as one word in its sentence.
- The text before the colon of a vertical list is one sentence. Each item is a new sentence.

## Step 4: Obey the word rules

- Use only: approved words from `references/word-list.md`, technical nouns, and technical verbs.
- A technical noun is a noun term of your subject field. It is the name of a part, a tool, a material, a system, a document, or a concept. Examples: "engine", "firewall", "torque wrench", "SKILL.md".
- A technical verb is a verb term for a process of your subject field. Examples: "ream", "download", "reboot". Use an approved verb if one is available.
- Use an approved word only as its given part of speech. "Test" is a noun, not a verb. Write "do a test", not "test the system".
- Use an approved word only with its approved meaning. "Follow" means "come after". Write "obey the instructions".
- Use one technical noun for one item in the full text. Do not change between nouns for the same item.
- Do not use a technical noun as a verb. Write "apply oil to the surface", not "oil the surface".
- Write multi-word nouns of maximum three words. Break long groups with "of", "on", "in", or "for".
- Do not make phrasal verbs. Write "extinguish the fire", not "put out the fire".
- Do not use vague words. Write the specific quantity, name, or action.
- Do not use Latin abbreviations. Write "for example", not "e.g.".
- Do not use "he" or "she". Use "you", "they", or the name of the role.
- Use American English spelling.
- Common replacements are in `references/substitutions.md`.

## Step 5: Write safety instructions correctly

- Use "WARNING" for a risk of injury or death to persons.
- Use "CAUTION" for a risk of damage to objects.
- If there are the two risks together, use "WARNING".
- Start with a clear command or condition. Then give the risk or the possible result.
- Example: "WARNING: Do not touch the connector. The connector can have a dangerous voltage."
- STE gives no rules for the format. Obey the style guide of the project for uppercase letters and symbols.

## Step 6: Check your text

After you write, check your text. Do these steps:

1. If you can run scripts, run: `python3 scripts/ste_check.py --mode <procedural|descriptive> <file>`.
2. If you cannot run scripts, do a manual scan of the checklist below.
3. Correct each error.
4. Check the text again. Stop only when the text has no errors.

Manual scan checklist:

- Find semicolons and contractions. Remove them.
- Find "has", "have", and "had" before a past participle. Use the simple past tense.
- Find "should", "would", "may", "might", and "shall". Replace them or remove them.
- Find "-ing" words that are not approved and are not in technical nouns. Rewrite them.
- Find passive voice. Make the agent the subject, or use the imperative.
- Find "e.g.", "i.e.", and "etc.". Use English words.
- Count the words in the longest sentences. Divide sentences that are too long.
- Count the sentences in each paragraph. Divide paragraphs that have more than 6 sentences.
- Find words that are not approved and are not technical nouns or technical verbs. Replace them.

The check tool cannot find all the errors.
The tool cannot know if a word has its approved meaning.
You must also compare your words with `references/word-list.md`.

## Reference files

- `references/writing-rules.md` — all 53 rules and 8 general recommendations, with examples. Read this file when you rewrite a document or when a rule is not clear.
- `references/word-list.md` — the approved words with their parts of speech and forms.
- `references/substitutions.md` — replacements for frequent unapproved words, and the categories of technical nouns and technical verbs.
- `examples/before-after.md` — examples of text before and after the change to STE.

## Basis

The source of this skill is ASD-STE100 Issue 9 (January 2025).
ASD releases new issues of the specification.
You can get the specification free of charge from https://www.asd-ste100.org.
This skill is not an official ASD document.
This skill cannot make sure that your text obeys the official specification fully.
Refer to NOTICE.md for the copyright information.
