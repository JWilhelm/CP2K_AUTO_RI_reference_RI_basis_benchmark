#!/bin/bash
# GW benchmark of PR cp2k/cp2k#6775: current CP2K master 5df860e2df vs the PR, RI_AO_RATIO 3, 4, 5,
# inputs of JWilhelm/CP2K_GW_RIRS_Bandstructures_3D_2D. Creates cases/<case>/{m3..p5}/input.inp and cases/<case>/run.sbatch.
# Usage: [SUBMIT=1] setup_and_submit_case.sh <case> <nodes> <time>
set -euo pipefail
R=$(pwd)                                    # this repository
B=${CP2K_BUILDS:?set CP2K_BUILDS}          # one build directory per code: master_5df860e2df, pr_6775
SRC=${GW_INPUTS:?set GW_INPUTS}            # cases/ folder of JWilhelm/CP2K_GW_RIRS_Bandstructures_3D_2D
CASE=$1; NODES=$2; TIME=$3
G=$R/cases/$CASE
for r in m3 m4 m5 p3 p4 p5; do
  mkdir -p $G/$r; n=${r:1:1}
  if [ $n = 3 ]; then cp $SRC/$CASE/input.inp $G/$r/input.inp
  else sed "s/^\( *\)&AUTO_RI\$/\1\&AUTO_RI\n\1  RI_AO_RATIO $n/" $SRC/$CASE/input.inp > $G/$r/input.inp; fi
done
cat > $G/run.sbatch <<S
#!/bin/bash
#SBATCH --job-name=gw_$CASE
#SBATCH --nodes=$NODES
#SBATCH --ntasks-per-node=16
#SBATCH --cpus-per-task=8
#SBATCH --exclusive
#SBATCH --mem=0
#SBATCH --time=$TIME
#SBATCH --output=$G/slurm-%j.out
module --force purge >/dev/null 2>&1; module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
export CP2K_DATA_DIR=\${CP2K_SOURCE:?set CP2K_SOURCE}/data OMP_NUM_THREADS=8 OMP_PROC_BIND=close OMP_PLACES=cores OMP_STACKSIZE=256M OPENBLAS_NUM_THREADS=1
for x in m3:master_5df860e2df p3:pr_6775 m4:master_5df860e2df p4:pr_6775 m5:master_5df860e2df p5:pr_6775; do
  r=\${x%%:*}; RT=$B/\${x#*:}
  cd $G/\$r
  LD_LIBRARY_PATH=\$RT:\$LD_LIBRARY_PATH srun --ntasks=$((16*NODES)) --cpus-per-task=8 --cpu-bind=cores --distribution=block:block \$RT/cp2k.psmp -i input.inp -o output.out > cp2k.stdout 2> cp2k.stderr
  echo "\$r done \$(date)"
done
S
[ "${SUBMIT:-0}" = 1 ] && (cd $G && sbatch run.sbatch)
