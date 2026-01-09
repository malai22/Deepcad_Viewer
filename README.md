To convert the Json file into step file follow this process
1.To view the json file in python viewer from any location :
conda run -n base python "C:\yoko files\deepcad\DeepCAD\utils\show.py" --src "C:\yoko files\deepcad\DeepCAD\00290008.json" --form json
2.To convert the file into step file from any location:
cd "C:\yoko files\deepcad\DeepCAD"; conda run -n base python utils/export2step.py --src "C:\yoko files\deepcad\DeepCAD\00290008.json" --form json
