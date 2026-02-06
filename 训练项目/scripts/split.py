#!/usr/bin/env python3
"""
将已有的 YOLO 格式数据集 (images/ 和 labels/) 划分为 train/val，
并生成 train.yaml。

用法（示例）:
  python split_and_prepare_dataset.py --dataset "dataset\\4.2k_HRW_yolo_dataset" --val 0.1 --copy

说明:
- 假定原始结构为:
    dataset/4.2k_HRW_yolo_dataset/images/*.jpg|png
    dataset/4.2k_HRW_yolo_dataset/labels/*.txt
- 脚本会创建:
    dataset/4.2k_HRW_yolo_dataset/images/train
    dataset/4.2k_HRW_yolo_dataset/images/val
    dataset/4.2k_HRW_yolo_dataset/labels/train
    dataset/4.2k_HRW_yolo_dataset/labels/val
- 如果你有类别名称文件 (one name per line)，传入 --names names.txt
- 默认行为是复制图片（保留原始），可用 --move 改为移动（破坏性）
"""
import argparse
import os
import random
import shutil
from pathlib import Path

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--dataset', required=True, help='dataset root, e.g. dataset\\4.2k_HRW_yolo_dataset')
    p.add_argument('--val', type=float, default=0.1, help='validation fraction (0.0-0.5)')
    p.add_argument('--seed', type=int, default=42)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--copy', action='store_true', help='copy files (default)')
    g.add_argument('--move', action='store_true', help='move files instead of copying')
    p.add_argument('--names', help='optional file with class names, one per line')
    return p.parse_args()

def find_images(images_dir):
    exts = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}
    imgs = [p for p in images_dir.iterdir() if p.suffix.lower() in exts and p.is_file()]
    imgs.sort()
    return imgs

def read_label_classes(label_file):
    classes = set()
    try:
        with open(label_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                cls = int(parts[0])
                classes.add(cls)
    except FileNotFoundError:
        pass
    return classes

def main():
    args = parse_args()
    random.seed(args.seed)
    ds = Path(args.dataset)
    images_dir = ds / 'images'
    labels_dir = ds / 'labels'
    if not images_dir.exists() or not labels_dir.exists():
        print("ERROR: dataset must contain 'images' and 'labels' folders")
        return

    imgs = find_images(images_dir)
    if not imgs:
        print("ERROR: no images found in", images_dir)
        return

    # prepare output dirs
    img_train = images_dir / 'train'
    img_val = images_dir / 'val'
    lbl_train = labels_dir / 'train'
    lbl_val = labels_dir / 'val'
    for d in (img_train, img_val, lbl_train, lbl_val):
        d.mkdir(parents=True, exist_ok=True)

    # split
    n = len(imgs)
    n_val = max(1, int(n * args.val)) if args.val > 0 else 0
    # shuffle
    idxs = list(range(n))
    random.shuffle(idxs)
    val_idxs = set(idxs[:n_val])
    # copy/move
    classes_found = set()
    for i, img_path in enumerate(imgs):
        is_val = i in val_idxs
        dst_img_dir = img_val if is_val else img_train
        dst_lbl_dir = lbl_val if is_val else lbl_train

        label_path = labels_dir / (img_path.stem + '.txt')
        if args.move:
            shutil.move(str(img_path), dst_img_dir / img_path.name)
        else:
            shutil.copy2(str(img_path), dst_img_dir / img_path.name)

        if label_path.exists():
            if args.move:
                shutil.move(str(label_path), dst_lbl_dir / label_path.name)
            else:
                shutil.copy2(str(label_path), dst_lbl_dir / label_path.name)
            classes_found |= read_label_classes(dst_lbl_dir / label_path.name)
        else:
            # create empty label file in destination to avoid missing-label issues
            open(dst_lbl_dir / (img_path.stem + '.txt'), 'a', encoding='utf-8').close()

    # infer nc
    if classes_found:
        max_cls = max(classes_found)
        nc = max_cls + 1
    else:
        nc = 0

    # prepare names
    names = []
    if args.names:
        with open(args.names, 'r', encoding='utf-8') as f:
            names = [ln.strip() for ln in f if ln.strip()]
        if len(names) != nc and nc != 0:
            print(f"WARNING: provided names count ({len(names)}) != inferred nc ({nc}). Using provided names.")
            nc = len(names)
    else:
        names = [f'class{i}' for i in range(nc)]

    # write train.yaml inside dataset root
    yaml_path = ds / 'train.yaml'
    # set path relative to where training will be run: set to dataset root path
    yaml_content = f"path: {ds.as_posix()}\ntrain: images/train\nval: images/val\nnc: {nc}\nnames: {names}\n"
    with open(yaml_path, 'w', encoding='utf-8') as yf:
        yf.write(yaml_content)

    print("Done.")
    print(f"Images: {n}, val: {n_val}, train: {n - n_val}")
    print(f"Inferred nc: {nc}")
    print(f"train.yaml written to: {yaml_path}")
    print("If class names are incorrect, edit train.yaml 'names' manually or provide --names names.txt next time.")

if __name__ == '__main__':
    main()