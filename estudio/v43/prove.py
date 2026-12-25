from kagglerun import KaggleExecutor
import os
e=KaggleExecutor(os.environ['KAGGLE_JUPYTER_URL'],verbose=False)
code="""from pathlib import Path
import subprocess
proof=b/'selector43-proofs'
proof.mkdir(exist_ok=True)
(proof/'Lib.antt').write_text('from RattleGenerated.Prelude use ThisTarget\\nmod proofs ⦃this_target : ThisTarget⦄ where\\nfrom Rattle.core.specs.Lemmas.Auto use auto\\npub ruleset default_tactic = (auto)\\n')
cmd=[a[0],'theorem','--crate-name','selector43','--library-crates','core','--threads','2','--output',str(b/'selector43.theorem')]+logic+['--interface',str(b/'core.rti'),'--contracts','bazel-out/k8-fastbuild/bin/library/core/core.contracts','--contracts',str(b/'selector43.contracts'),'--antt',f'Lib.antt={proof/"Lib.antt"}',str(b/'selector43.rt')]
r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
if r.returncode==0:
    r=subprocess.run([a[0],'typing','--crate-name','selector43','--threads','2','--output',str(b/'selector43.typing')]+logic+['--contracts','bazel-out/k8-fastbuild/bin/library/core/core.contracts',str(b/'selector43.theorem')],cwd=cwd,capture_output=True,text=True)
    print('typing',r.returncode,r.stdout,r.stderr)
"""
print(ascii(e.execute(code)))

