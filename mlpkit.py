#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MLPkit - Machine Learning Potential Toolkit
A user-friendly interface for MLP-related utilities
"""

import sys
import os

# Add src directory to path
base_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(base_dir, 'src')
sys.path.insert(0, base_dir)

from src import split_xyz, nep_plot, xyz2poscars4, vasp2exyz_conv_multi, cifs_for_scaled_structure


def print_banner():
    """Print ASCII art banner"""
    banner = """
           \\\\\//
          / _  _ \\         Hey, you must know what you are doing.
        (| (o)(o) |)       Otherwise you might get wrong results.
o-----.OOOo--()--oOOO.---------------------------------------------------o
|         MLPKIT 1.0.0 (2025)                                            |
|         A Machine Learning Potential Toolkit by WhiteCrosstheRiver     |
|         Online Tutorials: https://github.com/WhiteCrosstheRiver/MLPkit |
o-----.oooO--------------------------------------------------------------o
       (   )   Oooo.                          MLPKIT Made Simple
        \\ (    (   )
         \\_)    ) /
               (_/
"""
    print(banner)


def print_menu():
    """Print main menu"""
    menu = """
===================== 数据处理工具 ======================
01) XYZ文件拆分工具
02) 原子文件转POSCAR（XYZ/CIF/POSCAR）
03) VASP OUTCAR转EXYZ格式
===================== 结果可视化工具 ======================
11) NEP训练结果绘图
===================== VASP计算工具 ======================
21) 批量生成VASP计算任务（POSCAR）
22) CIF文件结构缩放（EOS计算）
======================== Misc Utilities =========================
0)  退出
"""
    print(menu)


def get_input(prompt, default=None, input_type=str):
    """Get user input with optional default value"""
    if default is not None:
        prompt = f"{prompt} [默认: {default}]: "
    else:
        prompt = f"{prompt}: "
    
    while True:
        try:
            user_input = input(prompt).strip()
            if not user_input and default is not None:
                return default
            if not user_input:
                print("输入不能为空，请重新输入。")
                continue
            return input_type(user_input)
        except ValueError:
            print(f"输入格式错误，请输入有效的{input_type.__name__}类型。")
        except KeyboardInterrupt:
            print("\n\n操作已取消。")
            sys.exit(0)


def handle_split_xyz():
    """Handle XYZ file splitting functionality"""
    print("\n" + "="*60)
    print("XYZ文件拆分工具")
    print("="*60)
    
    # Get input file
    while True:
        xyz_file = get_input("请输入XYZ文件路径")
        if os.path.exists(xyz_file):
            break
        print(f"错误：文件 '{xyz_file}' 不存在，请重新输入。")
    
    # Get output prefix
    output_prefix = get_input("请输入输出文件前缀", default="output")
    
    # Get training ratio
    while True:
        try:
            train_ratio = get_input("请输入训练集比例 (0.0-1.0)", default="0.9", input_type=float)
            if 0.0 < train_ratio < 1.0:
                break
            print("训练集比例必须在0.0和1.0之间。")
        except ValueError:
            print("请输入有效的数字。")
    
    print("\n开始处理...")
    try:
        split_xyz.split_xyz_file(xyz_file, output_prefix, train_ratio)
        print("\n处理完成！")
    except Exception as e:
        print(f"\n错误：处理过程中发生错误: {e}")


def handle_xyz2poscars():
    """Handle XYZ/CIF to POSCAR conversion"""
    print("\n" + "="*60)
    print("原子文件转POSCAR工具（XYZ/CIF/POSCAR）")
    print("="*60)
    
    root_dir = get_input("请输入包含原子文件的根目录")
    if not os.path.exists(root_dir):
        print(f"错误：目录 '{root_dir}' 不存在。")
        return
    
    saved_dir = get_input("请输入用于保存处理结果的目录", default="output")
    
    skip_single = get_input("是否跳过单帧文件？(y/n)", default="n")
    skip_single_flag = skip_single.lower() == 'y'
    
    frame_ranges_str = get_input("请输入帧范围（如 20-50,70-80，留空表示全部）", default="")
    
    frame_freq = get_input("请输入帧频率（每隔n帧取一帧）", default="1", input_type=int)
    
    print("\n开始处理...")
    try:
        xyz2poscars4.convert_files_to_poscars_interactive(
            root_dir, saved_dir, skip_single_flag, frame_ranges_str, frame_freq
        )
        print("\n处理完成！")
    except Exception as e:
        print(f"\n错误：处理过程中发生错误: {e}")


def handle_vasp2exyz():
    """Handle VASP OUTCAR to EXYZ conversion"""
    print("\n" + "="*60)
    print("VASP OUTCAR转EXYZ格式工具")
    print("="*60)
    
    outcar_folder = get_input("请输入包含OUTCAR文件的目录", default="alloutcar")
    if not os.path.exists(outcar_folder):
        print(f"错误：目录 '{outcar_folder}' 不存在。")
        return
    
    xyz_file = get_input("请输入输出XYZ文件名", default="train.xyz")
    
    nelm = get_input("请输入NELM值（用于收敛检查）", default="60", input_type=int)
    
    print("\n开始转换...")
    try:
        vasp2exyz_conv_multi.convert_all_outcars_to_xyz(outcar_folder, xyz_file, nelm)
        print(f"\n转换完成！输出文件: {xyz_file}")
    except Exception as e:
        print(f"\n错误：转换过程中发生错误: {e}")


def handle_start_poscars():
    """Handle batch VASP job creation from POSCARs"""
    print("\n" + "="*60)
    print("批量生成VASP计算任务（POSCAR）")
    print("="*60)
    print("\n注意：此功能需要qvasp命令和SLURM环境。")
    
    poscar_dirs_path = get_input("请输入包含POSCAR文件的目录")
    if not os.path.exists(poscar_dirs_path):
        print(f"错误：目录 '{poscar_dirs_path}' 不存在。")
        return
    
    print("\n正在处理POSCAR文件并提交VASP任务...")
    try:
        # 导入并调用start_poscars_multi的功能
        import subprocess
        script_path = os.path.join(base_dir, 'src', 'start_poscars_multi.py')
        # 使用subprocess调用脚本
        print("\n正在处理...")
        result = subprocess.run(['python', script_path], 
                              input=f"{poscar_dirs_path}\n", 
                              text=True,
                              capture_output=False)
        if result.returncode == 0:
            print("\n处理完成！")
        else:
            print(f"\n处理完成（返回码: {result.returncode}）")
    except Exception as e:
        print(f"\n错误：处理过程中发生错误: {e}")


def handle_cifs_scaled():
    """Handle CIF file scaling for EOS calculations"""
    print("\n" + "="*60)
    print("CIF文件结构缩放（EOS计算）")
    print("="*60)
    
    cif_folder = get_input("请输入CIF文件目录", default="cifs")
    if not os.path.exists(cif_folder):
        print(f"警告：目录 '{cif_folder}' 不存在，将尝试创建。")
        os.makedirs(cif_folder, exist_ok=True)
    
    output_dir = get_input("请输入输出目录", default="cifs_scaled_structure")
    
    print("\n开始处理CIF文件...")
    try:
        # 修改cifs_for_scaled_structure的main函数以接受参数
        cifs_for_scaled_structure.main(cif_folder, output_dir)
        print(f"\n处理完成！输出目录: {output_dir}")
    except Exception as e:
        print(f"\n错误：处理过程中发生错误: {e}")


def handle_nep_plot():
    """Handle NEP plotting functionality"""
    print("\n" + "="*60)
    print("NEP训练结果绘图")
    print("="*60)
    
    # Check required files
    required_files = ['loss.out', 'energy_test.out', 'energy_train.out', 
                      'force_test.out', 'force_train.out', 'virial_test.out', 
                      'virial_train.out', 'nep.restart']
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"\n警告：以下必需文件缺失：")
        for file in missing_files:
            print(f"  - {file}")
        
        response = get_input("\n是否继续？可能会产生错误 (y/n)", default="n")
        if response.lower() != 'y':
            print("操作已取消。")
            return
    
    print("\n开始生成图表...")
    try:
        nep_plot.plot_nep_results()
        print("\n图表生成完成！")
        print("输出文件：")
        print("  - test_result.jpg")
        print("  - train_result.jpg")
        print("  - Histogram.jpg")
    except Exception as e:
        print(f"\n错误：绘图过程中发生错误: {e}")


def main():
    """Main function"""
    print_banner()
    
    while True:
        print_menu()
        try:
            choice = input("------------>> ").strip()
            
            if choice == '0':
                print("\n" + "="*60)
                print("感谢使用 MLPkit！")
                print("="*60)
                sys.exit(0)
            elif choice == '01':
                handle_split_xyz()
            elif choice == '02':
                handle_xyz2poscars()
            elif choice == '03':
                handle_vasp2exyz()
            elif choice == '11':
                handle_nep_plot()
            elif choice == '21':
                handle_start_poscars()
            elif choice == '22':
                handle_cifs_scaled()
            else:
                print(f"\n错误：无效的选择 '{choice}'，请重新输入。\n")
                
        except KeyboardInterrupt:
            print("\n\n操作已取消。")
            sys.exit(0)
        except EOFError:
            print("\n\n再见！")
            sys.exit(0)


if __name__ == "__main__":
    main()
