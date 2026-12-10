
# File: customer_pipeline.py

import csv
import json
import re
import hashlib
from pathlib import Path

ROOT = Path('customer_data').resolve()
ROOT.mkdir(exist_ok=True)

CID_PATTERN = re.compile(r'C[0-9]{3}')


def process_customer_csv(input_path):

    # Resolve and validate input path
    input_file = (ROOT / Path(input_path)).resolve()

    if not input_file.is_relative_to(ROOT):
        raise ValueError("Path traversal detected")

    if not input_file.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {input_path}"
        )

    valid_records = []

    # Read and validate customer records
    with input_file.open('r', encoding='utf-8') as f:

        reader = csv.DictReader(f)

        if not reader.fieldnames or 'customer_id' not in reader.fieldnames:
            raise ValueError("Invalid CSV: customer_id column missing")

        for row in reader:
            cid = row.get('customer_id', '').strip().upper()

            if CID_PATTERN.fullmatch(cid):
                row['customer_id'] = cid
                valid_records.append(row)

    # Export clean CSV
    out_file = ROOT / 'clean_customers.csv'

    with out_file.open('w', newline='', encoding='utf-8') as f:

        if valid_records:
            writer = csv.DictWriter(
                f,
                fieldnames=valid_records[0].keys()
            )
            writer.writeheader()
            writer.writerows(valid_records)

        else:
            writer = csv.writer(f)
            writer.writerow(['customer_id', 'name', 'pincode'])

    # Generate SHA-256 digest
    sha256 = hashlib.sha256(
        out_file.read_bytes()
    ).hexdigest()

    # Export JSON summary
    summary = {
        'total_valid_records': len(valid_records),
        'output_file': str(out_file)
    }

    summary_file = ROOT / 'summary.json'

    with summary_file.open('w', encoding='utf-8') as f:
        json.dump(summary, f, indent=4)

    # Save hash manifest
    hash_file = ROOT / 'manifest.hash'

    with hash_file.open('w', encoding='utf-8') as f:
        f.write(sha256)

    print(
        f'[SUCCESS] Processed {len(valid_records)} valid records '
        f'| SHA-256: {sha256[:16]}...'
    )

    return sha256


if __name__ == '__main__':

    try:
        process_customer_csv('customers.csv')

    except (FileNotFoundError, ValueError, PermissionError) as e:
        print('[ERROR]', e)
