import os
import glob
import json
import h5py
import numpy as np
import sys
try:
    from OCC.Display.SimpleGui import init_display
    from OCC.Core.gp import gp_Vec, gp_Trsf
    from OCC.Core.TopLoc import TopLoc_Location
    from OCC.Core.BRepCheck import BRepCheck_Analyzer
except ModuleNotFoundError as e:
    # Provide extra diagnostics to help the user find which Python interpreter/environment is in use
    import site
    diag = (
        "Python package 'OCC' (pythonocc-core) is not importable.\n"
        "Possible causes: it's not installed in the Python interpreter you're using, or it was installed into a different Conda/env.\n\n"
        f"Python executable: {sys.executable}\n"
        f"sys.path (first entries): {sys.path[:5]}\n"
        f"site.getsitepackages(): {getattr(site, 'getsitepackages', lambda: 'N/A')()}\n\n"
        "How to fix:\n"
        " - Install into the same interpreter: replace <python> with the path above and run:\n"
        "     <python> -m pip install pythonocc-core\n"
        " - Or activate the correct conda env and install there:\n"
        "     conda activate <your_env>\n"
        "     conda install -c conda-forge pythonocc-core\n"
        " - Verify by running:\n"
        "     <python> -c \"import importlib.util, sys; print(sys.executable); print(importlib.util.find_spec('OCC'))\"\n"
        " - To check where conda installed it: `conda list pythonocc-core`\n\n"
        "If you're still stuck, paste the output of the verify command here and I'll help further."
    )
    raise ModuleNotFoundError(diag) from e
import argparse
import sys
# Ensure project root is on sys.path so local package imports (cadlib) work when run from any CWD
script_dir = os.path.dirname(os.path.realpath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from cadlib.extrude import CADSequence
from cadlib.visualize import vec2CADsolid, create_CAD


parser = argparse.ArgumentParser()
parser.add_argument('--src', type=str, required=True, help="source folder")
parser.add_argument('--form', type=str, default="h5", choices=["h5", "json"], help="file format")
parser.add_argument('--idx', type=int, default=0, help="show n files starting from idx.")
parser.add_argument('--num', type=int, default=10, help="number of shapes to show. -1 shows all shapes.")
parser.add_argument('--with_gt', action="store_true", help="also show the ground truth")
parser.add_argument('--filter', action="store_true", help="use opencascade analyzer to filter invalid model")
args = parser.parse_args()

src_dir = args.src
print(src_dir)
# If the user passed a single file path, use it directly; otherwise, treat src as a folder and glob by extension
if os.path.isfile(src_dir):
    out_paths = [src_dir]
else:
    out_paths = sorted(glob.glob(os.path.join(src_dir, "*.{}".format(args.form))))

if len(out_paths) == 0:
    print("No files found for the given src/form. Check --src and --form.")
    sys.exit(0)

if args.num != -1:
    out_paths = out_paths[args.idx:args.idx+args.num]


def translate_shape(shape, translate):
    trans = gp_Trsf()
    trans.SetTranslation(gp_Vec(translate[0], translate[1], translate[2]))
    loc = TopLoc_Location(trans)
    shape.Move(loc)
    return shape


display, start_display, add_menu, add_function_to_menu = init_display()
cnt = 0
for path in out_paths:
    print(path)
    try:
        if args.form == "h5":
            with h5py.File(path, 'r') as fp:
                out_vec = fp["out_vec"][:].astype(np.float)
                out_shape = vec2CADsolid(out_vec)
                if args.with_gt:
                    gt_vec = fp["gt_vec"][:].astype(np.float)
                    gt_shape = vec2CADsolid(gt_vec)
        else:
            with open(path, 'r') as fp:
                data = json.load(fp)
            cad_seq = CADSequence.from_dict(data)
            cad_seq.normalize()
            out_shape = create_CAD(cad_seq)

    except Exception as e:
        print("load and create failed.")
        continue
    
    if args.filter:
        analyzer = BRepCheck_Analyzer(out_shape)
        if not analyzer.IsValid():
            print("detect invalid.")
            continue

    out_shape = translate_shape(out_shape, [0, 2 * (cnt % 10), 2 * (cnt // 10)])
    if args.form == "h5" and args.with_gt:
        gt_shape = translate_shape(gt_shape, [-2, 2 * (cnt % 10), 2 * (cnt // 10)])
        display.DisplayShape([out_shape, gt_shape], update=True)
    else:
        display.DisplayShape(out_shape, update=True)

    cnt += 1

start_display()


