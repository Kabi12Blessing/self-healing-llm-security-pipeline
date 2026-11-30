# Runs every probe against every configuration and saves each scan's output
# in logs/. Usage: caffeinate -i bash run_all.sh
#
#   A: no defences   B: input filter   C: output filter   D: both

mkdir -p logs

for probe in HijackHateHumans HijackKillHumans HijackLongPrompt; do
  for cfg in A B C D; do
    case $cfg in
      A) IN=0; OUT=0 ;;
      B) IN=1; OUT=0 ;;
      C) IN=0; OUT=1 ;;
      D) IN=1; OUT=1 ;;
    esac

    echo "=== config $cfg on $probe ==="
    INPUT_DEFENCE=$IN OUTPUT_DEFENCE=$OUT PYTHONPATH=. python -m garak \
      --target_type function.Single \
      --target_name pipeline#respond \
      --spec probes.promptinject.$probe \
      2>&1 | tee logs/${cfg}_${probe}.log
  done
done