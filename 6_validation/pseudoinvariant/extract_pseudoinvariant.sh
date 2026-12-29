#!/bin/bash
#SBATCH --job-name=extract_pseudoinvariant_2025
#SBATCH --account=fc_mel
#SBATCH --partition=savio3
#SBATCH --time=2:00:00
#SBATCH --nodes=1
#SBATCH --mail-type=ALL
#SBATCH --mail-user=erin_carroll@berkeley.edu
#SBATCH --output=/global/home/users/erin_carroll/logs/%j_%x.out
#SBATCH --error=/global/home/users/erin_carroll/logs/%j_%x.err

## Command to run:
python /global/home/users/erin_carroll/repos/chess-isofit/6_validation/pseudoinvariant/extract_pseudoinvariant_spectra.py
