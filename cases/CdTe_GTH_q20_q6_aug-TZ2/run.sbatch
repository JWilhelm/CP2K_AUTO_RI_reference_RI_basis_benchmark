#!/bin/bash
#SBATCH --job-name=gw_CdTe_GTH_q20_q6_aug-TZ2
#SBATCH --nodes=4
#SBATCH --ntasks-per-node=16
#SBATCH --cpus-per-task=8
#SBATCH --exclusive
#SBATCH --mem=0
#SBATCH --time=04:56:00
#SBATCH --output=./slurm-%j.out
module --force purge >/dev/null 2>&1; module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
# CP2K_SOURCE: CP2K source tree (data directory); CP2K_BUILDS: folder with one build directory per code (master_5df860e2df, pr_6775)
export CP2K_DATA_DIR=$CP2K_SOURCE/data OMP_NUM_THREADS=8 OMP_PROC_BIND=close OMP_PLACES=cores OMP_STACKSIZE=256M OPENBLAS_NUM_THREADS=1
for x in m3:master_5df860e2df p3:pr_6775 m4:master_5df860e2df p4:pr_6775 m5:master_5df860e2df p5:pr_6775; do
  r=${x%%:*}; RT=$CP2K_BUILDS/${x#*:}
  cd $SLURM_SUBMIT_DIR/$r
  LD_LIBRARY_PATH=$RT:$LD_LIBRARY_PATH srun --ntasks=64 --cpus-per-task=8 --cpu-bind=cores --distribution=block:block $RT/cp2k.psmp -i input.inp -o output.out > cp2k.stdout 2> cp2k.stderr
  echo "$r done $(date)"
done
