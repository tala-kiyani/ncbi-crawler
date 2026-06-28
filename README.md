# NCBI GEO Crawler
### A Bioinformatics Tool for Automated Gene Expression Dataset Discovery and Filtering

---

## 📌 Overview

This project is a web crawler and data processing pipeline designed to automate the discovery, extraction, and filtering of gene expression datasets from [NCBI GEO (Gene Expression Omnibus)](https://www.ncbi.nlm.nih.gov/geo/). It was developed as part of a doctoral thesis to streamline the identification of relevant genomic studies — for example, datasets related to diseases such as **psoriasis** — and to select only those samples that meet specific experimental criteria (e.g., untreated tissue samples).

The pipeline operates in three sequential stages:

1. **GEO Series Discovery** — Search NCBI GEO for all datasets related to a disease
2. **Sample-Level Extraction** — Retrieve detailed metadata for each biological sample (GSM) within selected series (GSE)
3. **Advanced Filtering** — Filter samples by clinical characteristics such as tissue type, treatment status, organism, and more

---

## 📁 Project Structure

```
ncbi-crawler/
│
├── query_sam.py           # Main Python script (all three pipeline stages)
├── geo_samples_data.xlsx  # Output: sample-level metadata for selected GSE series
└── filtered_samples.xlsx  # Output: final filtered samples meeting study criteria
```

---

## 🔄 Pipeline Stages

### Stage 1 — GEO Series Discovery (`search_geo` + `create_excel`)

The pipeline begins by querying the NCBI GEO database for all series (GSE entries) related to a given disease term.

**How it works:**
- The user enters a disease name (e.g., `psoriasis`)
- The script sends an HTTP request to `https://www.ncbi.nlm.nih.gov/gds/` and parses the HTML response using **BeautifulSoup**
- All GSE accession links found on the results page are collected
- For each GSE, the following metadata is extracted:

| Field | Description |
|---|---|
| Series Name | GSE accession ID (e.g., GSE12345) |
| Series URL | Direct link to the GEO page |
| Status | Public / In review |
| Title | Study title |
| Organism | Biological organism (e.g., Homo sapiens) |
| Experiment type | e.g., Expression profiling by array |
| Summary | Abstract describing the study |
| Overall design | Experimental design description |
| Platforms | Sequencing/array platform used |
| Samples | List of associated GSM sample IDs |
| Disease | Disease term used in the search |

**Output:** `{disease}_geo_data.xlsx` — a spreadsheet containing all discovered GEO series.

> ⚠️ **Note:** Currently, only the first page of NCBI search results is crawled. Pagination support would be required to retrieve more than 10 results.

---

### Stage 2 — Sample-Level Extraction (`extract_sample_info` + `main`)

Once relevant series are identified, the pipeline drills down to the individual sample (GSM) level to extract full biological metadata.

**How it works:**
- The user specifies how many GSE series to process and enters their accession IDs (e.g., `GSE176327`)
- For each series, all associated GSM sample IDs are automatically discovered
- Each GSM page is fetched and parsed to extract:

| Field | Description |
|---|---|
| Sample Name | GSM accession ID |
| Series Name | Parent GSE ID |
| Status | Public release status |
| Title | Sample title |
| Sample type | e.g., SRA, RNA |
| Source name | Biological source (e.g., skin biopsy) |
| Organism | e.g., Homo sapiens |
| Extracted molecule | e.g., total RNA |
| Extraction protocol | Lab protocol used |
| Library strategy | e.g., RNA-Seq |
| Library source | e.g., TRANSCRIPTOMIC |
| Library selection | e.g., cDNA |
| Instrument model | Sequencing platform (e.g., Illumina NovaSeq 6000) |
| Description | Sample description |
| Data processing | Computational processing notes |
| Platform ID | e.g., GPL24676 |
| Characteristics_* | Clinical metadata (e.g., `Characteristics_tissue`, `Characteristics_disease_state`, `Characteristics_age`) |

The `Characteristics` fields are dynamically extracted and added as individual columns, making each clinical variable directly filterable.

**Output:** `geo_samples_data.xlsx` — one row per sample, with all metadata and clinical characteristics as separate columns.

---

### Stage 3 — Advanced Sample Filtering

The final stage applies multi-level filtering to isolate samples that meet the study's specific inclusion criteria.

**Filtering workflow:**

**3a. Series-Level Pre-Filter** (within `filter_excel`):
The user can narrow down series by:
1. **Disease** — select from unique disease terms in the dataset
2. **Organism** — e.g., restrict to `Homo sapiens`
3. **Tissue type** — keyword search in the `Summary` field: `skin` or `blood`

**3b. Sample-Level Feature Filter** (multi-series filtering block):
For each series individually:
1. All columns containing at least one valid (non-empty, non-"unknown") value are listed as **available features**
2. The user selects a feature (e.g., `Characteristics_disease_state`)
3. The unique values for that feature are displayed (e.g., `control`, `psoriasis`, `treated`)
4. The user selects the desired value (e.g., `control` for untreated samples)
5. Only samples matching that value are retained

All filtered samples from all processed series are concatenated into a single final output.

**Output:** `filtered_samples.xlsx` (also referred to as `multi_series_filtered_samples.xlsx`) — the final curated sample list ready for downstream bioinformatic analysis.

---

## 📊 Output Files Summary

| File | Contents | When Generated |
|---|---|---|
| `{disease}_geo_data.xlsx` | All GEO series found for the disease | After Stage 1 |
| `geo_samples_data.xlsx` | Full sample metadata for selected GSE series | After Stage 2 |
| `filtered_samples.xlsx` | Final samples filtered by user-selected criteria | After Stage 3 |

---

## ⚙️ Installation & Requirements

### Dependencies

```bash
pip install requests beautifulsoup4 pandas openpyxl xlsxwriter
```

| Package | Purpose |
|---|---|
| `requests` | HTTP requests to NCBI GEO pages |
| `beautifulsoup4` | HTML parsing |
| `pandas` | Data manipulation and Excel I/O |
| `openpyxl` | Reading `.xlsx` files |
| `xlsxwriter` | Writing formatted `.xlsx` files |

### Python Version
Python 3.7 or higher is recommended.

---

## 🚀 Usage

### Running the Full Pipeline

```bash
python query_sam.py
```

The script will prompt you interactively at each stage:

```
enter your disease: psoriasis

# → Searches NCBI GEO, saves psoriasis_geo_data.xlsx

لیست بیماری‌های موجود:
1. psoriasis
لطفاً شماره بیماری مورد نظر خود را انتخاب کنید: 1

لیست ارگانیسم‌های موجود:
1. Homo sapiens
2. Mus musculus
لطفاً شماره ارگانیسم مورد نظر خود را انتخاب کنید: 1

آیا می‌خواهید بر اساس skin یا blood فیلتر کنید؟ skin

# → Shows filtered series list

چند سری را می‌خواهید بررسی کنید؟ 2
اسم سری را وارد کنید: GSE176327
اسم سری را وارد کنید: GSE54456

# → Extracts all GSM samples, saves geo_samples_data.xlsx

# For each series:
ویژگی‌های موجود:
1. Characteristics_tissue
2. Characteristics_disease_state
3. Characteristics_age
شماره ویژگی موردنظر: 2

مقادیر موجود:
1. normal
2. psoriasis
شماره مقدار موردنظر: 1

# → Saves filtered_samples.xlsx
```

---

## 🔬 Scientific Context

**Gene Expression Omnibus (GEO)** is a public functional genomics data repository maintained by NCBI. It stores high-throughput gene expression data from microarray and next-generation sequencing experiments.

- **GSE (GEO Series):** A complete study/experiment submission, typically containing multiple samples
- **GSM (GEO Sample):** An individual biological sample (e.g., a single skin biopsy from one patient)
- **GPL (GEO Platform):** The sequencing or array platform used (e.g., Illumina HiSeq 2500)

This tool was built to support studies requiring **untreated/control samples** from a specific tissue (e.g., skin biopsies from psoriasis patients who have not received any treatment), which is a common requirement in differential gene expression analysis and biomarker discovery pipelines.

### Typical Downstream Use
The final `filtered_samples.xlsx` output can be used to:
- Download raw count matrices or normalized expression data via NCBI's FTP or `GEOquery` (R/Bioconductor)
- Perform differential expression analysis (e.g., DESeq2, edgeR, limma)
- Build gene co-expression networks (e.g., WGCNA)
- Identify disease-specific biomarkers

---

## ⚠️ Limitations & Future Work

| Limitation | Description |
|---|---|
| Single-page crawling | Only the first page of NCBI GEO search results (≤10 series) is retrieved. Pagination is needed for broader searches. |
| HTML-based parsing | The scraper relies on BeautifulSoup and NCBI's current HTML structure. Changes to the NCBI website layout may break parsing. |
| No rate limiting | No delays between requests; may trigger NCBI's rate limits for large-scale crawls. |
| Manual series input | In Stage 2, GSE IDs must be entered manually. Automation from Stage 1 output would improve the workflow. |

### Recommended Improvements
- Use **NCBI Entrez API** (`Biopython`'s `Entrez` module) for more robust and official data access
- Add **pagination support** to retrieve all search results
- Implement **automatic GSE handoff** from Stage 1 to Stage 2 without manual re-entry
- Add **retry logic and request delays** to comply with NCBI's usage guidelines (max 3 requests/second without API key, 10 with key)

---

## 📚 References

- [NCBI Gene Expression Omnibus](https://www.ncbi.nlm.nih.gov/geo/)
- [GEO Query Documentation](https://www.ncbi.nlm.nih.gov/geo/info/overview.html)
- [NCBI Entrez Programming Utilities (E-utilities)](https://www.ncbi.nlm.nih.gov/books/NBK25497/)
- [Biopython Entrez Module](https://biopython.org/docs/latest/api/Bio.Entrez.html)

---

*Developed as part of a doctoral thesis in bioinformatics. For questions or contributions, please open an issue or pull request.*
