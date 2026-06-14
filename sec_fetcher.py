import requests
import re

HEADERS = {
    "User-Agent": "financial-report-analyzer anshika@email.com"
}

def get_cik(company_name):
    response = requests.get(
        f"https://efts.sec.gov/LATEST/search-index?q=%22{company_name}+Inc%22&forms=10-K",
        headers=HEADERS
    )
    data = response.json()
    hits = data.get("hits", {}).get("hits", [])
    for hit in hits:
        source = hit["_source"]
        display_names = source.get("display_names", [])
        ciks = source.get("ciks", [])
        for name in display_names:
            name_clean = name.lower().split("(")[0].strip()
            if name_clean == f"{company_name.lower()} inc" or name_clean == company_name.lower():
                if ciks:
                    return name, ciks[0]
    # fallback — try without Inc
    response = requests.get(
        f"https://efts.sec.gov/LATEST/search-index?q=%22{company_name}%22&forms=10-K",
        headers=HEADERS
    )
    data = response.json()
    hits = data.get("hits", {}).get("hits", [])
    best_hit = None
    best_score = -1
    for hit in hits:
        source = hit["_source"]
        display_names = source.get("display_names", [])
        ciks = source.get("ciks", [])
        if not ciks or not display_names:
            continue
        for name in display_names:
            name_clean = name.lower().split("(")[0].strip()
            score = sum(1 for word in company_name.lower().split() if word in name_clean)
            if score > best_score:
                best_score = score
                best_hit = (name, ciks[0])
    if best_hit:
        return best_hit
    return None, None

def get_latest_10k_url(cik):
    url = f"https://data.sec.gov/submissions/CIK{str(cik).zfill(10)}.json"
    response = requests.get(url, headers=HEADERS)
    data = response.json()
    filings = data.get("filings", {}).get("recent", {})
    forms = filings.get("form", [])
    accession_numbers = filings.get("accessionNumber", [])
    for i, form in enumerate(forms):
        if form == "10-K":
            accession_no = accession_numbers[i]
            accession_formatted = accession_no.replace("-", "")
            doc_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_formatted}/{accession_no}-index.htm"
            return doc_url, accession_no
    return None, None

def fetch_10k_text(company_name):
    entity_name, cik = get_cik(company_name)
    if not cik:
        print("Company not found")
        return None, None, None

    ticker = None
    match = re.search(r'\(([A-Z]{1,5})\)', entity_name)
    if match:
        ticker = match.group(1)

    print(f"Found: {entity_name} (CIK: {cik})")
    index_url, accession_no = get_latest_10k_url(cik)
    if not index_url:
        print("No 10-K filing found")
        return entity_name, None, ticker

    print(f"Filing index: {index_url}")
    accession_formatted = accession_no.replace("-", "")
    doc_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_formatted}/{accession_no}.txt"
    response = requests.get(doc_url, headers=HEADERS)
    print(f"Doc status: {response.status_code}")

    if response.status_code != 200:
        return entity_name, None, ticker

    return entity_name, response.text, ticker
