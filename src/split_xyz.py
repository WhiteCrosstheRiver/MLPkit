import argparse
import os
import random

def split_xyz_file(xyz_file, output_prefix, train_ratio):
    """
    将多帧XYZ文件按比例拆分为两个文件，并引入随机性。

    :param xyz_file: 输入的XYZ文件路径
    :param output_prefix: 输出文件的前缀
    :param train_ratio: 训练集的比例（例如，0.9 表示90%）
    """
    with open(xyz_file, 'r') as f:
        lines = f.readlines()

    frames = []  # 用于存储每一帧数据
    current_frame = []

    # 逐行读取，按帧分割
    for line in lines:
        if line.strip().isdigit():  # 新的一帧的开始（帧的原子数）
            if current_frame:
                frames.append(current_frame)
                current_frame = []
        current_frame.append(line)
    
    if current_frame:
        frames.append(current_frame)  # 添加最后一帧

    num_frames = len(frames)
    print(f"Total number of frames: {num_frames}")

    # 随机打乱帧的顺序
    random.shuffle(frames)

    # 计算训练集和测试集的分界点
    train_cutoff = int(num_frames * train_ratio)
    train_frames = frames[:train_cutoff]
    test_frames = frames[train_cutoff:]

    # 写入训练集文件
    train_file = f"{output_prefix}_train.xyz"
    with open(train_file, 'w') as f:
        for frame in train_frames:
            f.writelines(frame)
    print(f"Training set written to {train_file}")

    # 写入测试集文件
    test_file = f"{output_prefix}_test.xyz"
    with open(test_file, 'w') as f:
        for frame in test_frames:
            f.writelines(frame)
    print(f"Test set written to {test_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Split a multi-frame XYZ file into training and test sets with randomness.')
    parser.add_argument('-i', '--input', required=True, help='Input XYZ file containing multiple frames.')
    parser.add_argument('-p', '--prefix', default='output', help='Prefix for the output files. Default is "output".')
    parser.add_argument('-r', '--ratio', type=float, default=0.9, help='Training set ratio. Default is 0.9.')
    
    args = parser.parse_args()

    split_xyz_file(args.input, args.prefix, args.ratio)
