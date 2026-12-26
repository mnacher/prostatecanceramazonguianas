"""Run the whole pipeline in order: python run_all.py"""
import runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for step in ["01_gbd.py", "02_cepidc_french_guiana.py", "03_other_sites.py", "04_gbd_scale.py", "05_figures.py",
             "99_check_manuscript.py"]:
    print(f"\n===== {step} =====")
    runpy.run_path(str(HERE / step), run_name="__main__")
