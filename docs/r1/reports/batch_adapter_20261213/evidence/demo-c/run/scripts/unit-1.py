import pathlib
import time

pathlib.Path('artifact.txt').write_text('unit-1')
time.sleep(30.0)
