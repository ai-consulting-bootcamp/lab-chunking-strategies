# Chunking Strategies — Lab Evidence

## Implementation and evidence

- [Notebook](chunking_strategies.ipynb)
- [Comparison table](outputs/chunk_comparison.csv)
- [Chunk-size chart](outputs/chunk_sizes.png)
- [PDF text extracted using OCR](outputs/pdf_ocr.txt)
- [PDF text with page numbers](outputs/pdf_pages.json)
- [Podcast transcript](outputs/podcast_transcript.txt)
- [Page-aware PDF chunks](outputs/pdf_chunks_pagewise.json)
- [Improved podcast chunks](outputs/podcast_chunks_improved.json)

## Inputs and preparation

The sources were Trustworthy_AI_Framework.pdf and
The_Blueprint_For_Trustworthy_AI.m4a.

The 15-page PDF had no text extractable by pypdf. Local Tesseract
OCR produced 7,772 characters.

The podcast exceeded the transcription upload limit. It was split
at a detected silence around 457.24 seconds. Both segments were
transcribed and combined in their original order, producing
16,466 characters. Audio segmentation was preparation, not the
text-chunking strategy being evaluated.

## Initial results

| Source | Fixed: 500 characters | Recursive: 500 characters | Token: 500 tokens |
|--------|----------------------:|--------------------------:|------------------:|
| PDF | 18 | 19 | 4 |
| Podcast | 37 | 38 | 8 |

All three used a requested overlap of 50 in their respective units.
Actual recursive overlap can be smaller.

The fixed baseline was implemented with a custom Python function.
Recursive and token splitting used LangChain text splitters.

These counts describe chunk size and quantity, not retrieval quality.
The token configuration produced much larger text blocks, so this
was not a comparison at equivalent text sizes.

## Boundary inspection and improvements

Fixed-size chunks split words and sentences. Token-based chunks
also interrupted explanations.

The initial recursive configuration placed sentence punctuation at
the beginning of subsequent chunks. A revised configuration split
after sentence-ending punctuation. The three inspected podcast
boundaries then ended and began at complete sentences.

For the PDF, splitting each page separately produced 25 chunks and
preserved page references.

## Recommendations

### Podcast

Use the improved recursive configuration as a starting point.
It produced cleaner sentence boundaries in the inspected examples.

The tested 500-character size and 50-character requested overlap
are starting settings, not a proven optimum. Sentence boundaries
do not necessarily correspond to topic or speaker boundaries.

### PDF

Preserve page metadata and split within pages. Improve OCR reading
order before relying on the text for question answering.

Page-aware chunking preserves slide boundaries but does not repair
text that OCR has read across multiple columns.

## Failures and limitations

- OCR sometimes recognised "AI" as "Al" and mixed text from columns.
- Transcription can contain errors; the segment join was not fully
  checked against the audio.
- Only a small sample of chunk boundaries was manually inspected.
- No embedding-based retrieval or answer-quality evaluation was run.
- The full requested size and overlap parameter sweep was not completed.
- The fixed baseline used a custom function rather than the requested
  CharacterTextSplitter.
- Semantic chunking was not attempted; it was optional.

## Conclusion

Boundary inspection supported improving recursive sentence splitting
for the podcast and preserving page boundaries for the PDF.
The size chart alone cannot establish which strategy is best.
The recommendations remain provisional pending broader testing.