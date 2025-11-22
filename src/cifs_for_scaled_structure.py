#--help for EOS enhancement!
import os
import glob
import numpy as np
from ase.io import read, write
from ase import Atoms
from tqdm import tqdm
import concurrent.futures
import traceback
import time

def process_cif(cif_path, output_dir, scales):
    """处理单个CIF文件并进行比例缩放"""
    try:
        base_name = os.path.splitext(os.path.basename(cif_path))[0]
        main_folder = os.path.join(output_dir, base_name)
        os.makedirs(main_folder, exist_ok=True)
        
        # 读取CIF文件
        atoms = read(cif_path)
        results = []
        
        for scale in scales:
            scale_folder = os.path.join(main_folder, f"scale_{scale:.2f}")
            os.makedirs(scale_folder, exist_ok=True)
            
            # 复制并缩放结构
            scaled_atoms = atoms.copy()
            scaled_atoms.set_cell(atoms.cell * scale, scale_atoms=True)
            
            # 保存为POSCAR
            poscar_path = os.path.join(scale_folder, 'POSCAR')
            write(poscar_path, scaled_atoms, format='vasp', direct=True)
            
            # 计算晶格参数变化
            orig_length = np.linalg.norm(atoms.cell[0])
            scaled_length = np.linalg.norm(scaled_atoms.cell[0])
            results.append((scale, scaled_length, scaled_length - orig_length))
        
        return base_name, len(atoms), results
    
    except Exception as e:
        error_msg = f"处理 {os.path.basename(cif_path)} 时出错: {str(e)}\n{traceback.format_exc()}"
        return base_name, 0, error_msg

def main(cif_folder="cifs", output_dir="cifs_scaled_structure"):
    """
    处理CIF文件并进行比例缩放
    
    参数:
        cif_folder: CIF文件目录（默认: "cifs"）
        output_dir: 输出目录（默认: "cifs_scaled_structure"）
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取CIF文件
    cif_files = glob.glob(os.path.join(cif_folder, "**", "*.cif"), recursive=True)
    print(f"找到 {len(cif_files)} 个CIF文件")
    
    # 设置缩放比例 (0.9到1.1，步长0.02)
    scales = np.round(np.arange(0.90, 1.11, 0.02), decimals=2)
    print(f"使用缩放比例: {scales}")
    
    # 创建日志文件
    log_file = os.path.join(output_dir, "processing_log.txt")
    summary_file = os.path.join(output_dir, "summary.csv")
    
    with open(log_file, "w") as log, open(summary_file, "w") as summary:
        summary.write("Filename,AtomsCount,Scale,LatticeParameter(A),Delta(A)\n")
        
        # 使用多进程处理
        start_time = time.time()
        with concurrent.futures.ProcessPoolExecutor() as executor:
            futures = [executor.submit(process_cif, path, output_dir, scales) for path in cif_files]
            
            for future in tqdm(concurrent.futures.as_completed(futures), total=len(cif_files)):
                result = future.result()
                
                if isinstance(result[2], str):  # 错误处理
                    error_msg = result[2]
                    print(f"\n错误: {error_msg}")
                    log.write(f"ERROR: {error_msg}\n")
                else:
                    base_name, atom_count, scale_results = result
                    print(f"\n完成: {base_name} ({atom_count} 原子)")
                    
                    for scale, lattice_param, delta in scale_results:
                        log.write(f"{base_name}: 缩放 {scale:.2f}x | 晶格参数 = {lattice_param:.4f} Å | Δ = {delta:.4f} Å\n")
                        summary.write(f"{base_name},{atom_count},{scale:.2f},{lattice_param:.4f},{delta:.4f}\n")
        
        # 计算处理时间
        elapsed = time.time() - start_time
        print(f"\n所有CIF文件处理完成! 耗时: {elapsed:.2f}秒")
        log.write(f"\n处理完成于 {time.ctime()}，总耗时: {elapsed:.2f}秒")

if __name__ == "__main__":
    main()