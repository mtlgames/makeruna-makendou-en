# Phase-1 graphics survey runs (docs/re/graphics.md). Run from the repo root: bash tools/debug/survey_jobs.sh short|long
ROM="rom/Makeruna! Makendou (Japan).sfc"
P="$(python -X utf8 tools/skill.py)/scripts/lua/probes/ppudump.lua"
B="600 -;4 start;300 -;4 start;120 -;4 start;60 -;4 start"
S="--script tools/debug/survey.lua"
e() { n=$1; shift; timeout 170 python -X utf8 tools/skill.py emu.py "$ROM" --out work/qa/$n "$@" > work/$n.log 2>&1; echo "$n rc $?"; }
if [ "$1" = short ]; then
  e d_title --route-str "850 -" --script "$P" --var DUMP_AT=840 &
  e d_ippon --route-str "$B;820 -" $S --var STAGE=6 --var CLOCK=0x0830 --var CLEAR=200 --script "$P" --var DUMP_AT=1900 --shots 1900 &
  e d_bus --route-str "$B;1080 -" $S --var STAGE=0 --var CLOCK=0x0400 --var CLEAR=200 --script "$P" --var DUMP_AT=2150 --shots 2150 &
  e d_config --route-str "600 -;4 start;200 -;5 down;30 -;4 start;200 -;5 down;30 -;5 right;30 -;5 down;30 -;5 right;30 -;5 down;30 -;5 right;30 -;5 down;30 -;4 start;100 -" --shots 900,1000,1100,1200,1300,1400 &
else
  e d_over --route-str "$B;2000 -" --shot-every 100 $S --var STAGE=2 --var CLEAR=100 --var OVER=1 &
  e d_next --route-str "$B;2400 -" --shot-every 80 $S --var STAGE=0 --var CLOCK=0x0400 --var CLEAR=100 &
  e d_credits --route-str "$B;4800 -" --shot-every 150 $S --var STAGE=6 --var CLOCK=0x0830 --var CLEAR=100 &
fi
wait
