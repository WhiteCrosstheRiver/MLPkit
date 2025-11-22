import os, re
import glob
from rich.progress import Progress
import subprocess
import readline
from multiprocessing import Pool, cpu_count
import traceback

readline.parse_and_bind("tab: complete")

def find_folders(root_folder, name_flag):
    folders = []
    for folder in glob.glob(os.path.join(root_folder, '**', name_flag), recursive=True):
        relative_path = os.path.relpath(os.path.dirname(folder), root_folder)
        folders.append(relative_path)
    return folders

def check_and_correct_poscar(poscar_path):
    with open(poscar_path, 'r+') as file:
        lines = file.readlines()
        if len(lines) >= 6:
            sixth_line = lines[5].strip()
            # 检查第六行的格式是否为有效的元素符号（例如 "Si F"）
            if re.search(r'[^A-Za-z\s]', sixth_line):
                # 使用红色高亮打印输出
                print(f"\033[31mInvalid element format in POSCAR at {poscar_path}. Correcting it...\033[0m")
                # 替换非标准格式（如 "Si4+"）为标准元素符号（如 "Si"）
                corrected_line = ' '.join(re.findall(r'[A-Z][a-z]?', sixth_line))
                lines[5] = corrected_line + '\n'
                # 重新写入文件
                file.seek(0)
                file.writelines(lines)
                file.truncate()

def process_folder(args):
    poscar_dirs_path, poscar_dir = args
    try:
        poscar_dir_path = os.path.join(poscar_dirs_path, poscar_dir)
        poscar_path = os.path.join(poscar_dir_path, 'POSCAR')
        
        # 检查并修正POSCAR
        check_and_correct_poscar(poscar_path)
        
        # 读取第六行元素
        with open(poscar_path, 'r') as f:
            lines = f.readlines()
            sixth_line = lines[5].strip() if len(lines) >= 6 else ""

        # 创建INCAR文件
        with open(os.path.join(poscar_dir_path, 'INCAR'), 'w') as incar_file:
            incar_file.write('''Global Parameters 
KSPACING = 0.2 
KGAMMA= .TRUE. 
ISTART =  0            (Read existing wavefunction, if there)

LREAL  = Auto       (Projection operators: automatic)
ENCUT  =  400        (Cut-off energy for plane wave basis set, in eV)
PREC   =  Normal   (Precision level: Normal or Accurate, set Accurate when perform structure lattice relaxation calculation)
LWAVE  = .FALSE.        (Write WAVECAR or not)
LCHARG = .FALSE.        (Write CHGCAR or not)

Electronic Relaxation
ISMEAR =  0
SIGMA  =  0.1
EDIFF  =  1E-06
NELM = 60
 
EDIFFG = -1E-02        (Ionic convergence, eV/A)

NCORE=4
# 色散校正的额外参数（根据需要,本文件不需要）
# LVDW = .TRUE. # 确保色散校正被激活
# IVDW = 11
''')


        # 创建runvasp.sh文件
        with open(os.path.join(poscar_dir_path, 'runvasp.sh'), 'w') as runvasp_file:
            runvasp_file.write('''#!/bin/bash
#SBATCH -J XB-70女武神
#SBATCH -N 1
#SBATCH -n 28
#SBATCH -t 240:00:00
#SBATCH --cpus-per-task=1
#SBATCH --exclude=node[01-03]

cd $SLURM_SUBMIT_DIR
srun hostname | sort > slurm.nodefile

echo "# ----------------- Job log ----------------- #" >> slurm.log
echo "" >> slurm.log
echo "Job dir    is: `pwd`" >> slurm.log
echo "Job starts at: `date`" >> slurm.log
echo "Job works  at: `srun hostname | sort| uniq`" >> slurm.log

ulimit -s unlimited

source /vol02/hdd1/public1/install/oneapi/2024.2.1/setvars.sh
(time mpirun -hostfile slurm.nodefile -np $SLURM_NTASKS vasp_std.6.4.1-icc.2024 > slurm.out) 2>>slurm.log

echo "" >> slurm.log
echo "Job finishes at: `date`" >> slurm.log
echo "" >> slurm.log
''')

        # 执行命令
        command = f"cd '{poscar_dir_path}' && qvasp -pbe {sixth_line} && sbatch runvasp.sh"
        subprocess.run(command, shell=True, executable='/bin/bash')
        return poscar_dir, True

    except Exception:
        error_msg = traceback.format_exc()
        return poscar_dir, False, error_msg

if __name__ == '__main__':
    poscar_dirs_path = input('Enter the directory containing POSCAR files:\n')
    nameflag = 'POSCAR'
    folders = find_folders(root_folder=poscar_dirs_path, name_flag=nameflag)
    
    # 创建进程池（使用90%的CPU核心）
    num_workers = max(1, int(cpu_count() * 0.90))
    
    with Progress() as progress:
        task = progress.add_task("[cyan]Processing POSCARs...", total=len(folders))
        
        with Pool(processes=num_workers) as pool:
            # 准备任务参数
            tasks = [(poscar_dirs_path, folder) for folder in folders]
            
            # 异步处理
            results = []
            for result in pool.imap_unordered(process_folder, tasks):
                folder, success, *error = result
                if success:
                    progress.update(task, advance=1, description=f"[green]Processed: {folder}")
                else:
                    progress.update(task, advance=1, description=f"[red]Failed: {folder}")
                    print(f"\nError in {folder}:\n{error[0]}")