#!/home/xitan/.conda/envs/xitan_conda/bin/python

import os
import glob
import argparse
import re
from ase import io
from tqdm import tqdm
import multiprocessing
from functools import partial

def is_converged(outcar_file):
    """
    改进的收敛判断逻辑：
    1. 检查是否完成离子弛豫
    2. 检查电子步是否收敛
    3. 检查是否有明确的收敛标志
    """
    reached_accuracy = False
    relaxation_complete = False
    electronic_converged = True
    
    try:
        with open(outcar_file, 'r') as f:
            for line in f:
                # 检查是否达到收敛精度
                if "reached required accuracy" in line:
                    reached_accuracy = True
                
                # 检查结构优化是否完成
                if "reached" in line and "accuracy" in line and "after" in line:
                    relaxation_complete = True
                
                # 检查电子步是否收敛
                if "aborting loop because EDIFF is reached" in line:
                    electronic_converged = True
                elif "aborting loop EDIFF was not reached" in line:
                    electronic_converged = False
        
        # 优先使用明确的收敛标志
        if reached_accuracy:
            return True
            
        # 次选结构优化完成标志
        if relaxation_complete:
            return True
            
        # 最后检查电子步收敛
        return electronic_converged
        
    except Exception as e:
        print(f"Error checking convergence for {outcar_file}: {e}")
        return False

def process_single_file(outcar_file, nelm_value=60):
    """
    处理单个OUTCAR文件
    """
    # 检查子文件夹中是否有CONTCAR文件
    root_dir = os.path.dirname(outcar_file)
    contcar_path = os.path.join(root_dir, 'CONTCAR')

    if not os.path.exists(contcar_path):
        return None, outcar_file, "no_contcar"
    
    # 检查OUTCAR文件是否收敛
    if not is_converged(outcar_file):
        return None, outcar_file, "not_converged"
    print("222201")
    try:
        # 尝试从OUTCAR文件中读取所有帧
        print("3333311")
        atoms_frames = io.read(outcar_file, format='vasp-out', index=':')
        print("11111111")
        return atoms_frames, outcar_file, "success"
    except Exception as e:
        print(f"Error reading file {outcar_file}: {e}")
        return None, outcar_file, "error"

def convert_all_outcars_to_xyz(outcar_folder, xyz_file, nelm_value=60):
    # 通过glob找到所有的OUTCAR文件，包括子目录
    outcar_files = glob.glob(f"{outcar_folder}/**/OUTCAR", recursive=True)
    print(f"Found {len(outcar_files)} OUTCAR files.")

    atoms_list = []
    unconverged_files = []
    no_contcar_files = []
    error_files = []

    # 创建处理函数的部分应用，固定nelm_value参数
    process_func = partial(process_single_file, nelm_value=nelm_value)
    
    # 使用多进程池并行处理
    with multiprocessing.Pool(processes=multiprocessing.cpu_count()) as pool:
        # 使用tqdm显示进度条
        results = list(tqdm(pool.imap(process_func, outcar_files), 
                           total=len(outcar_files), 
                           desc="Converting OUTCARs to exyz"))
    
    # 处理结果
    for result in results:
        atoms_frames, outcar_file, status = result
        
        if status == "success":
            atoms_list.extend(atoms_frames)
        elif status == "not_converged":
            unconverged_files.append(outcar_file)
        elif status == "no_contcar":
            no_contcar_files.append(outcar_file)
        elif status == "error":
            error_files.append(outcar_file)

    # 将所有的原子信息写入到一个xyz文件中
    if atoms_list:
        io.write(xyz_file, atoms_list, format='extxyz')
        print(f"All converged OUTCAR files have been converted into {xyz_file}.")
    else:
        print("No converged OUTCAR files found.")

    # 打印各类文件统计信息
    if unconverged_files:
        print(f"Unconverged OUTCAR files ({len(unconverged_files)}):")
        for file in unconverged_files:
            print(file)
    
    if no_contcar_files:
        print(f"Files without CONTCAR ({len(no_contcar_files)}):")
        for file in no_contcar_files:
            print(file)
    
    if error_files:
        print(f"Files with errors ({len(error_files)}):")
        for file in error_files:
            print(file)

# 使用argparse处理命令行参数
parser = argparse.ArgumentParser(description='Convert OUTCAR files to exyz format.')
parser.add_argument('-i', '--input', default='alloutcar',
                    help='Input directory containing OUTCAR files. Default is "alloutcar".')
parser.add_argument('-o', '--output', default='train.xyz',
                    help='Output filename for the exyz file. Default is "train.xyz".')
parser.add_argument('-n', '--nelm', type=int, default=60,
                    help='NELM value for convergence check. Default is 60.')

if __name__ == '__main__':
    args = parser.parse_args()
    convert_all_outcars_to_xyz(args.input, args.output, args.nelm)