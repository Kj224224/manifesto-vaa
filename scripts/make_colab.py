"""Pack code, labels and corpus into one self-contained notebook: colab/run_reader.ipynb."""
import base64
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [*sorted((ROOT / "src/manifesto_vaa").glob("*.py")), ROOT / "scripts/run_reader.py", ROOT / "scripts/analyse_reader.py",
         ROOT / "data/annotations/statements.json", ROOT / "data/processed/corpus.json"]
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(f, f.relative_to(ROOT).as_posix())
blob = base64.b64encode(buf.getvalue()).decode()


def code(src):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src}


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src}


def run(model):
    n = model.replace(":", "_")
    return code(f"""!ollama pull {model} > /dev/null 2>&1
!PYTHONPATH=src WORKERS=4 python -W ignore scripts/run_reader.py {model} && PYTHONPATH=src python scripts/analyse_reader.py {n}
from google.colab import files
for f in ("reader_{n}.json", "summary_{n}.json"):
    files.download("results/" + f)""")


cells = [
    md("# Manifesto reader experiment\nSet **Runtime > Change runtime type > T4 GPU**, then **Runtime > Run all**. "
       "Nothing to upload. Allow downloads if the browser asks; put the files in the project's `results` folder."),
    code(f"import base64, io, os, zipfile\nos.makedirs('/content/governance/results', exist_ok=True)\n%cd /content/governance\n"
         f"zipfile.ZipFile(io.BytesIO(base64.b64decode('{blob}'))).extractall()\n!nvidia-smi -L"),
    code("""!apt-get -qq install -y zstd > /dev/null && curl -fsSL https://ollama.com/install.sh | sh > /dev/null 2>&1
!pip install -q rank-bm25 sentence-transformers
import subprocess, time, urllib.request
subprocess.Popen(["ollama", "serve"], env={**os.environ, "OLLAMA_NUM_PARALLEL": "4"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(30):
    try:
        print(urllib.request.urlopen("http://localhost:11434/api/version").read()); break
    except OSError:
        time.sleep(1)
else:
    raise RuntimeError("Ollama did not start")"""),
    md("## Main model (7B)"), run("qwen2.5:7b"), md("## Comparison model (3B)"), run("qwen2.5:3b")]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}},
      "nbformat": 4, "nbformat_minor": 0}
out = ROOT / "colab/run_reader.ipynb"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(nb), encoding="utf-8")
print(out, out.stat().st_size // 1024, "KB")
