import pandas as pd
import dns.resolver
import time
import openpyxl


def get_dmarc_record(domain):
    """Queries the DNS for the _dmarc record of a given domain."""
    try:
        # DMARC records are always located at _dmarc.domain.com
        query_target = f"_dmarc.{domain}"
        answers = dns.resolver.resolve(query_target, 'TXT')

        for rdata in answers:
            # Look for the record starting with v=DMARC1
            record = rdata.to_text().strip('"')
            if record.startswith("v=DMARC1"):
                return record
        return "No DMARC record found"
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
        return "No DMARC record found"
    except Exception as e:
        return f"Error: {str(e)}"


def update_dmarc_in_excel(input_file, output_file):
    # Load the Excel file
    print(f"Reading {input_file}...")
    df = pd.read_csv(input_file)

    # Extract domain from 'Email' column (adjust column name if necessary)
    if 'Common Name' not in df.columns:
        print("Error: Could not find 'Email' column in the Excel file.")
        return

    df['Domain'] = df['Common Name']\
        .str.replace(r'^\*\.', '', regex=True)\
        .str.replace(r'^www\.', '', regex=True)


    # Get unique domains to minimize DNS queries
    unique_domains = df['Domain'].dropna().unique()
    dmarc_map = {}

    print(f"Checking DMARC for {len(unique_domains)} unique domains...")

    for domain in unique_domains:
        print(f"Looking up: {domain}")
        dmarc_map[domain] = get_dmarc_record(domain)
        # Small delay to be respectful to DNS resolvers
        time.sleep(0.1)

    # Map the results back to the dataframe
    df['DMARC Status'] = df['Domain'].map(dmarc_map)

    # Save the updated file
    df.to_excel(output_file, index=False)
    print(f"Success! Updated file saved as: {output_file}")


if __name__ == "__main__":
    # Ensure these filenames match your local files
    update_dmarc_in_excel('TLS_Data_Domain - Refined.csv', 'GCC_tls_dmarc_wildcard_striped_analysis.xlsx')
