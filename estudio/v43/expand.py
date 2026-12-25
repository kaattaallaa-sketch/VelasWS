from kagglerun import KaggleExecutor
import os
e=KaggleExecutor(os.environ['KAGGLE_JUPYTER_URL'],verbose=False)
code="""s=(b/'selector43.rt').read_text()
s=s.replace('(state ≡ pos 5 → result ≡ false)','''(state ≡ pos 5 → result ≡ false)
        × ((state ≡ pos 1 × bias ≡ pos 1 × side ≡ pos 1 × valid ≡ true × known ≡ true × room ≡ true) → result ≡ true)
        × ((state ≡ pos 1 × bias ≡ (pos 0 -ℤ pos 1) × side ≡ (pos 0 -ℤ pos 1) × valid ≡ true × known ≡ true × room ≡ true) → result ≡ true)
        × ((state ≡ pos 2 × bias ≡ pos 1 × side ≡ (pos 0 -ℤ pos 1) × valid ≡ true × known ≡ true × room ≡ true) → result ≡ true)
        × ((state ≡ pos 2 × bias ≡ (pos 0 -ℤ pos 1) × side ≡ pos 1 × valid ≡ true × known ≡ true × room ≡ true) → result ≡ true)
        × ((state ≡ pos 3 × renewed ≡ false) → result ≡ false)
        × ((state ≡ pos 3 × bias ≡ pos 1 × side ≡ pos 1 × valid ≡ true × known ≡ true × room ≡ true × renewed ≡ true) → result ≡ true)
        × ((state ≡ pos 3 × bias ≡ (pos 0 -ℤ pos 1) × side ≡ (pos 0 -ℤ pos 1) × valid ≡ true × known ≡ true × room ≡ true × renewed ≡ true) → result ≡ true)''')
p=b/'selector44.rt'
p.write_text(s)
common=['--crate-name','selector44','--library-crates','core','--threads','2']
deps=['--interface',str(b/'core.rti'),'--contracts','bazel-out/k8-fastbuild/bin/library/core/core.contracts']
for phase in ('contracts','theorem','typing'):
    out=b/('selector44.'+phase)
    if phase=='typing': cmd=[a[0],phase,'--crate-name','selector44','--threads','2','--output',str(out)]+logic+['--contracts',deps[-1],str(b/'selector44.theorem')]
    else: cmd=[a[0],phase,'--output',str(out)]+common+logic+deps+(['--contracts',str(b/'selector44.contracts'),'--antt',f'Lib.antt={proof/"Lib.antt"}'] if phase=='theorem' else [])+[str(p)]
    r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)
    print(phase,r.returncode,r.stdout,r.stderr)
    if r.returncode: break
"""
print(ascii(e.execute(code)))

