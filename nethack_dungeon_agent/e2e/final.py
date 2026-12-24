"""Run the shipped agent.py unchanged with --seed N, then print a hash of its final screen."""
import hashlib, runpy, sys
sys.path.insert(0, '.'); sys.argv = ['agent.py', '--seed', sys.argv[1]]
g = runpy.run_path('agent.py', run_name='__main__')
print('steps', g['step'] + 1, 'screen', hashlib.sha256(g['obs']['tty_chars'].tobytes()).hexdigest()[:12], 'blstats', g['obs']['blstats'].tolist()[:12])
