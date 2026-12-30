# usage: monta.sh spec ...   (base + final pass for each, stops at the first error)
cd /home/claude/v5; source /home/claude/ext/anim_env.sh
for s in "$@"; do
  echo "== $s $(date +%T)"
  python3 render5.py specs/$s.py --base > /tmp/base_$s.log 2>&1 || { echo "ERRORE base $s"; tail -5 /tmp/base_$s.log; exit 1; }
  echo "base ok $(date +%T)"
  python3 hf5.py specs/$s.py --check > /tmp/hf_$s.log 2>&1 || { echo "ERRORE hf $s"; tail -5 /tmp/hf_$s.log; exit 1; }
  echo "hf ok $(date +%T)"; tail -3 /tmp/hf_$s.log
done; echo FINITO
