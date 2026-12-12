# Chunking Strategies Lab Proof

## 1. Official dataset and environment

- **Podcast:** `data/The_Blueprint_For_Trustworthy_AI.m4a`
- **Primary PDF:** `data/ai_hleg_ethics_guidelines_for_trustworthy_ai-en_87F84A41-A6E8-F38C-BFF661481B40077B_60419.pdf`
- **Additional supplied PDFs:** `data/Trustworthy_AI_Framework.pdf` and the French trustworthy-AI ethics-guideline document in `data/`
- **Transcript:** generated once from the official audio and saved as `data/podcast_transcript.txt`
- **Tools:** Python, PyPDF2, LangChain text splitters, tiktoken, OpenAI Whisper transcription, and matplotlib

The notebook automatically creates a compressed temporary audio copy before transcription because the original audio is larger than typical upload limits. The temporary copy is deleted after the transcript is saved. The 15-page `Trustworthy_AI_Framework.pdf` is image-only and therefore requires OCR before text chunking; it is documented as a supplementary source rather than silently analyzed as empty text.

## Reviewer entry point and supporting files

- **Workflow/code export:** [`chunking_strategies.ipynb`](chunking_strategies.ipynb)
- **Primary input PDF:** [English ethics-guidelines PDF](data/ai_hleg_ethics_guidelines_for_trustworthy_ai-en_87F84A41-A6E8-F38C-BFF661481B40077B_60419.pdf)
- **Podcast input:** [official audio](data/The_Blueprint_For_Trustworthy_AI.m4a)
- **Generated transcript:** [`podcast_transcript.txt`](data/podcast_transcript.txt)
- **Final evidence chart:** [`chunking_comparison_official.png`](chunking_comparison_official.png)

## Reproducible run, evidence, and final output

**Input:** Run the notebook from the project root with the official audio and primary PDF paths above. The data-loading cell produced a 16,437-character podcast transcript and 158,118 characters of extracted PDF text.

**Evidence produced:** The fixed-size experiments tested 500, 1000, and 2000 characters with 0, 50, and 100-character overlaps. The final comparison table and chart report chunk counts, average/max character lengths, average token lengths, and sentence-boundary rates for the podcast and PDF.

**Final output:** Recursive character chunking is recommended as the default for both sources, with approximately 1000-character chunks and 200 characters of overlap. Token-based chunking should be used as a context-window safety check.

**Failure or limitation:** The first transcription attempt failed because the Jupyter kernel could not find `ffmpeg` on its PATH; the workflow was updated to locate the installed binary explicitly. The semantic Hugging Face extension was left optional because model downloads can fail or exceed request limits. The image-only framework PDF requires OCR before it can be analyzed as text.

## 2. Implemented strategies

The notebook tests:

1. Fixed-size character chunking with sizes of 500, 1000, and 2000 characters and multiple overlap values.
2. Recursive character chunking using paragraph, line, sentence, word, and character boundaries.
3. Token-based chunking using `cl100k_base` with 500- and 1000-token targets.
4. Optional semantic chunking is documented but disabled because it requires downloading a Hugging Face model and is not required by the lab.

## 3. Quantitative evaluation

The final notebook cells compare both official sources using a common set of configurations and report:

- number of chunks;
- average and maximum character length;
- average token length;
- sentence-boundary preservation rate; and
- estimated mid-sentence boundary rate.

The notebook also saves an official comparison chart as `chunking_comparison_official.png` after the analysis cells are run.

![Official chunking comparison](chunking_comparison_official.png)

## 4. Recommendations

### PDF documents

Use recursive character splitting after checking extracted page line breaks. A starting point is a 1000-character chunk with approximately 200 characters of overlap, followed by a token-limit check before retrieval or LLM submission. This preserves headings, paragraphs, and complete thoughts better than strict character slicing. OCR the image-only framework PDF before applying the same workflow to it.

### Podcast transcripts

Use recursive character splitting with speaker turns and paragraph breaks prioritized. Moderate overlap helps keep questions and answers together. Token-based splitting is useful as a final context-window safety check.

### Trade-offs summary

| Strategy | Strength | Limitation | Best use |
|---|---|---|---|
| Fixed-size | Simple and predictable | Frequently breaks words and sentences | Baseline comparison |
| Recursive | Preserves natural text boundaries | Sensitive to extracted PDF formatting | PDFs and conversational transcripts |
| Token-based | Directly controls LLM context size | Can ignore semantic boundaries | Production context budgeting |
| Semantic | Meaning-based boundaries | More expensive and model-dependent | Optional advanced experimentation |

## 5. Reproducibility note

Run the notebook from the project root. The first data-loading cell requires an `OPENAI_API_KEY` available through the local environment or `.env` file only when `data/podcast_transcript.txt` does not yet exist. Once generated, the transcript is reused on later runs.
