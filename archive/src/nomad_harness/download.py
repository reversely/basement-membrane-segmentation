"""HTTPS transport for pinned inputs. Callers verify content before promotion."""
import shutil
import subprocess
import sys
import urllib.request


def download(url, temporary):
    if sys.platform == 'win32':
        # Windows curl uses the OS trust store and certificate chain service.
        subprocess.run(['curl.exe', '--fail', '--silent', '--show-error', '--location',
                        '--proto', '=https', '--max-time', '90', '--retry', '2',
                        '--output', str(temporary), url], check=True)
    else:
        request = urllib.request.Request(url, headers={'User-Agent': 'INTERPLANE-research-harness/0.1'})
        with urllib.request.urlopen(request, timeout=90) as response, temporary.open('wb') as output:
            shutil.copyfileobj(response, output)
