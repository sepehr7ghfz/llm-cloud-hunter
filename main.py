import os
import time
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed

from utils import setup_logging, dump_yaml
from llm_cloud_hunter import LLMCloudHunter


def _get_file_path(directory_path: str, source: str, case_number: int | None) -> str:
    # Handle PDF files
    if source.lower().endswith('.pdf'):
        base_name = os.path.splitext(os.path.basename(source))[0].lower().replace('-', '_').replace(' ', '_')
    else:
        # Handle URLs
        source = source if source.endswith('/') else source + '/'
        base_name = source.split('/')[-2].lower().replace('-', '_')
    
    case_name = base_name if case_number is None else f'{base_name}_(case_{case_number})'
    run_number = 1
    while True:
        run_name = f'{case_name}_(run_{run_number}).yaml'
        run_path = os.path.join(directory_path, run_name)
        if not os.path.exists(run_path):
            return run_path
        run_number += 1


def _write_output(source: str, case_number: int | None, rules: dict | list[dict]) -> None:
    directory_path = os.path.abspath('output')
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)

    file_path = _get_file_path(directory_path, source, case_number)

    with open(file_path, 'w') as f:
        f.write(dump_yaml(rules))


def main(sources: str | list[str]) -> None:
    setup_logging()
    load_dotenv()

    if isinstance(sources, str):
        sources = [sources]

    llm_cloud_hunter = LLMCloudHunter()

    with ThreadPoolExecutor() as executor:
        future_to_source = {executor.submit(llm_cloud_hunter.process_source, source): source for source in sources}
        for future in as_completed(future_to_source):
            source = future_to_source[future]
            attack_cases = future.result()
            for rules, case_number in attack_cases:
                if rules is not None:
                    _write_output(source, case_number, rules)
                else:
                    source_type = "PDF" if source.lower().endswith('.pdf') else "URL"
                    print(f"Warning: No rules generated for {source_type} {source} case {case_number}")


if __name__ == '__main__':
    sources = []
    
    #####   PDF FILES - Processing Report    #####
    # Processing the specific  report requested
    sources.append(r'C:\Users\umroot\Documents\llm-cloud-hunter\Modern-Asian-APT-groups-TTPs_report_eng.pdf')
    
    #####   URLs - Done and have ground truth    #####
    # Done by Yuval - commented out for now
    # sources.append('https://permiso.io/blog/s/anatomy-of-attack-exposed-keys-to-crypto-mining/')
    # sources.append('https://expel.com/blog/behind-the-scenes-expel-soc-alert-aws/')
    # sources.append('https://unit42.paloaltonetworks.com/shinyhunters-ransomware-extortion/')
    # sources.append('https://unit42.paloaltonetworks.com/malicious-operations-of-exposed-iam-keys-cryptojacking/')
    # sources.append('https://unit42.paloaltonetworks.com/compromised-cloud-compute-credentials/')
    # sources.append('https://www.lacework.com/blog/detecting-ai-resource-hijacking-with-composite-alerts/')
    # sources.append('https://expel.com/blog/finding-evil-in-aws/')

    # sources.append('https://expel.com/blog/incident-report-from-cli-to-console-chasing-an-attacker-in-aws/')
    # sources.append('https://expel.com/blog/incident-report-stolen-aws-access-keys/')
    # sources.append('https://permiso.io/blog/lucr-3-scattered-spider-getting-saas-y-in-the-cloud/')
    # sources.append('https://www.invictus-ir.com/news/ransomware-in-the-cloud/')
    # sources.append('https://sysdig.com/blog/cloud-breach-terraform-data-theft/')
    # sources.append('https://securitylabs.datadoghq.com/articles/tales-from-the-cloud-trenches-ecs-crypto-mining/')
    # sources.append('https://securitylabs.datadoghq.com/articles/tales-from-the-cloud-trenches-raiding-for-vaults-buckets-secrets/')
    # sources.append('https://securitylabs.datadoghq.com/articles/tales-from-the-cloud-trenches-aws-activity-to-phishing/')
    # sources.append('https://www.invictus-ir.com/news/the-curious-case-of-dangerdev-protonmail-me/')
    # sources.append('https://aws.amazon.com/blogs/security/two-real-life-examples-of-why-limiting-permissions-works-lessons-from-aws-cirt/')
    # sources.append('https://permiso.io/blog/s/unmasking-guivil-new-cloud-threat-actor/')
    # sources.append('https://unit42.paloaltonetworks.com/sugarcrm-cloud-incident-black-hat/')

    #####   Additional PDF FILES - New capability    #####
    # sources.append('APT29 reports/Mandiant_2018-11-19.pdf')
    # sources.append('APT41 Reports/Fireeye_2019-08-07.pdf')

    start_time = time.time()
    main(sources)
    end_time = time.time()
    minutes = int((end_time - start_time) / 60)
    seconds = round((end_time - start_time) - (minutes * 60))
    print(f'Total time taken: {minutes:02d}:{seconds:02d}')
