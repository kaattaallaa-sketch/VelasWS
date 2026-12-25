from pathlib import Path
from kagglerun import KaggleExecutor
import os
e=KaggleExecutor(os.environ['KAGGLE_JUPYTER_URL'],verbose=False)
src=Path(r'C:\Users\victo\Desktop\VELAS\VelasWS\estudio\v43\selector.rt').read_text(encoding='utf-8')
code="from pathlib import Path\nimport subprocess,shlex\nb=Path('/kaggle/working/velas-check')\np=b/'selector43.rt'\np.write_text("+repr(src)+")\nlog=(b/'core-diagnostic.log').read_text()\ncwd=log.split('(cd ',1)[1].split(' &&',1)[0]\na=shlex.split(log[log.index('bazel-out/k8-fastbuild/bin/rattle theorem'):].split('\\n# Configuration:',1)[0].rstrip().rstrip(')').replace(chr(92)+chr(10),' '))\nlogic=[v for i,x in enumerate(a) if x in ('--logic','--logic-hashes','--checked-logic') for v in (x,a[i+1])]\ncmd=[a[0],'contracts','--crate-name','selector43','--library-crates','core','--threads','2','--output',str(b/'selector43.contracts')]+logic+['--interface',str(b/'core.rti'),'--contracts','bazel-out/k8-fastbuild/bin/library/core/core.contracts',str(p)]\nr=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)\nprint(r.returncode,r.stdout,r.stderr)"
print(ascii(e.execute(code)))

