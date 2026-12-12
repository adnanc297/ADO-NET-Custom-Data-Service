# CNN Image Classification — CIFAR-10

A reproducible PyTorch image-classification project using CIFAR-10. It trains a CNN from scratch, applies data augmentation, monitors validation loss with early stopping, and exports precision/recall/F1 metrics plus a confusion matrix.

## Requirements covered
- **Dataset:** CIFAR-10, downloaded automatically from torchvision.
- **CNN:** Three convolutional blocks (Conv2D + BatchNorm + ReLU + MaxPool), followed by a fully connected classifier and dropout.
- **Augmentation:** Random crop, horizontal flip and rotation on training images only.
- **Training:** Default 20 epochs (therefore at least 10), validation split, best-weight checkpointing and early stopping (patience 4).
- **Evaluation:** Test-set classification report (precision, recall, F1-score, support), confusion matrix JSON and PNG.
- **Container:** Docker image for repeatable training.

## Run locally
Python 3.11 is recommended.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train.py --epochs 20 --patience 4
```

The first run downloads CIFAR-10. Outputs are written to `artifacts/`:
- `cnn_cifar10.pth` — best validation-loss model weights
- `classification_report.json` — per-class precision, recall, F1 and support
- `confusion_matrix.json` and `confusion_matrix.png`
- `training_history.json` — epoch-wise train/validation loss and validation accuracy

## Run with Docker
```bash
docker build -t cifar10-cnn .
docker run --rm -v "$(pwd)/data:/workspace/data" -v "$(pwd)/artifacts:/workspace/artifacts" cifar10-cnn
```

Training on CPU can take considerable time. A CUDA-enabled PyTorch environment is recommended for faster training. The first run requires internet access to download CIFAR-10.

## Architecture
Input 32×32×3 → Conv(32)/BN/ReLU/MaxPool → Conv(64)/BN/ReLU/MaxPool → Conv(128)/BN/ReLU/MaxPool → Flatten → Dense(256)/ReLU/Dropout → Dense(10).

## Reproducibility and limitations
The train/validation split is seeded. CIFAR-10 is a public educational benchmark, not a domain-specific production dataset. Reported metrics are generated when you run the training; no accuracy is claimed before execution. This repository contains the training/evaluation pipeline, not precomputed results.
