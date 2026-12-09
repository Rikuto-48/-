export S=${S:-/tmp/regr_work}  # 作業フォルダ(元は制作環境の一時フォルダ)
job(){ v=$1; sc=$2; m=$3; n=$4
  if [ $v = new ]; then d=/home/user/-/youtube-ai/tenshoku/anime_v3/src; else d=$S/old_wt/youtube-ai/tenshoku/anime_v3/src; fi
  cd $d && python3 render.py $m $S/regr/null.raw --script $sc --range 0 $n --manifest $S/regr/${v}_${sc%.json}_$m.json > $S/regr/${v}_${sc%.json}_$m.log 2>&1; echo done $v $sc $m $?; }
export -f job
for v in new old; do for m in 9x16 16x9; do echo "$v script30.json $m 900"; for sc in script10.json script10_f.json; do echo "$v $sc $m 300"; done; done; done | xargs -P4 -L1 bash -c 'job $0 $1 $2 $3'
